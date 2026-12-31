import os
import re
import sys
import subprocess
from pathlib import Path
import near


def find_game():
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            steam = Path(winreg.QueryValueEx(key, "SteamPath")[0])
    except OSError:
        steam = (
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
            / "Steam"
        )
    libraries = [steam]
    config = steam / "steamapps/libraryfolders.vdf"
    if config.is_file():
        paths = re.findall(
            r'"path"\s+"([^"]+)"', config.read_text(encoding="utf-8", errors="replace")
        )
        libraries.extend(Path(p) for p in paths)
    for library in libraries:
        game = library / "steamapps/common/In Falsus"
        if (game / "infalsus.exe").is_file() and (game / near.relative).is_file():
            return game
    return Path(input("请粘贴包含 infalsus.exe 的文件夹路径：").strip().strip('"'))


def choose():
    value = input(
        "输入颜色代码（例如 #FF6600），直接回车打开系统选色器，Q 取消："
    ).strip()
    if value.lower() == "q":
        return None
    if not value:
        try:
            import tkinter as tk
            from tkinter.colorchooser import askcolor

            root = tk.Tk()
            root.withdraw()
            try:
                value = askcolor(color="#FFB800", parent=root, title="NEAR 判定颜色")[1]
            finally:
                root.destroy()
            if not value:
                return None
        except ImportError:
            value = input("系统选色器不可用，请输入六位颜色代码：")
    return near.normalize(value)


def main(mode, game):
    print("In Falsus  |  NEAR 判定颜色")
    print("游戏目录", game)
    color = choose() if mode == "custom" else None
    if mode == "custom" and color is None:
        print("已取消")
        return
    near.patch("apply" if mode == "custom" else mode, game, color)
    print("完成。下次启动游戏即可看到效果。")


if __name__ == "__main__":
    try:
        main(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else find_game())
    except (
        RuntimeError,
        OSError,
        subprocess.SubprocessError,
        ValueError,
        EOFError,
    ) as exc:
        sys.exit("操作失败，请检查游戏版本、目录和备份，并退出游戏。\\n" + str(exc))
