# Codex Prism · Ubuntu 预设

[下载 .deb](https://github.com/lykkk060114/codex-enhance/releases/download/v1.0.1/codex-prism-ubuntu_1.0.1_all.deb) · [下载 .run](https://github.com/lykkk060114/codex-enhance/releases/download/v1.0.1/codex-prism-ubuntu-1.0.1.run) · [完整源码](https://github.com/lykkk060114/codex-enhance/releases/download/v1.0.1/codex-prism-ubuntu-1.0.1-source.tar.gz) · [SHA-256](https://github.com/lykkk060114/codex-enhance/releases/download/v1.0.1/SHA256SUMS) · [所有版本](https://github.com/lykkk060114/codex-enhance/releases)

为 Ubuntu 24.04 原生桌面客户端提供独立启动入口和两套可还原的外观。安装器使用 [XiGuaOhh 的 Codex Prism v0.4.4](https://github.com/XiGuaOhh/codex-prism/releases/tag/v0.4.4)，光学界面源自 [RMvdesi 的 Obsidian Prism](https://github.com/RMvdesi/obsidian-prism)。本项目独立维护，与 OpenAI 和上述作者没有隶属关系。

![黑曜冬日预览](docs/obsidian.png)
![暖炭琥珀预览](docs/warm.png)

预览使用上游渲染器和模拟输入框生成。实际外观取决于客户端版本和系统动画偏好。

| 预设 | 桌宠与动效 | 适合 |
| --- | --- | --- |
| `obsidian` 默认 | 四只冬季桌宠、飘雪、Ultra | 喜欢完整光效 |
| `warm` | 两只桌宠、无雪、Smooth | 想减少持续动画 |

两套预设都使用琥珀强调色、81% 光效、58% 折射、首页字符波纹与顶部任务进度。关闭壁纸和高刷新率特效，开启自适应帧率与后台休眠。

## 开始之前

- 需要原生 Linux ChatGPT / Codex 桌面客户端和 Node.js 22+。优先选用客户端内置 Node.js，其次查找 PATH 中的 node。单独的 Codex CLI 无法使用。
- 支持标准路径 `/usr/lib/chatgpt` 和 `/usr/lib/codex`。自定义路径可设置 `PRISM_CODEX_DIR` 指向可信的安装目录，该目录需包含客户端程序及 `resources/linux-package-metadata.json`。
- **仅在可信设备使用。** 从 Prism 入口启动时，上游程序会在 127.0.0.1 开启随机调试端口。本机其他进程可能借此读取或控制客户端。安装本身不启动客户端，不新增登录自启动，也不改系统安装文件、显示器缩放或原快捷方式。

## 下载安装

[打开 v1.0.1 下载页](https://github.com/lykkk060114/codex-enhance/releases/tag/v1.0.1)，在 **Assets** 中选择 `.deb` 或 `.run`。推荐 Ubuntu 用户选 `.deb`。下载同版 `SHA256SUMS` 放在一起，在下载目录执行以下命令，确认所选文件显示 OK 或成功。下载 `.run` 时将第一行的文件名换成 `codex-prism-ubuntu-1.0.1.run`。

```bash
file=codex-prism-ubuntu_1.0.1_all.deb
grep -F "  $file" SHA256SUMS | sha256sum --check -
```

保存工作，完全退出当前客户端。不要以 root 用户运行配置工具。

**Debian 包** 可安装应用菜单入口「Codex Prism · Ubuntu 预设 安装与还原」。也可以直接在终端执行以下两行。

```bash
sudo apt install ./codex-prism-ubuntu_1.0.1_all.deb
codex-prism-ubuntu install
```

**便携包** 在 Ubuntu 24.04 上可直接运行。下例选择暖炭预设，去掉参数即为默认黑曜。

```bash
sh codex-prism-ubuntu-1.0.1.run --preset warm
```

首次完整安装会从上游下载约 27 MB 的 Linux 包并验证 SHA-256。离线安装可先下载 [原始归档](https://github.com/XiGuaOhh/codex-prism/releases/download/v0.4.4/Codex-Prism-v0.4.4-Linux.tar.gz)，再加 `--assets-dir 归档所在目录`。安装后在应用菜单选择 **Codex (Prism Ubuntu)**，使用 **Alt + Shift + P** 调整外观。

**已经使用 Prism** 的用户可只应用预设，沿用已有启动器，不下载引擎。两种安装共用 Prism 的设置和后台进程，避免同时启动不同版本。

```bash
codex-prism-ubuntu install --preset-only --preset warm
codex-prism-ubuntu install --preset-only --preset obsidian
```

## 还原

完全退出客户端，再执行以下命令。便携版用 `sh codex-prism-ubuntu-1.0.1.run uninstall`。之后通过原入口启动客户端，调试端口不再由本工具开启。

```bash
codex-prism-ubuntu status
codex-prism-ubuntu uninstall
sudo apt remove codex-prism-ubuntu
```

先还原再移除 Debian 包。安装器在 `~/.local/share/codex-prism-ubuntu/` 单独存放上游文件，在用户 applications 目录添加启动项，合并 `~/.codex-prism/config.json` 的指定字段，保留已有图库和其他偏好。卸载还原首次安装前的受管文件，保留壁纸、运行日志和恢复快照。备份默认在 `~/.local/state/codex-prism-ubuntu/`，可能含有私人路径，切勿上传。

## 从源码安装

安装上文列出的依赖和 Git 后，可直接获取固定版本。也可解压上方的完整源码归档，进入解压目录后从第三行开始执行。

```bash
git clone --depth 1 --branch v1.0.1 https://github.com/lykkk060114/codex-enhance.git
cd codex-enhance
./install.sh --preset warm
```

去掉参数使用默认黑曜预设。还原时在同一目录运行 `./install.sh uninstall`。

## 构建、测试和发布

使用普通用户在 Ubuntu 24.04 安装 Python 3.12、dpkg-dev、desktop-file-utils 及上文依赖。以下测试在临时用户目录执行，不会应用到当前桌面。

```bash
python3 tools/build.py
python3 tests/smoke.py
(cd dist && sha256sum -c SHA256SUMS)
```

已有原生客户端时可将 `TEST_PRISM_ASSETS` 设为离线归档所在目录，覆盖完整安装与还原。

发布前同步更新 VERSION、README.md、CHANGELOG.md 和 RELEASE.md。推送与 VERSION 一致的 `vX.Y.Z` 标签，GitHub Actions 会在测试通过后公开发布 .deb、.run、源码归档和校验清单。普通分支推送不会发布版本。

## 主题来源和许可

| 上游与维护者 | 工作范围 |
| --- | --- |
| [Obsidian Prism · RMvdesi](https://github.com/RMvdesi/obsidian-prism) | 原始光学界面、配色和交互设计。Copyright (C) 2026 RMvdesi。 |
| [Codex Prism · XiGuaOhh](https://github.com/XiGuaOhh/codex-prism/tree/v0.4.4) | 移植到 Codex，提供渲染器、设置面板和桌宠。感谢 [Coooood147 等 Linux 贡献者](https://github.com/XiGuaOhh/codex-prism/pull/16)。 |
| [codex-enhance · lykkk060114](https://github.com/lykkk060114/codex-enhance) | 2026-12-24 新增 Ubuntu 用户级安装与还原、预设组合、预览、打包和测试。 |

本项目独立维护，与 OpenAI、RMvdesi 及 Codex Prism 团队没有隶属或背书关系。名称仅用于说明来源和兼容性。预览由上游渲染器生成。安装器不内置客户端或 Prism 引擎，完整安装时校验并原样解包 [v0.4.4 Linux 归档](https://github.com/XiGuaOhh/codex-prism/releases/tag/v0.4.4)，保留引擎内署名及许可。预设只合并用户配置，未改动上游源文件。

本项目按 [GPL-3.0-only](LICENSE) 发布，不提供担保。每个发布版本提供相应源码及构建脚本。再分发时请保留版权、许可、可见署名和第三方声明，标注修改内容及日期，并按 GPL 提供对应源码。第三方组件保留各自许可。

- Codex Prism v0.4.4 的 [NOTICE](NOTICE) 和 [第三方声明](THIRD_PARTY_NOTICES.md) 原样保留。
- Obsidian Prism 的 [LICENSE](upstream/obsidian-prism/LICENSE)、[NOTICE](upstream/obsidian-prism/NOTICE) 和 [第三方声明](upstream/obsidian-prism/THIRD_PARTY_NOTICES.md) 随源码和两种安装包提供。
