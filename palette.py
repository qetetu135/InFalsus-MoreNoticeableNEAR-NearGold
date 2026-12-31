"""Live NEAR preview from the local game's BC3 texture."""

import colorsys
import tkinter as tk
from tkinter import messagebox
import struct
import zlib
import near

BG = "#10141D"
PANEL = "#1B2230"
MUTED = "#A7B4C9"
WHITE = "#F4F6FA"
GOLD = "#FFD369"
W, H = 310, 205


def source(game):
    path = game / near.relative
    backup = path.with_suffix(".bundle.neargold.bak")
    data = (backup if backup.exists() else path).read_bytes()
    near.check(
        near.sha(data) == near.original, "找不到匹配的原版资源，请先用原工具恢复原版。"
    )
    blocks = near.unpack(data)[2][10220:]
    # The NEAR glyph fits inside x=128..383 and y=196..315.
    return b"".join(
        blocks[row * 2048 + 512 : row * 2048 + 1536] for row in range(49, 79)
    )


def texture(blocks, rgb):
    data = bytearray(blocks)
    if rgb is not None:
        near.tint(data, rgb)
    bgra = near.dec.decode_bc3(bytes(data), 256, 120)
    rgba = bytearray(bgra)
    rgba[0::4], rgba[2::4] = bgra[2::4], bgra[0::4]

    # Unity starts at bottom left. Tk expects top-down RGBA.
    def chunk(tag, payload):
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload))
        )

    lines = b"".join(
        b"\0" + rgba[y * 1024 : (y + 1) * 1024] for y in reversed(range(120))
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 256, 120, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(lines, 1))
        + chunk(b"IEND", b"")
    )


def gradient(w, h, rows):
    return tk.PhotoImage(
        data=f"P6\n{w} {h}\n255\n".encode() + b"".join(rows), format="PPM"
    )


def spectrum(hue):
    base = colorsys.hsv_to_rgb(hue, 1, 1)
    row = [1 - (1 - c) * x / (W - 1) for x in range(W) for c in base]
    return gradient(
        W, H, (bytes(round(c * 255 * (1 - y / (H - 1))) for c in row) for y in range(H))
    )


