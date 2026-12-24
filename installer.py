"""Manage Prism presets. Never start Codex or enable remote debugging at install time."""
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile

from common import ASSETS, DATA, HOME, MANIFEST, META, NAME, apply, cli, obtain, read

ENGINE = DATA / NAME / "prism-0.4.4"
ENTRY = DATA / "applications" / (NAME + "-launch.desktop")
SETTINGS = HOME / ".codex-prism/config.json"


def find_client():
    root = os.environ.get("PRISM_CODEX_DIR")
    for path in ([Path(root)] if root else [Path("/usr/lib/chatgpt"), Path("/usr/lib/codex")]):
        meta = path / "resources/linux-package-metadata.json"
        if not path.is_absolute() or not meta.is_file():
            continue
        obj = json.loads(meta.read_text())
        binary = {"chatgpt": "ChatGPT", "codex": "Codex"}.get(obj.get("codexAppBrand"))
        if binary and obj.get("version") and (path / binary).is_file() and os.access(path / binary, os.X_OK):
            return path.resolve()
    raise ValueError("未找到 Linux 原生 Codex 客户端，请检查 PRISM_CODEX_DIR。")


def find_node(client):
    for binary in (client / "resources/cua_node/bin/node", shutil.which("node")):
        if not binary or not os.access(binary, os.X_OK):
            continue
        result = subprocess.run([binary, "--version"], text=True, capture_output=True, timeout=8)
        if not result.returncode and int(result.stdout.strip().lstrip("v").split(".")[0]) >= 22:
            return Path(binary).resolve()
    raise ValueError("需要 Node.js 22 或更高版本。")


def engine_plan(source):
    archive = obtain(next(iter(META["downloads"])), source)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        for item in tar:
            path = PurePosixPath(item.name)
            if not path.parts or path.parts[0] != "codex-prism" or ".." in path.parts:
                raise ValueError("异常归档路径")
            if item.isdir():
                continue
            if not item.isfile() or len(path.parts) < 2:
                raise ValueError("异常归档成员")
            files[ENGINE.joinpath(*path.parts[1:])] = tar.extractfile(item).read()
    if not all(ENGINE / f in files for f in ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md",
                                                "bin/codex-prism.mjs", "src/config/schema.mjs")):
        raise ValueError("上游文件缺失")
    return files


def quote(value):
    text = str(value)
    if any(c in text for c in "\r\n\0"):
        raise ValueError("启动器路径中有非法字符")
    for c in ('\\', '"', '$', '`'):
        text = text.replace(c, '\\' + c)
    return '"' + text.replace('\\', '\\\\').replace('%', '%%') + '"'


def launcher(client, node):
    command = ["/usr/bin/env", "PRISM_CODEX_DIR=" + str(client), node,
               ENGINE / "bin/codex-prism.mjs", "launch"]
    return ("[Desktop Entry]\nType=Application\nName=Codex (Prism Ubuntu)\n"
            "Icon=" + ("chatgpt" if (client / "ChatGPT").exists() else "codex") +
            "\nTerminal=false\nCategories=Development;\nExec=" +
            " ".join(map(quote, command)) + "\n").encode()


def preset(name):
    current = json.loads(read(SETTINGS) or b"{}")
    for key in ("base", name):
        for field, value in json.loads((ASSETS / (key + ".json")).read_text()).items():
            if isinstance(value, dict):
                current.setdefault(field, {}).update(value)
            else:
                current[field] = value
    return (json.dumps(current, ensure_ascii=False, indent=2) + "\n").encode()


def setup(args):
    if args.action == "uninstall":
        script = ENGINE / "bin/codex-prism.mjs"
        owned = json.loads(MANIFEST.read_text())["originals"] if MANIFEST.exists() else {}
        # Do not stop a separate Prism installation just because its state directory exists.
        pid_file = HOME / ".codex-prism/daemon.pid"
        if str(script) in owned and script.is_file() and pid_file.exists():
            pid = int(pid_file.read_text().strip())
            proc = Path("/proc") / str(pid)
            if proc.exists() and os.fsencode(script) in (proc / "cmdline").read_bytes().split(b"\0"):
                subprocess.run([proc / "exe", script, "stop"], check=True, timeout=20)
        apply({}, remove=True)
        print("完全退出客户端并从原入口启动可关闭调试端口。")
        return
    print(META["notice"])
    plan = {SETTINGS: preset(args.preset)}
    if not args.preset_only:
        client = find_client()
        node = find_node(client)
        plan.update(engine_plan(args.assets_dir))
        plan[ENTRY] = launcher(client, node)
    apply(plan)
    print("已应用预设", args.preset)
    if not args.preset_only:
        print("保存工作，完全退出客户端，再从应用菜单打开 Codex (Prism Ubuntu)。")


def configure(parser):
    parser.add_argument("--preset", choices=["obsidian", "warm"], default="obsidian")
    parser.add_argument("--preset-only", action="store_true", help="仅写入已有 Prism 的预设")


if __name__ == "__main__":
    cli(configure, setup)
