"""Exercise packaged presets and optional full install in a private user directory."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
version = (ROOT / "VERSION").read_text().strip()
runfile = ROOT / "dist" / f"codex-prism-ubuntu-{version}.run"
with tempfile.TemporaryDirectory() as d:
    home = Path(d) / "temporary home"
    cfg = home / ".codex-prism/config.json"
    cfg.parent.mkdir(parents=True)
    original = b'{"wallpaper":{"file":"keep"},"language":"auto","other":1}'
    cfg.write_bytes(original)
    env = dict(HOME=str(home), PATH="/usr/bin:/bin", LANG="C.UTF-8")

    def call(*args, fail=False):
        result = subprocess.run(["sh", runfile, *args], env=env)
        assert (result.returncode != 0) == fail

    call("--preset-only")
    loaded = json.loads(cfg.read_text())
    assert loaded["darkPalette"] == "obsidian" and loaded["mascot"]["group"] == "quad"
    assert loaded["wallpaper"]["file"] == "keep" and loaded["other"] == 1
    call("--preset-only", "--preset", "warm")
    loaded = json.loads(cfg.read_text())
    assert loaded["darkPalette"] == "warm" and not loaded["mascot"]["snow"]
    call("uninstall")
    assert cfg.read_bytes() == original
    env["PRISM_CODEX_DIR"] = str(home / "missing")
    call("--assets-dir", home, fail=True)
    assert cfg.read_bytes() == original
    if os.environ.get("TEST_PRISM_ASSETS"):
        env.pop("PRISM_CODEX_DIR")
        (home / "Codex-Prism-v0.4.4-Linux.tar.gz").write_bytes(b"corrupt")
        call("--assets-dir", home, fail=True)
        call("--assets-dir", os.environ["TEST_PRISM_ASSETS"])
        entry = home / ".local/share/applications/codex-prism-ubuntu-launch.desktop"
        subprocess.run(["desktop-file-validate", entry], check=True)
        assert not (home / ".config/autostart").exists()
        assert not (home / ".codex-prism/daemon.pid").exists()
        call("uninstall")
        assert not entry.exists() and cfg.read_bytes() == original
print("Prism smoke tests passed")
