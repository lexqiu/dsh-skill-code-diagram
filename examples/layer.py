# -*- coding: utf-8 -*-
"""示例：分层图。数据从应用层到物理层，一层套一层。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dg

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "layer.png")

c = dg.Canvas(
    1300, 880,
    title="数据从应用层到物理层：一层套一层",
    footnote=["每往下一层，就多套一个首部（信封）；收端反过来逐层剥掉，叫解封装。"],
)

c.layer_stack(
    [
        dg.Row("第 5 层\n应用层",
               [dg.Block("报文", 400, dg.PALETTE[0])], unit="单位：报文"),
        dg.Row("第 4 层\n运输层",
               [dg.Block("TCP 首部", 150, dg.PALETTE[1]),
                dg.Block("报文", 400, dg.PALETTE[0])], unit="单位：报文段"),
        dg.Row("第 3 层\n网络层",
               [dg.Block("IP 首部", 150, dg.PALETTE[2]),
                dg.Block("TCP 首部", 150, dg.PALETTE[1]),
                dg.Block("报文", 400, dg.PALETTE[0])], unit="单位：分组"),
        dg.Row("第 2 层\n数据链路层",
               [dg.Block("帧头", 100, dg.PALETTE[3]),
                dg.Block("IP 首部", 150, dg.PALETTE[2]),
                dg.Block("TCP 首部", 150, dg.PALETTE[1]),
                dg.Block("报文", 400, dg.PALETTE[0]),
                dg.Block("帧尾", 80, dg.PALETTE[3])], unit="单位：帧"),
        dg.Row("第 1 层\n物理层",
               [dg.Block("0 1 1 0 1 0 0 1 1 1 0 1 …（比特流）", 880, dg.PALETTE[6])],
               unit="单位：比特"),
    ],
    label_w=220, row_h=120,
)

print(c.save(OUT))