class Palette:
    def __init__(self, root, game):
        self.root = root
        self.game = game
        self.blocks = source(game)
        self.hue = 0
        self.busy = False
        self.pending = None
        root.title("NearGold   ·   NEAR 判定调色")
        root.resizable(False, False)
        root.configure(bg=BG)
        root.bind("<Escape>", lambda e: root.destroy())
        c = self.c = tk.Canvas(root, width=764, height=504, bg=BG, highlightthickness=0)
        c.pack()

        def label(x, y, t, size=10, color=WHITE, bold=False):
            return c.create_text(
                x,
                y,
                text=t,
                anchor="w",
                fill=color,
                font=("Microsoft YaHei UI", -size, "bold" if bold else "normal"),
            )

        label(26, 32, "NEAR 判定调色", 21, WHITE, True)
        label(603, 32, "IN FALSUS   /   NEARGOLD", 11, GOLD, True)
        c.create_line(26, 60, 738, 60, fill="#313949")
        label(26, 84, "选择颜色", 14, WHITE, True)
        label(386, 84, "实时预览", 14, WHITE, True)
        self.pad = tk.Canvas(
            c, width=W, height=H, highlightthickness=0, cursor="crosshair"
        )
        self.pad.place(x=26, y=105)
        self.strip = tk.Canvas(
            c, width=W, height=20, highlightthickness=0, cursor="crosshair"
        )
        self.strip.place(x=26, y=324)
        self.rainbow = gradient(
            W,
            20,
            [
                bytes(
                    round(255 * v)
                    for x in range(W)
                    for v in colorsys.hsv_to_rgb(x / (W - 1), 1, 1)
                )
            ]
            * 20,
        )
        self.strip.create_image(0, 0, image=self.rainbow, anchor="nw")
        for ev in ("<Button-1>", "<B1-Motion>"):
            self.pad.bind(ev, self.pick)
            self.strip.bind(ev, self.slide)
        self.swatch = c.create_rectangle(26, 365, 65, 403, width=1, outline=MUTED)
        self.code = tk.StringVar()
        self.entry = tk.Entry(
            c,
            textvariable=self.code,
            bg=PANEL,
            fg=WHITE,
            insertbackground=WHITE,
            font=("Consolas", -18),
            relief="flat",
            justify="center",
        )
        self.entry.place(x=74, y=365, width=116, height=38)
        self.code.trace_add("write", self.typed)
        self.entry.bind("<Return>", lambda e: self.typed())
        self.entry.bind("<Control-a>", lambda e: self.entry.select_range(0, "end"))
        for i, col in enumerate(
            ["#FFB800", "#FF5835", "#FF50AC", "#64EDAC", "#45CFFF", "#B393FF"]
        ):
            btn = tk.Button(
                c,
                bg=col,
                activebackground=col,
                bd=0,
                cursor="hand2",
                command=lambda v=col: self.code.set(v),
            )
            btn.place(x=202 + i * 23, y=370, width=19, height=28)
        self.frames = []
        for y, title in [(105, "原版"), (259, "自定义")]:
            frame = tk.Canvas(
                c, bg="#192535", width=352, height=144, highlightthickness=0
            )
            frame.place(x=386, y=y)
            frame.create_text(
                14,
                16,
                anchor="w",
                text=title,
                fill=MUTED,
                font=("Microsoft YaHei UI", -12),
            )
            self.frames.append(frame)
        self.orig = tk.PhotoImage(data=texture(self.blocks, None))
        self.frames[0].create_image(176, 78, image=self.orig)
        self.result = self.frames[1].create_image(176, 78)
        self.tag = self.frames[1].create_text(
            338, 16, anchor="e", fill=WHITE, font=("Consolas", -14)
        )
        c.create_line(26, 425, 738, 425, fill="#313949")
        self.status = label(26, 463, "", 13, MUTED)

        def button(x, text, action, bg, fg):
            b = tk.Button(
                c,
                text=text,
                command=action,
                bg=bg,
                fg=fg,
                relief="flat",
                bd=0,
                cursor="hand2",
                font=("Microsoft YaHei UI", -14, "bold"),
            )
            b.place(x=x, y=442, width=128, height=42)
            return b

        button(470, "取消", root.destroy, PANEL, WHITE)
        self.apply = button(610, "应用颜色", self.save, GOLD, BG)
        self.code.set("#FFB800")
        root.update_idletasks()
        root.geometry(
            f"+{max(0, (root.winfo_screenwidth() - 764) // 2)}+{max(0, (root.winfo_screenheight() - 560) // 2)}"
        )
        root.lift()
        root.attributes("-topmost", True)
        root.after(350, lambda: root.attributes("-topmost", False))

    def pick(self, e):
        self.sat = max(0, min(1, e.x / (W - 1)))
        self.val = max(0, min(1, 1 - e.y / (H - 1)))
        self.sync()

    def slide(self, e):
        self.hue = max(0, min(1, e.x / (W - 1)))
        self.sync()

    def sync(self):
        self.busy = True
        self.code.set(
            "#"
            + bytes(
                round(255 * v)
                for v in colorsys.hsv_to_rgb(self.hue, self.sat, self.val)
            )
            .hex()
            .upper()
        )
        self.busy = False
        self.refresh()

    def typed(self, *_):
        if self.busy:
            return
        try:
            rgb = bytes.fromhex(near.normalize(self.code.get()))
        except RuntimeError:
            self.apply.config(state="disabled")
            self.c.itemconfig(
                self.status, text="请输入六位色号，例如 #FF6600", fill="#FF9582"
            )
            if self.pending:
                self.root.after_cancel(self.pending)
            self.pending = None
            return
        hue, self.sat, self.val = colorsys.rgb_to_hsv(*(v / 255 for v in rgb))
        if self.sat:
            self.hue = hue
        self.refresh()

    def refresh(self):
        self.apply.config(state="normal")
        self.c.itemconfig(
            self.status, text="仅预览本地贴图。应用前请退出游戏。", fill=MUTED
        )
        if not self.pending:
            self.pending = self.root.after(10, self.draw)

    def draw(self):
        self.pending = None
        code = near.normalize(self.code.get())
        self.c.itemconfig(self.swatch, fill="#" + code)
        if getattr(self, "last", None) != self.hue:
            self.last = self.hue
            self.field = spectrum(self.hue)
            self.pad.delete("all")
            self.pad.create_image(0, 0, image=self.field, anchor="nw")
        self.pad.delete("cursor")
        self.strip.delete("cursor")
        x, y = self.sat * (W - 1), (1 - self.val) * (H - 1)
        hx = self.hue * (W - 1)
        for color, width in [("black", 4), ("white", 2)]:
            self.pad.create_oval(
                x - 7, y - 7, x + 7, y + 7, outline=color, width=width, tags="cursor"
            )
            self.strip.create_rectangle(
                hx - 3, 1, hx + 3, 19, outline=color, width=width, tags="cursor"
            )
        self.preview = tk.PhotoImage(data=texture(self.blocks, bytes.fromhex(code)))
        self.frames[1].itemconfig(self.result, image=self.preview)
        self.frames[1].itemconfig(self.tag, text="#" + code)

    def save(self):
        try:
            code = near.normalize(self.code.get())
            if self.pending:
                self.root.after_cancel(self.pending)
                self.draw()
            near.patch("apply", self.game, code)
        except Exception as exc:
            messagebox.showerror(
                "无法应用颜色",
                "请先退出游戏，并检查原版备份。\n" + str(exc),
                parent=self.root,
            )
            return
        self.c.itemconfig(
            self.status, text=f"已应用 #{code}，下次启动游戏生效。", fill="#73E8B4"
        )


def launch(game):
    root = tk.Tk()
    app = Palette(root, game)
    root.mainloop()
