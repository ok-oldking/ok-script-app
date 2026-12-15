r"""Exercise the Windows launcher on a disposable Global build.

Run in PowerShell with the sibling pyappify checkout on codex/direct-launch:
    Push-Location ..\pyappify
    cargo build --locked --release --manifest-path src-tauri/Cargo.toml -p pyappify-builder
    pnpm tauri build --ci --no-bundle --config '{"identifier":"com.okoldking.okscriptapp.test","version":"2.0.0","mainBinaryName":"ok-script-app"}'
    Pop-Location
    .venv\Scripts\python.exe test_launcher_update.py

The test uses the real update repository. It leaves the installation under
pyappify_dist for inspection. Use a launcher with a dedicated test identifier.
"""
import argparse
from importlib.metadata import distributions
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import psutil
import win32api

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "pyappify_dist"
RELEASE = ROOT.parent / "pyappify" / "src-tauri" / "target" / "release"


def verify(app, tag):
    state = json.loads((app / "app.json").read_text(encoding="utf-8"))
    assert state["current_profile"] == "Global" and state["installed"]
    assert state["current_version"] == tag and state["update_state"] == "idle", state
    assert not state["update_error"] and not state["update_target_version"]
    repo, working = app / "repo", app / "working"
    head, expected = subprocess.check_output(
        ["git", "-C", repo, "rev-parse", "HEAD", f"{tag}^{{commit}}"], text=True
    ).splitlines()
    assert head == expected, (head, expected)
    assert not (working / ".pip_update_needed.tmp").exists()
    print(f"{tag} at {head}", flush=True)
    # These releases replace distributions that share cv2 and openvino files.
    # Imports alone cannot detect stale package records.
    if tag in {"v1.1.15", "v1.1.16"}:
        full = {"opencv-python", "openvino"}
        minimal = {"ok-opencv-minimal", "openvino-minimal"}
        expected = full if tag == "v1.1.15" else minimal
        installed = {
            dist.metadata["Name"].lower().replace("_", "-")
            for dist in distributions(path=[str(app / "python/Lib/site-packages")])
        }
        actual = installed & (full | minimal)
        assert actual == expected, (expected, actual)
        print("Installed distributions", sorted(actual), flush=True)
    subprocess.run(
        [app / "python/python.exe", "-sB", "-c",
         "import sys, cv2, openvino; from src.config import config; "
         "assert config['version'] == sys.argv[1], config['version']; "
         "print(sys.version, cv2.__version__, openvino.__version__)", tag],
        cwd=working, check=True,
    )
    # The update repository omits tests and their sample image.
    images = working / "tests/images"
    images.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "tests/images/main.png", images)
    subprocess.run(
        [app / "python/python.exe", "-sB", "-m", "unittest", "TestMain"],
        cwd=working, check=True, timeout=180,
        env=dict(os.environ, PYTHONPATH=str(ROOT / "tests"), QT_QPA_PLATFORM="offscreen"),
    )


def update(launcher, app, before, after):
    version = win32api.GetFileVersionInfo(str(launcher), "\\")
    major, minor = divmod(version["ProductVersionMS"], 65536)
    patch_number = version["ProductVersionLS"] >> 16
    os.environ.update(
        PYAPPIFY_EXECUTABLE=str(launcher),
        PYAPPIFY_VERSION=f"{major}.{minor}.{patch_number}",
        PYAPPIFY_APP_VERSION=before,
        PYAPPIFY_APP_PROFILE="Global",
        PYAPPIFY_APP_JSON_PATH=str(app / "app.json"),
    )
    # Run outside the managed interpreter so the launcher can stop the app
    # and replace its files without terminating this test process.
    sys.path.insert(0, str(app / "working"))
    import pyappify

    assert Path(pyappify.__file__).is_relative_to(app / "working")
    versions = [entry["version"] for entry in pyappify.get_version_list()]
    print("Versions returned by launcher", versions, flush=True)
    assert after in versions
    result = pyappify.update_to_version(after)
    print("Update response", result, flush=True)
    assert result.get("updated") and result["version"] == after and not result.get("mocked")
    # The Tauri launcher stays in the tray after responding. Only close a
    # direct child of this test running the disposable copy.
    for child in psutil.Process().children():
        try:
            if Path(child.exe()) == launcher:
                child.terminate()
                child.wait(timeout=10)
        except psutil.NoSuchProcess:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, default=RELEASE)
    parser.add_argument("--before", default="v1.1.15")
    parser.add_argument("--after", default="v1.1.16")
    parser.add_argument("--prepared", type=Path, help="Reuse a disposable build under pyappify_dist")
    args = parser.parse_args()
    DIST.mkdir(exist_ok=True)
    os.environ.pop("PYAPPIFY_PYTHON_TEST", None)
    if args.prepared:
        output = args.prepared.resolve(strict=True)
        if DIST.resolve() not in output.parents:
            parser.error("--prepared must be inside pyappify_dist")
    else:
        output = Path(tempfile.mkdtemp(dir=DIST))
        subprocess.run(
            [args.release / "pyappify-builder.exe", "-c", "setup", "-p", "Global",
             "--setup-version", args.before, "--app-root", ROOT, "--output-dir", output],
            check=True,
        )
    print(f"Testing {output}", flush=True)
    launcher = output / "ok-script-app.exe"
    if not launcher.exists():
        shutil.copy2(args.release / launcher.name, launcher)
    if not (output / "pyappify.yml").exists():
        shutil.copy2(ROOT / "pyappify.yml", output)
    app = output / "data/apps/ok-script-app"
    verify(app, args.before)

    update(launcher, app, args.before, args.after)
    os.environ["PYAPPIFY_APP_VERSION"] = args.after
    verify(app, args.after)


if __name__ == "__main__":
    main()
