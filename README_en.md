# ok-script-app

English | [中文](README.md)

ok-script-app is a Python automation project template built on [ok-script](https://github.com/ok-oldking/ok-script). It supports GUI automation apps for native Windows games, Android emulators, and browser games.

The template includes task examples, OCR, template matching, configuration widgets, tests, i18n, EXE packaging, and update/release configuration. It is a starter project and feature demo, not a finished automation tool for a specific game.

## Windows installers

Choose the installer ending in `-http-update.exe` for updates without Git or pip. China uses MirrorChyan with GitHub fallback. Global uses GitHub. The original setup EXE keeps Git and pip. Each variant has its own installation directory and uninstall entry.

## Windows portable build

Download the China or Global full ZIP from [Releases](https://github.com/ok-oldking/ok-script-app/releases). Extract it and run `ok-script-app.exe` or `ok-script-app.cmd`. Use `ok-script-app-updater.cmd` for updates. If you upgraded a CMD-only copy, run `ok-script-app.cmd` once after updating to add the EXE.

## Mac (Apple silicon)

Requires macOS 14 or newer. Download the `ok-script-app-mac-arm64-China` or `Global` DMG from the [releases page](https://github.com/ok-oldking/ok-script-app/releases), drag the app to Applications, eject the image and launch the app. Later updates are on the About page. China supports MirrorChyan and GitHub, Global uses GitHub. Downloads from MirrorChyan need a CD-KEY.

Mac and Windows versions may be released separately, so choose the newest release with Mac files. The app is not signed or notarized, so macOS may block the first launch.

## Documentation

The complete documentation is organized as an MkDocs site:

- [Documentation home](docs/en/index.md)
- [Quick start](docs/en/getting-started.md)
- [App and runtime target configuration](docs/en/configuration.md)
- [Task development](docs/en/tasks.md)
- [Packaging and release](docs/en/release.md)
- [Build the documentation site](docs/en/documentation.md)
- [中文文档](docs/index.md)

## Quick Preview

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
$PypiIndex = "https://pypi.org/simple/"
python -m pip install --index-url $PypiIndex --upgrade pip
python -m pip install --index-url $PypiIndex --no-deps --upgrade -r requirements.txt
python main_debug.py
```

Direct dependencies are managed in `pyproject.toml`. `requirements.txt` is the
compiled Qt profile for ok-script `3.0.0b3`; do not edit this generated lock
directly. ok-script 3 removed the web frontend. `requirements-web.txt`, the
`web` extra, and the web launchers remain aliases for the desktop app.
The official PyPI index URL for pip
must include `/simple/`; `https://pypi.org/` is not a valid package index URL.

See the [Quick start](docs/en/getting-started.md) for repository initialization, runtime target configuration, the first task, and tag-based packaging.

## Build the Documentation Site

```powershell
python -m pip install --index-url https://pypi.org/simple/ -r requirements-docs.txt
python -m mkdocs serve
```

Open `http://127.0.0.1:8000/` to preview the site. Build static HTML with:

```powershell
python -m mkdocs build --strict
```

The output is written to `site/`. `.github/workflows/docs.yml` can publish it automatically to GitHub Pages; see the [documentation-site guide](docs/en/documentation.md) for setup.

## Community

- QQ user group: `1097603920`
- QQ developer group: `938132715`
- [Discord](https://discord.gg/vVyCatEBgA)

## Credits

- [ok-script](https://github.com/ok-oldking/ok-script)
- [OnnxOCR](https://github.com/ok-oldking/OnnxOCR)
- [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets)
