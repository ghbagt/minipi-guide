# 02　Python 基础：把“前进、左转、停下”写成数据和程序

**本章能做什么**　用变量保存速度，用列表组织动作，用循环逐段计算，并用启动参数切换左右转。示例只做计算和打印，一次运行在普通电脑上即可完成。随课程提供的程序是 [motion_values.py](../examples/basics/motion_values.py)，只使用 Python 标准库。

**输入位置**　首选已经按第 1 章准备好的小派 SSH 窗口，先进入 `$LAB/minipi-guide`。使用自己电脑时，在包含 `README.md` 的仓库根目录打开终端。下文 Bash 里的 `python3` 在 Windows PowerShell 中通常可以换成 `py -3`。示例支持 Python 3.8 及以上。

## 步骤 1　分清 Bash 和 Python 的输入位置

**原理**　Bash 解释 `cd`、`ls` 等命令。启动 Python 解释器以后，每次回车就会执行一条 Python 语句；将多条语句写入 .py 文件，则可以重复运行同一套步骤。

**在小派 Bash 输入：**

```bash
cd -- "$LAB/minipi-guide" && pwd -P
python3 --version
python3
```

- 第一行进入仓库根目录并打印位置。使用本机时，直接在已解压的仓库根目录打开终端即可。
- `--version` 仅列出解释器版本；不带文件名启动会进入 Python 交互模式，提示符变成 `>>>`。
- 在出现 `>>>` 的窗口输入下面两行，只输入代码框中的内容：

```python
print("Mini Pi")
print(2 + 3)
```

`print(…)` 调用内置输出函数。`"Mini Pi"` 是字符串，双引号划定文字的边界；`2 + 3` 是整数表达式，会先求和再交给 `print`。

**运行通关结果**　两行输出依次是 `Mini Pi` 和 `5`。接下来保留这个 Python 窗口。如果需要回到 Bash，在 `>>>` 输入 `exit()`。看到 `SyntaxError` 且输入的是 `cd …` 时，应检查提示符。

**借助 AI 学习**

> 我先在 Bash 输入 python3，看到 >>> 后又输入 pwd。请问我现在由哪个程序解释文字？让我先猜它为什么找不到 pwd，再教我怎样退出。

## 步骤 2　用变量、数值和布尔表达式表示一个动作

**原理**　小派身体前方是正 x，机体绕向上的 z 轴向左偏航为正。前向速度记为 vx，单位 m/s，偏航角速度记为 wz，单位 rad/s。若保持恒定速度 t 秒并理想跟随，前向行程为 vx × t，朝向变化为 wz × t。本章的计算采用这个简化假设。

**在 `>>>` 逐行输入：**

```python
name = "left"
vx = 0.0
wz = 0.15
seconds = 0.8
print(type(name), type(seconds))
print(round(vx * seconds, 3), round(wz * seconds, 3))
print(wz > 0, seconds == 1.0)
```

| 代码 | 读法 |
| --- | --- |
| `name = "left"` | `=` 将右侧字符串赋给名字 `name`，以后可以通过这个名字读取它。 |
| `vx = 0.0`、`wz = 0.15` | 保存两个浮点数，即可表示小数的数值。此动作前向速度为零，角速度为正。 |
| `seconds = 0.8` | 保存持续时间。变量名直接说明单位，减少把秒和毫秒混用的机会。 |
| `type(...)` | 查询对象类型。字符串是 `str`，时间值是 `float`。 |
| `round(..., 3)` | `*` 表示相乘，`round` 将结果舍入到三位小数。默认打印时尾部的零可能省略。 |
| `wz > 0`、`seconds == 1.0` | 比较返回布尔值 `True` 或 `False`。`==` 比较两个值，赋值使用单个等号。 |

**运行通关结果**　最后三行应显示：

```text
<class 'str'> <class 'float'>
0.0 0.12
True False
```

自己把 `wz` 改为 `-0.15`，再执行后两条 `print`，预计偏航变化为 `-0.12`，第一项布尔结果也变为 `False`。

**借助 AI 学习**

> 假设我给绕 z 轴的角速度赋值 -0.2 rad/s，持续 0.5 s。先问我运动方向、单位和理想角度，再帮我检查计算。请用一个小例子说明 = 和 == 如何影响代码。

## 步骤 3　用元组、字典、列表组织动作

**原理**　将同一动作的两个数放进一个元组 `(vx, wz)`；用字典建立“动作名 → 速度元组”的对应关系；用列表记录执行顺序。后面的 ROS 程序会从相同意义的两个数构造速度消息。

**在 `>>>` 逐行输入：**

```python
velocities = {"forward": (0.05, 0.0), "left": (0.0, 0.15), "stop": (0.0, 0.0)}
plan = ["forward", "left", "stop"]
print(plan[0], len(plan))
selected = plan[1]
vx, wz = velocities[selected]
print(selected, vx, wz)
```

