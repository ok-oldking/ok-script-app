"""Verify release installers in disposable folders, without running NSIS or the GUI."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zipfile


NAME = "ok-script-app"
APP = Path("data", "apps", NAME)
PROBE = """
from pathlib import Path
import importlib.util, json, os, sys, traceback
try:
    import pyappify
    from pyappify import updates
    assert pyappify.is_package_install() and not updates.uses_launcher()
    assert not pyappify.pyappify_executable
    assert Path(os.environ["PYAPPIFY_PACKAGE_DIR"]).samefile(Path.cwd().parent)
    assert sys.argv[1:] == ["--probe", "two words"]
    for mod in ("pip", "ensurepip", "dulwich"):
        assert importlib.util.find_spec(mod) is None, mod
    import ok
    import original_entry
    from ok.ui.qt.about.MirrorChyan import setup_mirrorchyan
    info = setup_mirrorchyan(original_entry.config, pyappify)
    expected = ["mirrorchyan", "github"] if pyappify.app_profile == "China" else ["github"]
    assert pyappify.get_update_sources()["sources"] == expected
    assert bool(info) == (pyappify.app_profile == "China")
    result = [pyappify.app_version, pyappify.app_profile]
except BaseException:
    result = traceback.format_exc()
Path("probe.tmp").write_text(json.dumps(result))
Path("probe.tmp").replace("probe.json")
"""


def launch(root, meta):
    working = root / APP / "working"
    entry = working / "main.py"
    entry.rename(working / "original_entry.py")
    entry.write_text(PROBE, encoding="utf-8")
    env = dict(os.environ, PYAPPIFY_VERSION="1.0.0", PYAPPIFY_EXECUTABLE="stale.exe",
               PATH=os.pathsep.join([os.environ["SystemRoot"], os.path.join(os.environ["SystemRoot"], "System32")]))
    subprocess.run([root / (NAME + ".exe"), "--probe", "two words"], cwd=root, env=env, check=True, timeout=45)
    result = working / "probe.json"
    deadline = time.monotonic() + 45
    while not result.is_file() and time.monotonic() < deadline:
        time.sleep(0.2)
    assert result.is_file(), "The HTTP launcher did not start the bundled Python"
    actual = json.loads(result.read_text())
    assert actual == [meta["version"], meta["profile"]], actual
    print("HTTP EXE started bundled Python without Git or pip", actual, flush=True)


def verify(dist, profile):
    base = f"{NAME}-win32-{profile}"
    index = json.loads((dist / f"{base}-update.json").read_text(encoding="utf-8"))
    version = index["version"].removeprefix("v")
    setup = f"{base}-setup-{version}"
    git = dist / (setup + ".exe")
    http = dist / (setup + "-http-update.exe")
    listing = subprocess.check_output(["7z", "l", "-ba", str(git)]).replace(b"\\", b"/")
    assert b"/repo/HEAD" in listing and b"/site-packages/pip/" in listing
    assert b"pyappify-package.json" not in listing and b"pyappify-http-setup.json" not in listing
    with tempfile.TemporaryDirectory(prefix="HTTP setup ", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        subprocess.run(["7z", "x", "-y", f"-o{root}", str(http)], check=True, stdout=subprocess.DEVNULL)
        app = root / APP
        assert not (app / "repo").exists()
        assert (app / "pyappify-http-setup.json").is_file()
        for name in (NAME + ".cmd", NAME + "-updater.cmd"):
            assert (root / name).is_file()
        manifest = (app / "pyappify-package.json").read_bytes()
        with zipfile.ZipFile(dist / index["full"]["file"]) as archive:
            assert archive.read(f"{NAME}/{APP.as_posix()}/pyappify-package.json") == manifest
        meta = json.loads(manifest)
        assert meta["version"] == index["version"] and meta["profile"] == profile
        sources = meta["update"]["sources"]
        assert sources[-1]["type"] == "github"
        if profile == "China":
            assert sources[0] == {"type": "mirrorchyan", "rid": NAME}
        else:
            assert len(sources) == 1
        for path, record in meta["files"].items():
            assert hashlib.sha256((app / path).read_bytes()).hexdigest() == record["sha256"], path
        assert (root / (NAME + ".exe")).read_bytes() == (app / "pyappify-launcher.exe").read_bytes()
        print("Verified both setups and ZIP", profile, len(meta["files"]), flush=True)
        if ctypes.windll.shell32.IsUserAnAdmin():
            launch(root, meta)
        else:
            print("Skipping the UAC launcher probe on a non-elevated shell", flush=True)


if __name__ == "__main__":
    for target in ("China", "Global"):
        verify(Path(sys.argv[1]).resolve(), target)
