# 打包与发布

## 发布相关文件

- `.github/workflows/build.yml`：监听 `v*` tag，运行测试、同步更新文件、打包并创建 GitHub Release。
- `pyappify.yml`：定义应用名称、入口、图标、Python 版本和更新仓库。
- `pyproject.toml`：定义 Qt 和文档依赖 profile；`web` 为桌面应用的兼容别名。
- `requirements.txt`：编译的安装锁定文件；`requirements-web.txt` 引用同一锁定文件以兼容旧命令。
- `deploy.txt`：定义同步到独立更新仓库的文件。
- `.github/workflows/mirrorchyan_*.yml`：可选的 Mirror酱上传和更新日志工作流。

## 修改构建工作流

首次发布前，根据自己的项目修改 `.github/workflows/build.yml`：

- 更新 Git 用户信息。
- 更新源码库和更新库地址。
- 更新安装包名称和 Release 下载链接。
- 配置工作流需要的 GitHub Actions Secrets。
- 删除不使用的 CNB、网盘或其他模板专用内容。

## Mirror酱

### 接入 Mirror酱

保留并修改：

- `.github/workflows/mirrorchyan_uploading.yml`
- `.github/workflows/mirrorchyan_release_note.yml`

更新其中的 `owner`、`repo`、`mirrorchyan_rid` 和安装包文件名，保留 `build.yml` 中触发这两个工作流的步骤，并配置 `MirrorChyanUploadToken`。

本测试项目使用同一个 RID `ok-script-app` 上传两个 China 文件。上传成功不会自动更改网页下载所指向的文件。

| 用途 | 发布文件 | 系统 | 架构 |
| --- | --- | --- | --- |
| HTTP 安装包 | `ok-script-app-win32-China-setup-*-http-update.exe` | `win` | `x64` |
| HTTP 安装版与便携版更新 | `ok-script-app-win32-China-full-*.zip` | 留空 | 留空 |

根据 [Mirror酱常见问题](https://github.com/MirrorChyan/docs/blob/main/FAQ.md)，正式接入时 ZIP 和 EXE 需使用独立的 RID。请联系 Mirror酱分配安装包 RID 并将其关联到网页下载。仅在上传安装包时使用该 RID。请保留原有 ZIP 的 RID，并在 `pyappify.yml` 的 China 更新源中继续省略 `os` 和 `arch`，确保旧客户端仍能获取 ZIP。

China 支持 Mirror酱和 GitHub，Global 使用 GitHub。原版安装包继续使用 Git 和 pip。没有生成 HTTP 安装包时只上传 ZIP。

如某个版本已上传 ZIP，可手动运行 `mirrorchyan_uploading.yml`，指定该版本的标签并选择 `setup`，仅补传安装包。

### 不接入 Mirror酱

删除两个 MirrorChyan workflow 文件，并删除 `build.yml` 中的 `Trigger MirrorChyanUploading` 步骤。

## macOS（Apple Silicon）

macOS 包使用单独的 `pyappify-macos.yml` 和 `requirements-macos.txt`，不影响 Windows 构建。需要 macOS 14 或更高版本、Node 20+、Python 3.11+ 和 PyYAML，以及同级目录中的 pyappify、pyappify-action 和 pyappify-python 检出，版本要求见 PyAppify 的 `docs/native-packaging.md`。在 Mac 上运行：

```bash
python3 build_macos.py v1.2.0 --pyappify ../pyappify
```

`pyappify_dist/mac-arm64/v1.2.0/assets/` 中每个 profile 有一个用于首次安装的 DMG、一个更新用的完整 ZIP 和一个 `-update.json`。China 与 Global 均可从 GitHub 增量更新，服务器不支持 Range 时自动下载完整 ZIP。

只发布 macOS 版本时，不能触发 Windows 构建，也不能成为最新 Release：

1. tag 指向的提交信息须包含 `[skip ci]`，这样推送 `v*` tag 不会运行 `build.yml`。
2. 先创建草稿 Release 并上传 `assets/` 中的全部文件，再用 `gh release edit v1.2.0 --draft=false --latest=false` 发布。

Mirror酱需另外上传 China 的文件，使用同一个 RID。手动运行 `mirrorchyan_uploading.yml`，填写 tag 并选择：

| 选项 | 文件 | os | arch |
| --- | --- | --- | --- |
| `macos` | 更新用的 ZIP | `macos` | 留空 |
| `macos-dmg` | DMG 安装包 | `macos` | `arm64` |

然后用同一个 tag 运行 `mirrorchyan_release_note.yml`。Mirror酱会固定每个平台首次上传的类型。如果 `macos/arm64` 曾上传过 ZIP，需要先请 Mirror酱管理员把该平台改为全量更新，才能上传 DMG。

生成的应用没有 Developer ID 签名和公证，下载后可能被 Gatekeeper 拦截。连接 Android 设备需要自行安装 `adb`。修改依赖后重新生成锁定文件：

```bash
MACOSX_DEPLOYMENT_TARGET=14.0 uv pip compile pyproject.toml --extra macos --python-version 3.12 \
    --python-platform aarch64-apple-darwin --no-header --output-file requirements-macos.txt
```

## 推送版本 tag

提交并推送初始化结果，再创建符合 `v*` 规则的 tag：

```bash
git add .
git commit -m "Initialize project"
git push origin HEAD
git tag v0.1.0
git push origin v0.1.0
```

GitHub Actions 会运行测试、打包 EXE，并创建对应的 GitHub Release。发布前再次搜索 `.github/workflows`，确认没有遗留的模板仓库地址、项目名或未配置的 Secrets。

修改依赖后，使用项目虚拟环境重新编译锁定文件：

```powershell
python -m piptools compile --extra qt --strip-extras --no-header --output-file requirements.txt pyproject.toml
python -m piptools compile --extra docs --strip-extras --no-header --output-file requirements-docs.txt pyproject.toml
```

Qt 锁定文件使用 `--no-deps` 安装。ok-script 3 使用 `ok-pyside-minimal`，
无需手动删除 PySide6 依赖。`requirements-web.txt` 保持引用 `requirements.txt`。
