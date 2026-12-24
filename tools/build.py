#!/usr/bin/env python3
"""Generate reproducible portable and Debian installers from an explicit file list."""
import base64
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tarfile
import textwrap

root = Path(__file__).resolve().parents[1]
meta = json.loads((root / "package.json").read_text())
name = meta["name"]
version = (root / "VERSION").read_text().strip()
dist = root / "dist"
dist.mkdir(exist_ok=True)
epoch = 1767225600
files = ["installer.py", "common.py", "install.sh", "VERSION", "LICENSE",
         "README.md", "CHANGELOG.md", "RELEASE.md", "package.json", "THIRD_PARTY_NOTICES.md"]
if (root / "NOTICE").exists():
    files.append("NOTICE")
files.extend((root / "assets.list").read_text().splitlines())
files = sorted(files + [str(p.relative_to(root)) for p in (root / "docs").glob("*.png")])
payload = io.BytesIO()
with tarfile.open(fileobj=payload, mode="w", format=tarfile.GNU_FORMAT) as bundle:
    for item in files:
        source = root / item
        if source.is_symlink() or not source.resolve().is_relative_to(root):
            raise ValueError(item)
        info = tarfile.TarInfo(item)
        info.mode = 0o755 if item == "install.sh" else 0o644
        info.mtime = epoch
        info.size = source.stat().st_size
        with source.open("rb") as handle:
            bundle.addfile(info, handle)

source_archive = dist / f"{name}-{version}-source.tar.gz"
source_files = files + ["assets.list", "tools/build.py", "tests/smoke.py",
                        ".github/workflows/release.yml", ".gitignore"]
with source_archive.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
    with tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for item in sorted(source_files):
            src = root / item
            info = tarfile.TarInfo(f"{name}-{version}/{item}")
            info.size, info.mtime = src.stat().st_size, epoch
            info.mode = 0o755 if item == "install.sh" else 0o644
            with src.open("rb") as handle:
                tar.addfile(info, handle)

portable = dist / f"{name}-{version}.run"
stub = """#!/bin/sh
set -eu
umask 077
if [ "$(id -u)" = 0 ]; then echo '请用普通用户运行，不要使用 sudo。' >&2; exit 1; fi
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
base64 -d <<'PAYLOAD' | tar xz -C "$tmp"
"""
portable.write_bytes(stub.encode() + base64.encodebytes(gzip.compress(payload.getvalue(), mtime=0))
                     + b'PAYLOAD\n/usr/bin/python3 -B "$tmp/installer.py" "$@"\n')
portable.chmod(0o755)

deb = dist / f"{name}_{version}_all.deb"
with tempfile.TemporaryDirectory() as temp:
    pkg = Path(temp) / "pkg"
    prefix = pkg / "usr/share" / name
    for item in files:
        target = prefix / item
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / item, target)
        target.chmod(0o755 if item == "install.sh" else 0o644)
    control = pkg / "DEBIAN/control"
    control.parent.mkdir()
    control.write_text(textwrap.dedent(f"""\
        Package: {name}
        Version: {version}
        Architecture: all
        Section: utils
        Priority: optional
        Maintainer: lykkk060114 <lykkk060114@users.noreply.github.com>
        Homepage: {meta['homepage']}
        Depends: {meta['depends']}
        Description: {meta['description']}
         Run {name} menu as your desktop user to install or restore settings.
    """))
    binary = pkg / "usr/bin" / name
    binary.parent.mkdir(parents=True)
    binary.write_text(f'#!/bin/sh\nexec /usr/bin/python3 -B /usr/share/{name}/installer.py "$@"\n')
    binary.chmod(0o755)
    doc = pkg / "usr/share/doc" / name
    doc.mkdir(parents=True)
    with (doc / "copyright").open("wb") as out:
        for item in ["LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md"]:
            if (root / item).is_file():
                out.write((root / item).read_bytes() + b"\n")
    desktop = pkg / f"usr/share/applications/{name}.desktop"
    desktop.parent.mkdir(parents=True)
    desktop.write_text(textwrap.dedent(f"""\
        [Desktop Entry]
        Type=Application
        Name={name} Setup
        Name[zh_CN]={meta['title']} 安装与还原
        Exec=/usr/bin/{name} menu
        Icon=preferences-desktop
        Categories=Settings;
        Terminal=true
    """))
    if shutil.which("desktop-file-validate"):
        subprocess.run(["desktop-file-validate", desktop], check=True)
    for entry in [pkg, *pkg.rglob("*")]:
        if entry.is_dir():
            entry.chmod(0o755)
        elif not entry.stat().st_mode & 0o111:
            entry.chmod(0o644)
        os.utime(entry, (epoch, epoch))
    subprocess.run(["dpkg-deb", "--root-owner-group", "--build", pkg, deb], check=True,
                   env={**os.environ, "SOURCE_DATE_EPOCH": str(epoch)})
(dist / "SHA256SUMS").write_text("".join(
    hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in [portable, deb, source_archive]))
print((dist / "SHA256SUMS").read_text())
