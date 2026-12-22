# Vice Wave

在 Windows 上通过内置 Intel 麦克风阵列匹配电台和播客，显示本地中英文字幕。只支持数据库已收录的音频。没有通用语音翻译或歌曲识别。

## 使用

运行 ViceWave.exe，移动鼠标后点击「开始识别」。按 I 切换单句沉浸模式，Esc 退出。停止识别或关闭窗口即可结束收音。程序仅在本机回环地址提供界面。音频仅在内存中处理。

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
- 台标来自 [Leonidex](https://leonidex.com/wiki/radio)。第三方台标、游戏原文和数据不包含在代码许可中，保留原权利归属。仅供个人使用。
