# code-diagram

DSH(DeepSeek Harness)的一个 skill:**用代码画中文示意图**,不接图像生成模型。

教学图要的是字对、箭头对、对齐对。模型生图做不到这三样,代码可以。

## 能画什么

| 类型 | 方法 | 典型场景 |
| --- | --- | --- |
| 分层图 / 封装图 | `layer_stack` | OSI 五层、协议栈、一层套一层 |
| 时序图 | `sequence` | TCP 握手挥手、DNS 查询、HTTP 请求响应 |
| 流程图 | `chain` | A → B → C 的顺序步骤 |
| 任意结构 | `box` + `arrow` 手摆 | 拓扑、嵌套、决策分支 |

## 安装

把整个 `code-diagram` 目录放进 DSH 的 skills 目录:

Windows:

```
xcopy /E /I code-diagram "%USERPROFILE%\.dsh\skills\code-diagram"
```

macOS / Linux:

```
cp -r code-diagram ~/.dsh/skills/code-diagram
```

DSH 会自动发现 `~/.dsh/skills/<name>/SKILL.md`。装好后对 agent 说"画图""配个图"就会触发。

## 依赖

只需要 **Pillow**。DSH 自带的 Python 运行时已经包含。

```
python -c "import PIL; print(PIL.__version__)"
```

没有的话:

```
pip install pillow
```

## 用法

```python
import sys
sys.path.insert(0, r"C:\Users\<you>\.dsh\skills\code-diagram")
import dg

c = dg.Canvas(1200, 600, title="TCP 三次握手")
c.sequence(
    ["客户端", "服务端"],
    [
        dg.Step(0, 1, "SYN, seq=x"),
        dg.Step(1, 0, "SYN + ACK, seq=y, ack=x+1"),
        dg.Step(0, 1, "ACK, seq=x+1, ack=y+1"),
    ],
)
c.save("out.png")
```

跑现成的示例:

```
python examples/sequence.py
python examples/layer.py
```

## 设计取舍

- **只用 Pillow**。不引入 matplotlib / graphviz,少一个依赖少一个坑。
- **中文一律走 `Canvas.font()`**。它会在系统里按顺序找微软雅黑 / 黑体 / 宋体 / 苹方 / Noto CJK,找不到就报错,不会静默画成方块。
- **文字放不下自动缩字号**。缩到 13 号还放不下,说明框给窄了,是布局问题不是字号问题。
- **不做自动布局**。分层、时序、串联这三种有固定套路,给成品函数;复杂的图自己摆坐标,可控性优先。
- **`save()` 自动裁白边**,脚注贴着内容走,不会在底部留一大块空。

## 目录

```
code-diagram/
├── SKILL.md            给 agent 的指令:何时画、用哪种布局、画完怎么检查
├── dg.py               绘图库
└── examples/
    ├── layer.py        分层图示例
    └── sequence.py     时序图示例
```

## 许可

MIT
