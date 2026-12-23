# Vice Wave · GTA VI 电台、NPC 对话与警用通讯双语字幕

**PS5 主屏玩 GTA 6，笔记本副屏看双语字幕。**

我玩 GTA VI 时，PS5 接在主屏上，旁边摆着一台 Windows 笔记本。开车听电台时，我想知道主持人在聊什么，又不想让额外的字幕挡住路面。于是我把笔记本当成了字幕副屏，想看翻译时，往旁边瞥一眼就行。

Vice Wave 通过笔记本麦克风收听电视或音箱外放的游戏声音。匹配到库里的电台节目、播客、NPC 对话或警用通讯后，英文原文和简体中文翻译就会显示在笔记本上。主屏照常显示游戏画面，无需采集卡，笔记本也不用连接 PS5。

Xbox 玩家也可以用同样的方式。如果游戏声音只从耳机里播放，笔记本麦克风就听不到了。

[下载 Windows x64 单文件版](https://github.com/dachengzi6661/ViceWave/releases/latest/download/ViceWave.exe) · [版本与校验值](https://github.com/dachengzi6661/ViceWave/releases/latest) · [English](#english) · [反馈问题](https://github.com/dachengzi6661/ViceWave/issues)

![双语滚动字幕，使用示例台词演示布局](docs/Preview.png)

## 第一次使用

1. 下载并运行 **ViceWave.exe**。首次打开需等待程序解包。界面使用本机 Chrome，未安装时尝试系统默认浏览器。
2. 移动鼠标唤出工具栏，选择麦克风。默认「内置阵列」只匹配 Intel 麦克风阵列。其他电脑请在深色麦克风菜单选择具体输入设备。
3. 播放一段清晰的电台口播或播客，点击「开始识别」。若始终无法锁定，可尝试关闭麦克风降噪，让电脑靠近音箱。
4. 按 **I** 进入单句沉浸模式，按 **Esc** 返回。点击「双语」可只显示中文。

![单句沉浸模式](docs/Immersive.png)

## 收听时会发生什么

- **锁定与校准**　连续匹配同一节目后启动字幕。遇到短暂噪声时会推算进度，重新命中后校准。连续 16 秒没有可靠匹配就解除锁定，静音时更快。
- **待机**　无电台时显示时钟。若已开始识别，待机期间麦克风仍在工作。点击「停止识别」或关窗结束收音。
- **本机处理**　音频仅在内存中用于指纹匹配。字幕库、程序和 22 个台标随 Windows 版提供。界面服务只绑定本机回环地址，运行识别无需联网。

![无信号时的待机画面](docs/Standby.png)

## NPC 对话与警用通讯（实验功能）

**NPC 对话** 随 EXE 提供。两组对话同时出现时，按 **1** 或 **2** 锁定，也可以点选下方台词。按 **0** 恢复自动跟随。连续 8 秒没有匹配时自动解锁。按库内对话组跟踪，无法凭声音确定屏幕上的人物。

![NPC 对话选择，模拟演示](docs/NPC.png)

**警用通讯** 需要[单独下载 Police.zip](https://github.com/dachengzi6661/ViceWave/releases/latest/download/Police.zip)。解压后将整个 Police 文件夹放在 ViceWave.exe 同一目录，重启应用。已有相同版本数据可直接保留。解压后约占 1.55 GB。

```text
ViceWave.exe
Police/
  offsets.npy
  packed.npy
  tracks.sqlite
  subtitles.zh-Hans.sqlite
```

警讯优先进入单句模式，红蓝渐变每 4 秒循环一次。系统启用减少动态效果时背景静止。使用精简指纹索引，未使用额外 DCT 和频谱模板。NPC 和警讯均已做离线验证，尚未验证真实外放识别率。

## 支持范围

当前预览版使用 2026.12.7 电台库，包含 5,109 条音轨。另有 35,485 条 NPC 音轨，并支持可选警用库。部分音轨缺字幕。暂不支持歌曲歌词、任务对白或任意语音翻译。多台共用的片段可能显示通用封面。扫光按整句时间推进。音量、回声、背景音和麦克风处理都会影响识别，时间轴推算可能短暂失准。

## English

**I play GTA VI (GTA 6) on my PS5 with the game on my main screen and a Windows laptop beside it.** When I’m driving around listening to the radio, I can glance at the laptop to see what the hosts are saying without covering up the road.

Vice Wave uses the laptop microphone to hear game audio from the TV or speakers. It matches supported radio shows, podcasts, NPC conversations and police dispatches offline, then displays English captions with Simplified Chinese translations on the laptop. The interface is in Chinese.

The same setup works with Xbox. No capture card or direct connection between the laptop and console is required. If all game audio goes to headphones, the laptop microphone won’t hear it.

[Download ViceWave.exe for Windows x64](https://github.com/dachengzi6661/ViceWave/releases/latest/download/ViceWave.exe). Choose a microphone, then click **开始识别** to listen. Press **I** for a single large caption and **Esc** to return. The clock screen continues listening until you click **停止识别** or close the window. Microphone audio stays in memory on your PC.

Indexed radio, podcasts and NPC conversations are included. Press **1** or **2** to follow a conversation group and **0** to resume automatic selection. For optional police dispatch, extract [Police.zip](https://github.com/dachengzi6661/ViceWave/releases/latest/download/Police.zip) next to ViceWave.exe and restart. Both NPC and police recognition are experimental. Music, mission dialogue and general live translation are unsupported. This is an independent fan project unaffiliated with Rockstar Games or Take-Two Interactive.


## 构建

在 Windows x64、Python 3.13 和 PowerShell 7 环境执行以下命令。

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

GitHub Actions 在 main 分支推送或手动触发时构建并测试单文件程序。产物保留 14 天。运行 ViceWave.exe --self-test 可离线验证库和合成音频匹配，不会开启麦克风。

可选警用包由独立 Linux 任务构建，完整命令见 [Windows EXE 工作流](.github/workflows/windows.yml)。构建会校验上游压缩包和重建索引的 SHA-256。

## 资源

- 识别算法参考 [Veyra-LocalizationPlus](https://github.com/liusihang/Veyra-LocalizationPlus)，代码许可见 LICENSE。vendor 内的 audfprint 代码保留 MIT 许可。
- 构建时下载 [Radio、NPC 和 Police 2026.12.7](https://github.com/liusihang/Veyra-LocalizationPlus/releases/tag/localizationplus-db-2026.12.7) 并校验 SHA-256。翻译见 [LocalizationPlus](https://github.com/liusihang/GTAVI-LocalizationPlus-Translations)。
- 台标来自 [Leonidex](https://leonidex.com/wiki/radio)。第三方台标、游戏原文和数据不包含在代码许可中，保留原权利归属。仅供个人使用。此项目为非官方玩家工具，与 Rockstar Games 及 Take-Two Interactive 无关联。

