# -*- coding: utf-8 -*-
"""示例：时序图。TCP 三次握手。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dg

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sequence.png")

c = dg.Canvas(
    1200, 600,
    title="TCP 三次握手：谁先开口，谁要确认什么",
    footnote=["握手的目的不是打个招呼，是双方各自确认一次：我能发、你能收。"],
)
c.sequence(
    ["客户端", "服务端"],
    [
        dg.Step(0, 1, "SYN, seq=x"),
        dg.Step(1, 0, "SYN + ACK, seq=y, ack=x+1"),
        dg.Step(0, 1, "ACK, seq=x+1, ack=y+1"),
    ],
    y=110,
)

print(c.save(OUT))
