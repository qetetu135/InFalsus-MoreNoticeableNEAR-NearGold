# InFalsus NearGold

让《In Falsus》的 **NEAR** 判定更容易辨认。默认将银蓝色改成金黄色，也可以自选颜色。**EXACT** 保持原样，分数、判定窗口和存档不受影响。

![实机判定对比。左侧为原版银蓝色 NEAR，右侧为金黄色 NEAR，两侧均保留 EXACT 作为参照。](docs/comparison.png)

<details>
<summary>查看两张原始截图</summary>

对比图取自两次游玩。为了方便比较，左图将相距较远的两个判定分别取景后并排展示，右图保留了两个判定的原始间距。两图均未调整颜色。

**原版**

![原版 NEAR 与 EXACT 判定](docs/before.png)

**金黄色**

![应用 NearGold 后的 NEAR 与 EXACT 判定](docs/after.png)

</details>

NearGold is an unofficial Windows accessibility patch for In Falsus. Choose gold or a custom color for NEAR. The patch runs locally and includes no game bundles.

## 兼容范围

已验证 Windows Steam 版 1.5.0b（Build 27494335）的原版 NEAR 资源。工具校验文件 SHA-256，遇到陌生版本或其他改动会停止。无需 BepInEx。请先关闭游戏。

## 双击使用

先解压完整项目，退出游戏。需要 Windows 和 Python（推荐 3.10）。第一次运行会在项目目录创建虚拟环境，并联网安装依赖。以后可以离线使用。

| 双击文件 | 效果 |
| --- | --- |
| `1-Gold.cmd` | 使用经典金黄色 |
| `2-Restore.cmd` | 恢复原版银色 |
| `3-Color.cmd` | 直接打开调色窗口，拖动调色盘或输入色号，实时预览 NEAR |

双击 `3-Color.cmd` 后，在彩虹条上选色相，在上方色板调节饱和度和亮度。也可以点选预设色，或输入六位色号（例如 `#FF6600`）。右侧显示本地原版和改色后的贴图。点击「应用颜色」才会写入游戏，按 Esc 可关闭窗口。调色窗口需要 Python 自带的 Tcl/Tk 组件。

工具会自动查找 Steam 库。找不到时请粘贴包含 `infalsus.exe` 的目录。自定义颜色保留原始明暗和透明度，游戏内颜色会受压缩和场景影响。可以直接切换颜色，无需先恢复。请保留资源旁的 `.neargold.bak` 和 `.neargold.colors` 文件，用于校验和恢复。

旧版独立脚本用户请先用原工具还原一次，再使用本版。

## 命令行使用方法

安装 Python 3.10，在项目目录打开 PowerShell。将第一行示例路径改为实际包含 `infalsus.exe` 的文件夹。

```powershell
$game = "C:\SteamLibrary\steamapps\common\In Falsus"
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe near.py check $game
.\.venv\Scripts\python.exe near.py apply $game
```

看到 `OK apply` 后正常启动游戏。原始文件备份在对应资源包旁，后缀为 `.bundle.neargold.bak`。请保留备份。

## 恢复

退出游戏，在同一 PowerShell 窗口运行以下命令。

```powershell
.\.venv\Scripts\python.exe near.py restore $game
```

游戏更新或 Steam 文件验证可能覆盖改色。若备份丢失或资源版本变化，可以用 Steam 验证游戏文件恢复官方版本，这也可能覆盖其他本地修改。不要把旧备份强行覆盖到新版游戏。

## 原理与测试

工具在本机解压 UnityFS，修改 BC3 色块中的 RGB565 端点，保留透明通道和颜色索引。重新封装后验证解码结果，再替换文件。

`python test_near.py` 检查对未知文件的保护。附加原始资源包路径可在临时目录中测试安装、重复安装、运行中保护和还原。请勿将游戏资源或备份提交到仓库。

## 许可

MIT 许可仅适用于本项目代码及文档。游戏及美术素材归原权利人所有。本项目与游戏开发商无关联。