1. 花括号 `{…}` 建字典，冒号左边的字符串叫键，右边是它对应的值。元组用逗号分开同一动作的两个分量。
2. 方括号 `[…]` 建列表；本例按先后存三个字符串。
3. `plan[0]` 取得第一个名字，Python 下标从 0 开始。`len(plan)` 返回列表长度 3。
4. `plan[1]` 取得第二项 `"left"`，保存为 `selected`。
5. `velocities[selected]` 用这个动作名查字典。`vx, wz = …` 将两个数按顺序拆开赋值；这种写法叫解包。
6. `print` 用空格分隔输出多个对象。

**运行通关结果**　第一次打印 `forward 3`，第二次打印 `left 0.0 0.15`。试把 `selected = plan[2]`，再重新执行最后两行，应打印 `stop 0.0 0.0`。若查了字典中还没有的动作，Python 会给出 `KeyError` 和缺少的键名。

**借助 AI 学习**

> 给定一个动作字典和长度为 3 的动作列表，请出两个索引与解包的小问题。一题访问已有键，一题访问不存在的键；让我先预测结果。

## 步骤 4　用函数、条件和循环写自己的第一个 .py 文件

**原理**　函数把反复使用的计算命名，条件按输入选择输出，循环对一组动作重复操作。缩进告诉 Python 哪些语句属于同一个函数、循环或分支；统一用四个空格。

先在 `>>>` 输入 `exit()` 回到 Bash。**小派用户**可以用下面两行开一个只属于本次练习的小目录。本机 Windows 用户可以在自己的课程工作文件夹中新建 `my_preview.py`，用文本编辑器输入相同内容，然后以该文件所在目录为工作目录执行。

```bash
PRACTICE=$(mktemp -d -- "${LAB:?请先设置 LAB}/py.XXXXXX") && cd -- "$PRACTICE"
nano -I my_preview.py
```

第一行用 `mktemp -d` 建立新的 `py.随机字符` 目录，将路径记入 `PRACTICE` 并进入。第二行用 nano 打开新文件。没有 nano 时用 `cat > my_preview.py`，粘贴下列正文，末行按 Enter 后在空行按 Ctrl+D 结束。用 nano 时按 Ctrl+O、Enter、Ctrl+X 保存并退出。

**写入文件的完整内容：**

```python
def turn_name(wz):
    if wz > 0:
        return "left"
    if wz < 0:
        return "right"
    return "straight"

for wz in [0.15, -0.15, 0.0]:
    print(wz, turn_name(wz))
```

| 行 | 代码说明 |
| --- | --- |
| `def turn_name(wz):` | `def` 定义函数，括号中是接收输入的参数。冒号开启缩进代码块。 |
| `if wz > 0:`、`return "left"` | 只有值大于零才进入此分支。`return` 把字符串交回调用处，结束本次函数调用。 |
| `if wz < 0:`、`return "right"` | 前面的分支没有返回时，再检查是否负值。 |
| `return "straight"` | 回到函数体一级缩进。走到这里时两个判断均为假，当前数为零，对应没有偏航。 |
| `for wz in […]` | 从左到右把列表中的数依次赋给 wz，每个数都执行一次冒号后的循环体。 |
| `print(wz, turn_name(wz))` | 先调用函数得到文字，再打印本次的数值和文字。 |

回到 Bash 运行 `python3 my_preview.py`。Windows PowerShell 使用 `py -3 my_preview.py`。

**运行通关结果**

```text
0.15 left
-0.15 right
0.0 straight
```

给列表末尾补上 `-0.2`，再次运行，第四行应为 `-0.2 right`。出现 `IndentationError` 时，对照示例检查函数体的四格、分支内的八格，以及 `for` 行是否从最左边开始。

**借助 AI 学习**

> 我会贴一小段包含 def、if、return 和 for 的练习代码。请让我手动跟踪传入 -0.15 的每一步，只指出第一个理解偏差，让我自己修改。

## 步骤 5　运行配套示例，学会给程序传参数

**原理**　命令行参数使同一份程序接受不同的方向和时长。标准库 `argparse` 负责解析输入，`math` 可判断一个数是否有限。示例把动作的理想变化量打印到终端，暂时无需任何 ROS 环境。

**先回到仓库根目录。** 小派 Bash 使用 `cd -- "$LAB/minipi-guide"`。本机用户回到解压后的仓库，确认当前能看见 README.md。以下命令在 Bash 中执行；Windows PowerShell 把开头的 `python3` 换为 `py -3`。

```bash
python3 examples/basics/motion_values.py --help
python3 examples/basics/motion_values.py
python3 examples/basics/motion_values.py --turn right --seconds 1.0
```

- `--help` 将可用选项显示在终端。你应能找到 `--turn {left,right}` 和 `--seconds`。
- 第二行让 Python 读取并执行指定脚本。不传选项时，动作依次是前进、左转、停下，每段 0.8 秒。
- 第三行将转向设为右转、时长设为 1.0 秒。程序从三个动作的速度算出前向行程 `travel` 和偏航变化 `yaw`。这里的 `yaw` 输出指该段的角度变化量。

