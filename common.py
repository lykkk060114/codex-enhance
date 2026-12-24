"""Small per-user installer helpers. Only files in the installation plan are touched."""
import argparse
import fcntl
import hashlib
import http.client
import time
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
ASSETS = ROOT / "assets"
META = json.loads((ROOT / "package.json").read_text())
NAME = META["name"]
VERSION = (ROOT / "VERSION").read_text().strip()


def xdg(var, fallback):
    path = Path(os.environ.get("XDG_" + var + "_HOME", ""))
    return path if path.is_absolute() else HOME / fallback


CONFIG = xdg("CONFIG", ".config")
DATA = xdg("DATA", ".local/share")
STATE = xdg("STATE", ".local/state") / NAME
MANIFEST = STATE / "installed.json"


def obtain(name, source):
    asset = META["downloads"][name]
    if source:
        data = (source / name).read_bytes()
    else:
        print("下载", name, flush=True)
        data = bytearray()
        size = asset["size"]
        for attempt in range(4):
            if attempt:
                print(f"重试 {attempt}/3，已接收 {len(data)} / {size} 字节", flush=True)
                time.sleep(attempt)
            headers = {"User-Agent": NAME + "/" + VERSION}
            if data:
                headers["Range"] = f"bytes={len(data)}-"
            req = urllib.request.Request(asset["url"], headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=45) as response:
                    if response.status == 200:
                        data.clear()  # This mirror did not honor Range.
                    elif (response.status != 206 or not response.headers.get(
                            "Content-Range", "").startswith(f"bytes {len(data)}-")):
                        raise ValueError("下载的文件区间异常")
                    while len(data) <= size:
                        chunk = response.read(min(256 * 1024, size + 1 - len(data)))
                        if not chunk:
                            break
                        data.extend(chunk)
                if len(data) >= size:
                    break
            except (OSError, http.client.HTTPException) as error:
                if attempt == 3:
                    raise ValueError(f"下载失败 {name}，可使用 --assets-dir 本地安装") from error
        if len(data) != size:
            raise ValueError(f"文件长度不符 {name}，可使用 --assets-dir 本地安装")
        data = bytes(data)
    if hashlib.sha256(data).hexdigest() != asset["sha256"]:
        raise ValueError("SHA-256 不匹配，停止安装 " + name)
    return data


def check_path(path):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"路径无效 {path}")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"拒绝覆盖链接或非普通文件 {path}")


def write(path, data, mode=0o600):
    check_path(path)
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(data)
            out.flush()
            tmp.chmod(mode)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def read(path):
    check_path(path)
    return path.read_bytes() if path.exists() else None


def snapshot(paths):
    folder = Path(tempfile.mkdtemp(prefix="snapshot-", dir=STATE))
    files = {}
    for i, path in enumerate(paths):
        data = read(path)
        files[str(path)] = None
        if data is not None:
            saved = folder / str(i)
            write(saved, data)
            files[str(path)] = [str(saved), path.stat().st_mode & 0o777]
    write(folder / "index.json", json.dumps(files, indent=2).encode())
    return files, folder


def restore(files):
    for dest, prior in files.items():
        if prior is None:
            write(Path(dest), None)
        else:
            saved, mode = prior
            write(Path(dest), Path(saved).read_bytes(), mode)


def apply(plan, *, remove=False):
    prior = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    originals = prior.get("originals", {})
    dirs = set(prior.get("directories", []))
    if remove:
        if not prior:
            print("没有本工具的安装记录。")
            return
        plan = {Path(p): None for p in originals}
    # A failed write restores the pre-operation state, even on a second install.
    # Avoid backing up unmodified large dictionaries or runtime assets again.
    if not remove:
        plan = {p: data for p, data in plan.items() if read(p) != data}
    current, backup = snapshot(sorted(plan))
    print("已备份至", backup)
    try:
        if remove:
            restore(originals)
            MANIFEST.unlink()
        else:
            for path, data in plan.items():
                originals.setdefault(str(path), current[str(path)])
                for parent in path.parents:
                    if parent.exists():
                        break
                    dirs.add(str(parent))
                if not path.exists() or path.read_bytes() != data:
                    write(path, data)
            manifest = dict(version=VERSION, originals=originals, directories=sorted(dirs))
            write(MANIFEST, json.dumps(manifest, indent=2).encode())
    except BaseException:
        restore(current)
        raise
    if remove:
        for path in sorted(dirs, key=len, reverse=True):
            try:
                Path(path).rmdir()
            except OSError:
                pass  # Keep nonempty directories and files added by the user.
        print("已恢复首次安装前的文件。")


def cli(configure, execute):
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=META["title"])
    parser.add_argument("action", choices=["install", "status", "uninstall", "menu"],
                        default="install", nargs="?")
    parser.add_argument("--assets-dir", type=Path, help="使用本地上游文件，仍验证 SHA-256")
    parser.add_argument("--version", action="version", version=VERSION)
    configure(parser)
    args = parser.parse_args()
    menu = args.action == "menu"
    try:
        if os.geteuid() == 0:
            raise ValueError("请以普通桌面用户运行。只有 apt 安装系统包时才需要 sudo。")
        if menu:
            print(META["title"], VERSION, "\n" + META["notice"])
            answer = input("1 安装或更新   2 查看状态   3 卸载并还原   其他键退出\n选择 > ").strip()
            args.action = {"1": "install", "2": "status", "3": "uninstall"}.get(answer)
            if not args.action:
                return
        if args.action == "status":
            print(NAME, VERSION, "已安装" if MANIFEST.exists() else "尚未由本工具安装")
            if MANIFEST.exists():
                print("安装清单", MANIFEST)
            return
        STATE.mkdir(parents=True, exist_ok=True)
        with (STATE / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            execute(args)
    except (OSError, ValueError, subprocess.SubprocessError, EOFError) as exc:
        print("操作未完成：", exc, file=sys.stderr)
        sys.exit(1)
    finally:
        if menu and sys.stdin.isatty():
            input("按回车关闭。")
