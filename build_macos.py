"""Package ok-script-app for Apple Silicon from local PyAppify checkouts.

Run on an arm64 Mac with Node 20+ and, unless --launcher is a compiled
pyappify-macos, Rust stable on PATH:

    python3 build_macos.py v1.2.0 --action ../pyappify-action \\
        --launcher ../pyappify --pyappify-wheel /path/to/pyappify-1.0.30-py3-none-any.whl

The checkout is not changed. The current commit is packaged, without local
edits, and only the files listed in deploy.txt, as in the Windows releases.
"""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
MACOS_FILES = ["pyappify-macos.yml", "requirements-macos.txt"]


def replace_once(path, pattern, value):
    text, count = re.subn(pattern, lambda _match: value, path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"Expected one {pattern!r} in {path.name}, found {count}")
    path.write_text(text, encoding="utf-8")


def stage(target, version, wheel):
    # A clone keeps the history that the action turns into release notes.
    subprocess.run(["git", "clone", "-q", "--shared", ROOT, target], check=True)
    subprocess.run(["git", "-C", target, "tag", "-f", "--no-sign", version], check=True, stdout=subprocess.DEVNULL)
    entries = (target / "deploy.txt").read_text(encoding="utf-8").split()
    listed = subprocess.check_output(["git", "-C", target, "ls-files", "-z"], text=True)
    for name in filter(None, listed.split("\0")):
        if not any(name == entry or name.startswith(entry + "/") for entry in entries + MACOS_FILES):
            (target / name).unlink()
    (target / "pyappify-macos.yml").replace(target / "pyappify.yml")
    replace_once(target / "src/config.py", r'^version = ".+"', f'version = "{version}"')
    if wheel:
        replace_once(target / "requirements-macos.txt", r"^pyappify==.*$", str(wheel))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="application version, such as v1.2.0")
    parser.add_argument("--action", type=Path, required=True, help="pyappify-action checkout after npm ci")
    parser.add_argument("--launcher", type=Path, required=True, help="pyappify checkout or compiled pyappify-macos")
    parser.add_argument("--pyappify-wheel", type=Path, help="wheel to bundle instead of the locked pyappify")
    parser.add_argument("--python-archive", type=Path, help="local copy of the pinned CPython archive")
    parser.add_argument("--output", type=Path, default=ROOT / "pyappify_dist")
    args = parser.parse_args()
    if not re.fullmatch(r"v\d+\.\d+\.\d+[\w.-]*", args.version):
        parser.error("version must look like v1.2.0")
    wheel = args.pyappify_wheel.resolve(strict=True) if args.pyappify_wheel else None
    with tempfile.TemporaryDirectory(prefix="ok-script-app-") as temp:
        source = Path(temp) / "source"
        stage(source, args.version, wheel)
        command = ["node", args.action.resolve(strict=True) / "local.js", "--app-dir", source,
                   "--use_git_url", "false", "--package_update", "true", "--app_version", args.version,
                   "--macos_launcher", args.launcher.resolve(strict=True)]
        if args.python_archive:
            command += ["--macos_python_archive", args.python_archive.resolve(strict=True)]
        subprocess.run(command, check=True)
        args.output.mkdir(parents=True, exist_ok=True)
        for file in sorted((source / "pyappify_dist").iterdir()):
            print(shutil.copy2(file, args.output))


if __name__ == "__main__":
    main()