**运行通关结果**　默认执行应得到：

```text
forward: travel=0.040 m, yaw=0.000 rad
left: travel=0.000 m, yaw=0.120 rad
stop: travel=0.000 m, yaw=0.000 rad
```

最后一条命令的前两行应分别变成 `forward: travel=0.050 m, yaw=0.000 rad` 和 `right: travel=0.000 m, yaw=-0.150 rad`。能根据输入时长解释为什么两个绝对值都发生了变化。若出现 `can't open file`，用 `pwd` 检查是否回到仓库根目录；若提示 `invalid choice`，检查 `left` 与 `right` 的拼写。

**借助 AI 学习**

> 我准备运行 motion_values.py --turn right --seconds 1.0。请只给我 forward、right、stop 的速度，先让我预测三行输出。等我交出结果，再检查符号、单位和小数格式。

## 步骤 6　读懂配套源码，改一处输入验证推理

打开 [motion_values.py](../examples/basics/motion_values.py)，按下面顺序对照源文件。GitHub 的代码视图会显示行号。行号随你的修改变化时，用左栏给出的代码特征定位。

| 代码 | 原理和用法 |
| --- | --- |
| 文件开头的三重引号文字 | 模块的说明字符串；Python 将它存为 `__doc__`。 |
| `import argparse`、`import math` | 载入两个内置标准库模块，后面可通过 `模块名.功能` 调用它们。 |
| `VELOCITIES = {…}` 的四个条目 | 分别保存前进、左转、右转、停下对应的 `(vx, wz)`。全部大写是给常量命名的习惯。 |
| `def ideal_change(velocity, seconds):` | 定义函数。第一个参数是速度元组，第二个是时间。 |
| `vx, wz = velocity` | 将元组中的前向、偏航两个量取出。 |
| `return vx * seconds, wz * seconds` | 返回两个相乘后的数。逗号把两个结果组成一个元组。 |
| `def main():` | 将解析命令行和打印结果组织在一个函数里；空括号表示调用者无需传参数。 |
| `parser = argparse.ArgumentParser(description=__doc__)` | 创建参数解析器，将模块说明放进帮助信息。等号后的命名参数告诉它要设置哪一项。 |
| `parser.add_argument("--turn", …)` | 注册转向参数；`choices` 限定可选字符串，`default` 提供缺省值。 |
| `parser.add_argument("--seconds", …)` | 注册时长参数，`type=float` 把输入的文字转为小数。 |
| `args = parser.parse_args()` | 读取命令行并得到解析结果。点号访问 `args.turn` 和 `args.seconds`。 |
| `if not math.isfinite(…) or … <= 0:` | 检查时长是否无穷大、NaN 或小于等于零。任一错误条件成立就进入分支。 |
| `parser.error(…)` | 打印用法和原因，通过错误状态结束这次调用，避免继续计算不合理的时长。 |
| `actions = ["forward", args.turn, "stop"]` | 用选中的方向构造三段动作顺序。 |
| `for action in actions:` | 每次循环取出一个动作名字。 |
| `velocity = VELOCITIES[action]` | 用当前动作名作为字典键，查出一对速度。 |
| `travel, yaw = ideal_change(…)` | 调用函数，将返回的两个数分别保存。 |
| `print(f"…{travel:.3f}…")` | 开头的 `f` 启用格式化字符串。花括号嵌入变量，`:.3f` 要求显示三位小数；单位文字随数字显示。 |
| `if __name__ == "__main__":`、`main()` | 直接执行此文件时，Python 把 `__name__` 设为 `"__main__"`，会进入主函数。其他程序导入这个模块时，可以单独复用计算函数。 |

**动手验证**　在仓库根目录运行：

```bash
python3 examples/basics/motion_values.py --turn left --seconds 0.5
python3 examples/basics/motion_values.py --seconds 0
```

第一条把时间换成半秒，第二条试验刚读过的时长检查。

**运行通关结果**　第一条执行时能找到 `forward: travel=0.025 m, yaw=0.000 rad` 与 `left: travel=0.000 m, yaw=0.075 rad`。第二条应打印帮助用法及 `--seconds 需要大于零的有限数值`。能指出产生这条提示的分支，并通过改为正时长恢复正常输出。

**借助 AI 学习**

> 下面是一段我自己读过的参数解析代码。请给我三个输入，其中一个会走到错误分支，让我写出判断依据。最后请让我用一句话说清“函数返回值”和“终端打印”分别发生在哪里。

**资料**　Python 官方教程提供交互模式、数值、列表、循环、函数和模块的更多例子。[Python 入门](https://docs.python.org/3/tutorial/introduction.html) · [控制流与函数](https://docs.python.org/3/tutorial/controlflow.html) · [argparse](https://docs.python.org/3/library/argparse.html)

[返回学习目录](../README.md) · [继续学习 ROS](03-ros1.md)
