# Codex Prism · Ubuntu 预设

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

从 GitHub Releases 选择下列一种方式。保存工作，完全退出当前客户端。不要以 root 用户运行配置工具。

**Debian 包** 可安装应用菜单入口「Codex Prism · Ubuntu 预设 安装与还原」。也可以直接在终端执行以下两行。

```bash
sudo apt install ./codex-prism-ubuntu_1.0.0_all.deb
codex-prism-ubuntu install
```

**便携包** 在 Ubuntu 24.04 上可直接运行。下例选择暖炭预设，去掉参数即为默认黑曜。

```bash
sh codex-prism-ubuntu-1.0.0.run --preset warm
```

首次完整安装会从上游下载约 27 MB 的 Linux 包并验证 SHA-256。离线安装可先下载 [原始归档](https://github.com/XiGuaOhh/codex-prism/releases/download/v0.4.4/Codex-Prism-v0.4.4-Linux.tar.gz)，再加 `--assets-dir 归档所在目录`。安装后在应用菜单选择 **Codex (Prism Ubuntu)**，使用 **Alt + Shift + P** 调整外观。

**已经使用 Prism** 的用户可只应用预设，沿用已有启动器，不下载引擎。两种安装共用 Prism 的设置和后台进程，避免同时启动不同版本。

```bash
codex-prism-ubuntu install --preset-only --preset warm
codex-prism-ubuntu install --preset-only --preset obsidian
```

## 还原

完全退出客户端，再执行以下命令。便携版用 `sh codex-prism-ubuntu-1.0.0.run uninstall`。之后通过原入口启动客户端，调试端口不再由本工具开启。

```bash
codex-prism-ubuntu status
codex-prism-ubuntu uninstall
sudo apt remove codex-prism-ubuntu
```

先还原再移除 Debian 包。安装器在 `~/.local/share/codex-prism-ubuntu/` 单独存放上游文件，在用户 applications 目录添加启动项，合并 `~/.codex-prism/config.json` 的指定字段，保留已有图库和其他偏好。卸载还原首次安装前的受管文件，保留壁纸、运行日志和恢复快照。备份默认在 `~/.local/state/codex-prism-ubuntu/`，可能含有私人路径，切勿上传。

## 构建与发布

在 Ubuntu 24.04 用普通用户运行。构建需要 Python 3.12、dpkg-dev，建议安装 desktop-file-utils。

```bash
./install.sh --preset warm
./install.sh uninstall
python3 tools/build.py
python3 tests/smoke.py
(cd dist && sha256sum -c SHA256SUMS)
```

基础测试在临时目录验证预设、重复安装、还原和缺少客户端时的行为。已安装客户端且持有离线归档时，可设置 `TEST_PRISM_ASSETS` 为归档所在目录，运行同一测试覆盖完整安装及卸载。测试不会启动真实客户端。

发布前更新 VERSION、CHANGELOG.md 和示例版本号。推送对应的 `v1.0.0` 格式标签后，GitHub Actions 会创建带安装包、源码归档和校验清单的草稿 Release。也可手动上传 dist 中的四个文件。

## 许可和致谢

安装器与预设以 [GPL-3.0-only](LICENSE) 发布。上游引擎按固定版本原样获取，保留其署名、[NOTICE](NOTICE) 和 [第三方声明](THIRD_PARTY_NOTICES.md)。感谢 RMvdesi、XiGuaOhh 和 Linux 适配贡献者 Coooood147。上游 v0.4.4 与本安装器的 v1.0.0 分别编号。
