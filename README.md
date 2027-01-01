# ok-script-app

[English](README_en.md) | 中文

ok-script-app 是一个基于 [ok-script](https://github.com/ok-oldking/ok-script) 的 Python 自动化项目模板，支持为 Windows 原生游戏、Android 模拟器和浏览器游戏创建带 GUI 的自动化应用。

这个仓库提供任务示例、OCR、模板匹配、配置控件、测试、i18n、EXE 打包和更新发布配置。它是起步工程和功能演示，不是某个具体游戏的自动化成品。

## Windows 安装版

选择以 `-http-update.exe` 结尾的安装包即可通过 ZIP 更新，无需 Git 或 pip。China 版支持 Mirror酱和 GitHub，Global 版使用 GitHub。原版安装包继续使用 Git 和 pip。两种安装版各自使用独立的安装目录和卸载入口。

## Windows 便携版

从[发布页](https://github.com/ok-oldking/ok-script-app/releases)下载 China 或 Global 的完整 ZIP，解压后运行 `ok-script-app.exe` 或 `ok-script-app.cmd`。使用 `ok-script-app-updater.cmd` 更新。若从只有 CMD 的旧版本升级，请在更新后运行一次 `ok-script-app.cmd` 以添加 EXE。

## Mac 版（Apple 芯片）

需要 macOS 14 或更高版本。从[发布页](https://github.com/ok-oldking/ok-script-app/releases)下载 `ok-script-app-mac-arm64-China` 或 `Global` 的 DMG，把应用拖到“应用程序”，推出 DMG 后启动，之后在“关于”页面更新。China 版支持 Mirror酱和 GitHub，Global 版使用 GitHub。使用 Mirror酱下载需要 CD-KEY。

Mac 版和 Windows 版可能分开发布，请选择包含 Mac 文件的最新版本。应用没有 Apple 签名和公证，首次打开可能被 macOS 拦截。

## 文档

完整文档已整理为 MkDocs 网站源文件：

- [文档首页](docs/index.md)
- [快速开始](docs/getting-started.md)
- [应用与运行目标配置](docs/configuration.md)
- [任务开发](docs/tasks.md)
- [打包与发布](docs/release.md)
- [构建文档网站](docs/documentation.md)
- [English documentation](docs/en/index.md)

## 快速预览

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
$PypiIndex = "https://pypi.org/simple/"
python -m pip install --index-url $PypiIndex --upgrade pip
python -m pip install --index-url $PypiIndex --no-deps --upgrade -r requirements.txt
python main_debug.py
```

直接依赖统一维护在 `pyproject.toml`。`requirements.txt` 是 Qt profile 的锁定
文件，使用 ok-script `3.0.0b3`，请勿直接编辑生成文件。
ok-script 3 已移除 Web 界面；`requirements-web.txt`、`web` extra 和 Web 启动器
保留为桌面应用的兼容入口。官方 PyPI 的 pip 索引地址
必须包含 `/simple/`；`https://pypi.org/` 不是有效的包索引地址。

详细的仓库初始化、目标配置、首个任务和 tag 打包流程请阅读[快速开始](docs/getting-started.md)。

## 构建文档网站

```powershell
python -m pip install --index-url https://pypi.org/simple/ -r requirements-docs.txt
python -m mkdocs serve
```

访问 `http://127.0.0.1:8000/` 预览。生成静态 HTML：

```powershell
python -m mkdocs build --strict
```

输出位于 `site/`。`.github/workflows/docs.yml` 可将网站自动发布到 GitHub Pages，具体设置见[文档网站说明](docs/documentation.md)。

## 社区

- 用户群：`1097603920`
- 开发者群：`938132715`
- [Discord](https://discord.gg/vVyCatEBgA)

## 致谢

- [ok-script](https://github.com/ok-oldking/ok-script)
- [OnnxOCR](https://github.com/ok-oldking/OnnxOCR)
- [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets)
