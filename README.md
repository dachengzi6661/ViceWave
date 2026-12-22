# Vice Wave · GTA VI 电台双语字幕

**用 Windows 电脑给 GTA 6 电台做字幕副屏。** 在 PS5 或 Xbox 上玩游戏时，打开电视外放，让电脑麦克风听到电台主持人或播客。匹配成功后，Vice Wave 会在电脑上同步显示英文原文和简体中文翻译。无需采集卡，无需连接主机。

[下载 Windows x64 单文件版](https://github.com/dachengzi6661/ViceWave/releases/latest/download/ViceWave.exe) · [版本与校验值](https://github.com/dachengzi6661/ViceWave/releases/latest) · [English](#english) · [反馈问题](https://github.com/dachengzi6661/ViceWave/issues)

![双语滚动字幕，使用示例台词演示布局](docs/Preview.png)

## 第一次使用

1. 下载并运行 **ViceWave.exe**。首次打开需等待程序解包。界面使用本机 Chrome，未安装时尝试系统默认浏览器。
2. 移动鼠标唤出工具栏，选择麦克风。默认「内置阵列」只匹配 Intel 麦克风阵列。其他电脑请在下拉菜单选具体输入设备。
3. 播放一段清晰的电台口播或播客，点击「开始识别」。若始终无法锁定，可尝试关闭麦克风降噪，让电脑靠近音箱。
4. 按 **I** 进入单句沉浸模式，按 **Esc** 返回。点击「双语」可只显示中文。

![单句沉浸模式](docs/Immersive.png)

## 收听时会发生什么

- **锁定与校准**　连续匹配同一节目后启动字幕。遇到短暂噪声时会推算进度，重新命中后校准。连续 16 秒没有可靠匹配就解除锁定，静音时更快。
- **待机**　无电台时显示时钟。若已开始识别，待机期间麦克风仍在工作。点击「停止识别」或关窗结束收音。
- **本机处理**　音频仅在内存中用于指纹匹配。字幕库、程序和 22 个台标随 Windows 版提供。界面服务只绑定本机回环地址，运行识别无需联网。

![无信号时的待机画面](docs/Standby.png)

## 支持范围

当前预览版使用 2026.12.7 电台库，包含 5,109 条音轨。只识别库内电台节目和播客，暂不支持歌曲歌词、警用通讯、任务对白或任意语音翻译。多台共用的片段可能显示通用封面。扫光按整句时间推进。音量、回声、背景音和麦克风处理都会影响识别，时间轴推算可能短暂失准。

## English

**Vice Wave is an offline Windows companion for GTA VI (GTA 6) radio shows and podcasts.** Play console audio through your speakers and use a PC microphone to follow English dialogue with Simplified Chinese subtitles. No capture card or console connection is required. The interface is in Chinese.

[Download ViceWave.exe for Windows x64](https://github.com/dachengzi6661/ViceWave/releases/latest/download/ViceWave.exe). Choose a microphone, then click **开始识别** to listen. Press **I** for a single large caption and **Esc** to return. The clock screen continues listening until you click **停止识别** or close the window. Microphone audio stays in memory on your PC.

Only indexed radio and podcast clips are supported. Music, police dispatch, general dialogue and live translation are outside this release. This is an independent fan project unaffiliated with Rockstar Games or Take-Two Interactive.


## 构建

在 Windows x64、Python 3.13 和 PowerShell 7 环境执行以下命令。

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

GitHub Actions 在 main 分支推送或手动触发时构建并测试单文件程序。产物保留 14 天。运行 ViceWave.exe --self-test 可离线验证库和合成音频匹配，不会开启麦克风。

## 资源

- 识别算法参考 [Veyra-LocalizationPlus](https://github.com/liusihang/Veyra-LocalizationPlus)，代码许可见 LICENSE。vendor 内的 audfprint 代码保留 MIT 许可。
- 构建时下载 [Radio 2026.12.7](https://github.com/liusihang/Veyra-LocalizationPlus/releases/tag/localizationplus-db-2026.12.7) 并校验 SHA-256。翻译见 [LocalizationPlus](https://github.com/liusihang/GTAVI-LocalizationPlus-Translations)。
- 台标来自 [Leonidex](https://leonidex.com/wiki/radio)。第三方台标、游戏原文和数据不包含在代码许可中，保留原权利归属。仅供个人使用。此项目为非官方玩家工具，与 Rockstar Games 及 Take-Two Interactive 无关联。

