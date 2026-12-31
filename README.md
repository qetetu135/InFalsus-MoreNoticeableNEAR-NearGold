# InFalsus NearGold

把《In Falsus》游玩中的 **NEAR** 判定字样从银蓝色改成金黄色，方便在高速读谱时与 **EXACT** 区分。仅修改本地 NEAR 资源包，不涉及分数、判定窗口或存档。

An unofficial Windows accessibility patch for In Falsus. It recolors only the NEAR judgment to gold. No game assets are distributed.

## 兼容范围

已验证 Windows Steam 版 1.5.0b（Build 27494335）的原版 NEAR 资源。工具校验文件 SHA-256，遇到陌生版本或其他改动会停止。无需 BepInEx。请先关闭游戏。

## 使用方法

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
