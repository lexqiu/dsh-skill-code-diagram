# -*- coding: utf-8 -*-
"""dg —— 用 Pillow 画中文示意图的助手。

只做"结构清楚、字不乱、箭头不歪"的图：
分层图、时序图、流程图、对比条。

用法（完整示例见 examples/）：

    import sys; sys.path.insert(0, r"C:\\Users\\29164\\.dsh\\skills\\code-diagram")
    import dg

    c = dg.Canvas(1300, 900, title="数据从应用层到物理层")
    c.layer_stack([
        dg.Row("第 5 层\\n应用层", [dg.Block("报文", 400)]),
        ...
    ])
    c.save(r"...\\01-五层封装.png")

画完必须用 read_image 看一眼。代码跑通不等于图画对了。
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- 字体与配色

_FONT_CANDIDATES = (
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\Deng.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
)

INK = "#1f2328"        # 正文
MUTED = "#57606a"      # 次要说明
BORDER = "#9aa4b2"     # 描边
LINE = "#30363d"       # 箭头

# 一套浅色填充，按顺序取即可
PALETTE = (
    "#dbeafe",  # 蓝
    "#ffedd5",  # 橙
    "#dcfce7",  # 绿
    "#fce7f3",  # 粉
    "#ede9fe",  # 紫
    "#fef9c3",  # 黄
    "#e5e7eb",  # 灰
)

_font_path_cache: str | None = None


def font_path() -> str:
    global _font_path_cache
    if _font_path_cache and os.path.exists(_font_path_cache):
        return _font_path_cache
    for p in _FONT_CANDIDATES:
        if os.path.exists(p):
            _font_path_cache = p
            return p
    raise RuntimeError("找不到中文字体；请把系统里任意中文字体路径加进 _FONT_CANDIDATES")


# ---------------------------------------------------------------- 数据结构


@dataclass
class Block:
    """layer_stack 里的一块。width 是像素宽，text 可用 \\n 换行。"""

    text: str
    width: int
    fill: str = PALETTE[0]
    size: int = 22


@dataclass
class Row:
    """layer_stack 的一行：左边是层标签，右边是按顺序拼起来的块。"""

    label: str
    blocks: list[Block] = field(default_factory=list)
    unit: str = ""
    fill: str = "#f7f9fc"


@dataclass
class Step:
    """sequence 的一步：从 src 指向 dst。style: solid / dashed / note。"""

    src: int
    dst: int
    text: str
    style: str = "solid"


# ---------------------------------------------------------------- 画布


class Canvas:
    def __init__(self, width: int = 1200, height: int = 800, title: str | None = None,
                 footnote: Sequence[str] | None = None, margin: int = 40):
        self.width = width
        self.height = height
        self.margin = margin
        self.img = Image.new("RGB", (width, height), "white")
        self.d = ImageDraw.Draw(self.img)
        self._fonts: dict[int, ImageFont.FreeTypeFont] = {}
        self._footnotes = list(footnote or [])

        if title:
            self.d.text((margin, 26), title, font=self.font(34), fill=INK)

    # -- 基础 ---------------------------------------------------------

    def font(self, size: int) -> ImageFont.FreeTypeFont:
        if size not in self._fonts:
            self._fonts[size] = ImageFont.truetype(font_path(), size)
        return self._fonts[size]

    def measure(self, text: str, size: int = 22) -> tuple[int, int]:
        b = self.d.multiline_textbbox((0, 0), text, font=self.font(size), spacing=6)
        return b[2] - b[0], b[3] - b[1]

    def text(self, x: int, y: int, s: str, size: int = 22, fill: str = INK) -> None:
        self.d.multiline_text((x, y), s, font=self.font(size), fill=fill, spacing=6)

    def ensure_height(self, need: int) -> None:
        if need <= self.height:
            return
        new = Image.new("RGB", (self.width, need), "white")
        new.paste(self.img, (0, 0))
        self.img = new
        self.d = ImageDraw.Draw(new)
        self.height = need

    # -- 图元 ---------------------------------------------------------

    def box(self, x: int, y: int, w: int, h: int, label: str,
            fill: str = "#eef2f7", outline: str = BORDER, size: int = 22,
            radius: int = 10, ink: str = INK, width: int = 2) -> None:
        """圆角矩形 + 水平垂直居中的文字；文字放不下时自动缩小字号。"""
        self.d.rounded_rectangle([x, y, x + w, y + h], radius=radius,
                                 fill=fill, outline=outline, width=width)
        s = label
        while size > 13 and self.measure(s, size)[0] > w - 16:
            size -= 1
        tw, th = self.measure(s, size)
        self.d.multiline_text((x + (w - tw) / 2, y + (h - th) / 2), s,
                              font=self.font(size), fill=ink, spacing=6)

    def arrow(self, x1: float, y1: float, x2: float, y2: float,
              color: str = LINE, width: int = 2, dashed: bool = False,
              head: int = 11) -> None:
        if dashed:
            self._dashed(x1, y1, x2, y2, color, width)
        else:
            self.d.line([(x1, y1), (x2, y2)], fill=color, width=width)
        ang = math.atan2(y2 - y1, x2 - x1)
        for da in (0.42, -0.42):
            self.d.line([(x2, y2),
                         (x2 - head * math.cos(ang - da), y2 - head * math.sin(ang - da))],
                        fill=color, width=width)

    def _dashed(self, x1, y1, x2, y2, color, width, dash=9, gap=7):
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist == 0:
            return
        dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
        t = 0.0
        while t < dist:
            e = min(t + dash, dist)
            self.d.line([(x1 + dx * t, y1 + dy * t), (x1 + dx * e, y1 + dy * e)],
                        fill=color, width=width)
            t = e + gap

    def tag(self, x: int, y: int, s: str, fill: str = "#fef9c3", size: int = 18) -> None:
        """小标签块，用来标注状态、序号。"""
        tw, th = self.measure(s, size)
        self.d.rounded_rectangle([x, y, x + tw + 18, y + th + 12], radius=6,
                                 fill=fill, outline=BORDER, width=1)
        self.d.text((x + 9, y + 6), s, font=self.font(size), fill=INK)

    # -- 布局 ---------------------------------------------------------

    def layer_stack(self, rows: list[Row], x: int | None = None, y: int | None = None,
                    label_w: int = 220, row_h: int = 120, gap: int = 14,
                    block_x: int | None = None) -> int:
        """纵向层叠：左边标签，右边块序列从左往右拼。返回画完之后的下边缘 y。"""
        x = self.margin if x is None else x
        y = 112 if y is None else y
        block_x = x + label_w + 40 if block_x is None else block_x

        for row in rows:
            self.d.rounded_rectangle([x, y, x + label_w, y + row_h - 8], radius=12,
                                     fill=row.fill, outline=BORDER, width=2)
            lines = row.label.split("\n")
            ty = y + 12
            for i, line in enumerate(lines):
                size = 24 if i == len(lines) - 1 else 18
                self.d.text((x + 16, ty), line, font=self.font(size),
                            fill=INK if size == 24 else MUTED)
                ty += self.measure(line, size)[1] + 6
            if row.unit:
                self.d.text((x + 16, y + row_h - 44), row.unit, font=self.font(18), fill=MUTED)

            bx = block_x
            bh = row_h - 30
            for b in row.blocks:
                self.box(bx, y + 15, b.width, bh, b.text, fill=b.fill, size=b.size)
                bx += b.width
            y += row_h + gap

        self.ensure_height(y + 72)
        return y

    def sequence(self, actors: Sequence[str], steps: Sequence[Step],
                 x: int | None = None, y: int | None = None, width: int | None = None,
                 head_h: int = 56, row_gap: int = 62, tail: int = 40) -> int:
        """时序图：竖线代表参与者，横向箭头代表消息。返回下边缘 y。"""
        n = len(actors)
        if n < 2:
            raise ValueError("sequence 至少需要两个参与者")
        x = self.margin if x is None else x
        y = 150 if y is None else y
        width = (self.width - 2 * self.margin) if width is None else width

        if n == 2:
            xs = [x + width * 0.18, x + width * 0.82]
        else:
            step = width / (n - 1)
            xs = [x + step * i for i in range(n)]
            xs = [min(max(px, x + 60), x + width - 60) for px in xs]

        for name, px in zip(actors, xs):
            tw, th = self.measure(name, 20)
            self.box(int(px - tw / 2 - 14), y, tw + 28, head_h, name,
                     fill="#e8eef7", size=20)

        bottom = y + head_h + row_gap * len(steps) + tail
        for px in xs:
            self.d.line([(px, y + head_h), (px, bottom)], fill="#c3cbd6", width=2)

        ey = y + head_h + row_gap * 0.75
        for i, st in enumerate(steps, start=1):
            x1, x2 = xs[st.src], xs[st.dst]
            direction = 1 if x2 > x1 else -1
            self.arrow(x1 + 4 * direction, ey, x2 - 4 * direction, ey,
                       dashed=(st.style == "dashed"))
            size = 19
            while size > 13 and self.measure(st.text, size)[0] > abs(x2 - x1) - 24:
                size -= 1
            tw, _ = self.measure(st.text, size)
            self.d.text((((x1 + x2) / 2 - tw / 2, ey - 30)), st.text,
                        font=self.font(size), fill=INK)
            self.d.text((x + 6, ey - 12), str(i), font=self.font(17), fill=MUTED)
            ey += row_gap

        self.ensure_height(bottom + 40)
        return bottom

    def chain(self, items: Sequence[str], y: int = 300,
              x: int | None = None, width: int | None = None,
              box_h: int = 84, gap: int = 56, size: int = 20) -> int:
        """横向流程：等宽方块 + 箭头串联。返回下边缘 y。"""
        x = self.margin if x is None else x
        width = (self.width - 2 * self.margin) if width is None else width
        n = len(items)
        if n == 0:
            return y
        bw = (width - gap * (n - 1)) / n
        for i, it in enumerate(items):
            bx = x + i * (bw + gap)
            self.box(int(bx), y, int(bw), box_h, it, fill=PALETTE[i % len(PALETTE)])
            if i < n - 1:
                self.arrow(int(bx + bw) + 6, y + box_h / 2,
                           int(bx + bw) + gap - 6, y + box_h / 2)
        return y + box_h

    # -- 收尾 ---------------------------------------------------------

    def _content_bottom(self) -> int:
        """最后一个含非白像素的行号；用来把脚注贴到内容下面、并裁掉多余白边。"""
        import numpy as np

        arr = np.asarray(self.img)
        rows = np.where((arr < 250).any(axis=2).any(axis=1))[0]
        return int(rows[-1]) if len(rows) else 0

    def save(self, path: str, trim: bool = True) -> str:
        """写文件。脚注紧跟内容底部；trim=True 时裁掉下方多余白边。"""
        if self._footnotes:
            cy = self._content_bottom() + 36
            for line in self._footnotes:
                self.ensure_height(cy + 40)
                self.d.text((self.margin, cy), line, font=self.font(19), fill=MUTED)
                cy += 28
        if trim:
            bottom = self._content_bottom() + 40
            if 120 < bottom < self.height:
                self.img = self.img.crop((0, 0, self.width, bottom))
                self.height = bottom
                self.d = ImageDraw.Draw(self.img)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.img.save(path)
        return os.path.abspath(path)
