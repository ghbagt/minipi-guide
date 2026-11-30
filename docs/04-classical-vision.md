# 用颜色找到球，用像素拟合场地线

面对一帧球场图像，你想让程序回答两个问题：红球的中心在图像什么位置？下半幅的白线向哪边倾斜？本章在普通电脑的 CPU 上处理一张随仓库提供的 PNG。完成后你会得到球的中心坐标、外接矩形、线的图像角度，以及可打开检查的三张结果图。

![供练习的 320 × 240 像素球场图，左侧有两种红色组成的圆，右侧有一个小红点，下半幅是一段斜白线](../assets/practice-field.png)

## 第 1 步　先把整条流程跑一遍

打开 Windows PowerShell 或 Linux 终端，进入能看到 `assets`、`docs` 和 `examples` 的仓库根目录。建议使用普通电脑上的 Python 3.11 或 3.12。若已按 [README](../README.md) 准备并激活视觉环境，可直接执行下方的版本检查。初次安装时，按自己的系统选一组：

**Windows PowerShell**（若安装的是 3.11，将第一行的 `-3.12` 改为 `-3.11`）

```powershell
py -3.12 -m venv .venv-vision
.\.venv-vision\Scripts\Activate.ps1
python -m pip install -r requirements-vision.txt
```

若 PowerShell 提示无法运行 `Activate.ps1`，可直接用环境内的解释器安装：`.\.venv-vision\Scripts\python.exe -m pip install -r requirements-vision.txt`。后文每条命令开头的 `python` 也换成 `.\.venv-vision\Scripts\python.exe`，输入它本身即可进入交互模式。

**Linux Bash**（选择电脑上已安装的 Python 3.11 或 3.12）

```bash
python3.12 -m venv .venv-vision
source .venv-vision/bin/activate
python -m pip install -r requirements-vision.txt
```

第一行的 `-m venv` 创建专用 Python 环境，以后打开新终端时只需执行第二行重新激活。第三行用这个环境的 pip 读取 `-r` 后的依赖清单。安装完成后，以下两行分别用于检查和运行示例：

```bash
python -c "import cv2; import numpy; print(cv2.__version__, numpy.__version__)"
python examples/vision/color_and_line.py
```

第一行的 `-c` 让 Python 执行引号中的短程序。两次 `import` 分别载入 OpenCV 和数组计算库 NumPy，`print` 显示两者的版本。第二行运行[完整示例](../examples/vision/color_and_line.py)。它读取仓库里的样图，把结果写到当前目录下的 `outputs/vision/`。

**运行通关结果。** 第一行输出两个版本号。以 OpenCV 4.11.0 运行随附样图，第二行输出如下。打开 `outputs/vision/overlay.png`，黄色框应围住左侧的大圆，蓝线应沿下半幅的白线。右侧小红点是特意加入的干扰物。

```text
width=320 height=240
red_pixels=1306
ball_center=(96.0,96.0) box_xywh=(76,76,41,41)
line_angle_deg=-36.4
output_dir=outputs/vision
```

| 红色掩膜（白色表示入选像素） | 原图叠加检测框、球心和拟合线 |
| --- | --- |
| ![红色阈值留下的大球和小红点](../assets/expected-red-mask.png) | ![黄色外接矩形框住球，蓝线沿着下半幅白线](../assets/expected-overlay.png) |

两张参考图由本章脚本处理随附样图得到。比较右侧小红点：它在掩膜中被保留，选取球轮廓后没有得到检测框。

如果程序提示找不到 `assets/practice-field.png`，先在文件管理器确认你位于仓库根目录。如果想知道这幅图如何生成，可以读[造图脚本](../examples/vision/make_scene.py)，运行 `python examples/vision/make_scene.py` 会在 `outputs/vision/practice-field.png` 新生成一份相同像素的图。

**本步 AI 提示词**

> 我刚运行了一份 OpenCV 入门程序，输出如下【贴五行结果】。请按“图像尺寸、目标位置、线的方向”带我逐项读数。先让我猜每一项的单位，再告诉我可以打开哪张图检查。

## 第 2 步　读一个像素，看看 BGR 为什么要换成 HSV

在同一个终端输入 `python`，按回车。看见 `>>>` 就进入了 Python 交互模式。第 2～5 步都用这个窗口，前一步创建的变量下一步仍能使用。下面的代码块只含要输入的语句。

```python
import cv2 as cv
image = cv.imread("assets/practice-field.png")
print(image.shape)
hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
print(image[96, 80].tolist(), hsv[96, 80].tolist())
print(image[96, 96].tolist(), hsv[96, 96].tolist())
print(image[14, 100].tolist(), hsv[14, 100].tolist())
```

| 语句 | 怎样理解 |
| --- | --- |
| `import cv2 as cv` | 载入 OpenCV，给它取名 `cv`，后面用点号访问库里的函数。 |
| `cv.imread(...)` | 从文件读入三通道彩色图。OpenCV 默认顺序是蓝、绿、红，即 BGR。 |
| `image.shape` | 形状按“高、宽、通道数”排列。图像左上角为原点，横向向右是 x，纵向向下是 y。 |
| `cv.cvtColor(..., cv.COLOR_BGR2HSV)` | 把每个像素转到 HSV：H 表示色相，S 表示饱和度，V 表示明亮程度。对本章的 8 位图像，OpenCV 的 H 范围是 0～179，S、V 都是 0～255。 |
| `image[96, 80]` | 数组用 `[行, 列]`，所以取的是图上 `(x=80, y=96)` 的像素。`.tolist()` 把三个数显示成易读的列表。三次取样依次位于圆的左半、右半和上方白线。 |

**运行通关结果**

```text
(240, 320, 3)
[72, 30, 220] [173, 220, 220]
[30, 30, 220] [0, 220, 220]
[235, 235, 235] [0, 0, 235]
```

两个红色样点的 H 值分别在色环的末端和首端，它们在环上相邻。白线的 S 为 0，几乎没有颜色饱和度，因此单看 H 会把白色也算作红色。下一步要同时限制 H、S、V。[OpenCV 色彩空间与取值范围](https://docs.opencv.org/4.x/df/d9d/tutorial_py_colorspaces.html)

**本步 AI 提示词**

> 请从 OpenCV 的 8 位 HSV 色环解释 H=173 和 H=0 为什么看起来都红。请用我图上的白色像素 [0,0,235] 追问我：只看 H 会出现什么错误？

## 第 3 步　用两段阈值生成二值掩模

掩模与原图同高同宽，每个位置只有一个值。255 表示“这个像素满足红色条件”，0 表示其余像素。这道判断叫二值化。先只取色环的一端，然后补上另一端，看看增加了多少像素。

```python
low = cv.inRange(hsv, (0, 120, 80), (10, 255, 255))
high = cv.inRange(hsv, (170, 120, 80), (179, 255, 255))
mask = cv.bitwise_or(low, high)
print(cv.countNonZero(low), cv.countNonZero(high), cv.countNonZero(mask))
print(int(mask[96, 80]), int(mask[14, 100]))
```

1. `inRange` 接收图像以及各通道的下界和上界，边界值也算在内。第一行选 `0 ≤ H ≤ 10`、`120 ≤ S ≤ 255`、`80 ≤ V ≤ 255` 的像素。三个条件同时成立才置为 255。
2. 第二行只改变 H 的范围，选 `170 ≤ H ≤ 179` 的那部分红色。
3. `bitwise_or` 按位置取“或”，任一掩模命中都会保留。第一张掩模单独使用时会漏掉圆的左半边。
4. `countNonZero` 统计满足条件的像素数。最后一行中 `int` 把单个像素转成普通整数以便打印。

**运行通关结果。** 两行输出应分别为 `698 608 1306` 和 `255 0`。回到文件管理器打开第 1 步生成的 `outputs/vision/red-mask.png`。绿色背景和白线都应变成黑色，圆和小红点变成白色。如果误把上下界写成 RGB 顺序，就会出现意外的黑块或大片白色。

**本步 AI 提示词**

> 我在做红色掩模，两个范围的命中数是 698 和 608。请让我先手算并集的像素数，并说明什么条件下能直接相加。再问我如何从掩模中看出误检和漏检。

## 第 4 步　从两个白色物体中选出球，求出中心和框

此图有一个大圆和一个小红点。先用外轮廓将它们分开。本题利用“球是面积最大的红色物体”这个已知条件选择目标。真实画面中若有更大的红色广告板，这个规则也会选择广告板。

```python
contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
print(len(contours), sorted(cv.contourArea(c) for c in contours))
ball = max(contours, key=cv.contourArea)
m = cv.moments(ball)
print(m["m10"] / m["m00"], m["m01"] / m["m00"])
print(cv.boundingRect(ball))
```

| 行 | 代码在做什么 |
| --- | --- |
| 1 | `RETR_EXTERNAL` 只取各连通物体的外部轮廓，`CHAIN_APPROX_SIMPLE` 压缩直线段上的冗余边界点。`_` 接住此处不用的轮廓层级信息。 |
| 2 | `len` 得到轮廓个数。`cv.contourArea(c) for c in contours` 对每条轮廓求几何面积，`sorted` 将面积从小到大排列。轮廓围成的连续面积和离散像素数是两个不同的统计量。 |
| 3 | `max(..., key=cv.contourArea)` 按面积比较，但把获胜的轮廓点集交给 `ball`。 |
| 4～5 | 矩可理解为对各位置按面积加权累加。零阶矩 `m00` 给出面积，一阶矩 `m10`、`m01` 分别累加横、纵坐标的贡献。各除以面积得到几何中心 x、y。 |
| 6 | `boundingRect` 返回能容纳轮廓的轴对齐矩形，四项依次为左上角 x、y、宽 w、高 h，单位都是像素。 |

**运行通关结果**

```text
2 [38.0, 1200.0]
96.0 96.0
(76, 76, 41, 41)
```

球心在图像左半边。框的最右一列是 `76 + 41 - 1 = 116`。上面的逐行计算使用了本图已知存在的两个轮廓。完整程序的 `find_ball` 先检查轮廓列表是否为空，再检查面积是否为零，因此只有一个点或完全无目标时也能返回 `None`。[OpenCV 轮廓与几何矩](https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html)

**本步 AI 提示词**

> 我的结果为中心 (96,96)、框 (76,76,41,41)。请让我先画出框的两个对角点，再解释为什么取最大红色区域能通过这张样图，又会在哪种足球场景里失败。

## 第 5 步　选择下半幅的白线，拟合其方向

上半幅有白色球门框，下半幅才是本例要测的斜白线。把下半幅选为 ROI（region of interest，感兴趣区域），可以防止球门的横竖边混入同一组拟合点。取白色时用低 S、高 V，H 允许全范围。

```python
import numpy as np
white = cv.inRange(hsv, (0, 0, 190), (179, 55, 255))
print(cv.countNonZero(white))
white[:image.shape[0] // 2] = 0
y, x = np.nonzero(white)
points = np.column_stack((x, y)).astype(np.float32)
vx, vy, x0, y0 = cv.fitLine(points, cv.DIST_L2, 0, 0.01, 0.01).ravel()
angle = (np.degrees(np.arctan2(vy, vx)) + 90) % 180 - 90
print(len(points), round(float(angle), 1))
```

1. 导入 NumPy 进行数组运算。`inRange` 要求 S 至多 55、V 至少 190，草地和红球因饱和度较高被排除。`countNonZero` 先数全图白点。
2. `image.shape[0] // 2` 是图高的一半取整，冒号切片选中这一行之前的所有行。给它们赋零后，依然使用整幅图的原始坐标。
3. `np.nonzero` 先给出行号 y，再给出列号 x。`column_stack((x, y))` 将它们按每行一个 `(x,y)` 点排好，`astype` 转成适合拟合的浮点数组。
4. `fitLine` 返回方向向量 `(vx,vy)` 和线上的一个点 `(x0,y0)`。`DIST_L2` 使像素到线的垂直距离平方和最小，后面的 `0` 使用该距离模型的默认参数，两个 `0.01` 分别是位置和角度精度参数。`ravel()` 将四个单元素行展开，便于一次赋值。
5. `arctan2(vy,vx)` 能处理竖线方向，再用 `degrees` 转为度。直线的两个相反方向代表同一条线，最后的加法、取余、减法将角度统一到 `[-90°, 90°)`。这里的 `vx`、`vy` 是线的方向分量，单位与机器人速度无关。

**运行通关结果。** 全图有 `3619` 个白色像素，选定 ROI 后最后一行输出 `1001 -36.4`。打开 `outputs/vision/line-mask.png` 应只剩下半幅的斜线。图像 y 轴向下，所以从左往右看，这条负角度的线向画面上方倾斜。要得到机器人在地面上的朝向，还需要相机内外参以及地面投影关系。[OpenCV 直线拟合接口](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html)

完整程序在拟合前检查至少有两个点，拟合后将点投影到线方向及其法方向。本练习要求沿线跨度至少 20 像素且至少是横向散布的三倍，点太少或区域过于接近方块时输出 `line=none`。遇到多条白线，先缩小 ROI 或分开连通区域再分别拟合。

**本步 AI 提示词**

> 请用“铺在地上的一条白胶带”解释点到拟合线的垂直距离。给我三个像素坐标，让我猜图像中的直线角度为正还是负，并提醒我 y 轴朝向。

## 第 6 步　故意让球消失，找出丢失目标的原因

你在第 2 步读出红球的 V 为 220。先预测把最低 V 改成 250 会怎样。离开 Python 交互模式：

```python
exit()
```

回到 PowerShell 或 Linux 终端再执行：

```bash
python examples/vision/color_and_line.py --min-v 250 --out outputs/vision-dark-test
```

`--min-v 250` 只改红色掩模所需的最低亮度，`--out` 给这一轮结果选单独目录，便于与第 1 步的输出并排比较。

**运行通关结果**

```text
width=320 height=240
red_pixels=0
ball=none
line_angle_deg=-36.4
output_dir=outputs/vision-dark-test
```

打开这次的 `red-mask.png`，它应该全黑。白线角度仍是 −36.4°，因为白线使用另一组阈值。换自己的图片时可用 `--image 路径`，先取几处目标和背景的 HSV，再调范围。若下半幅没有一条清晰独立的白线，需同时重新选定 ROI。

**本步 AI 提示词**

> 我保留了两次运行的像素数、球心和线角度【贴结果】。请先让我定位哪一步最先出现差异，再让我写一句可以被下次运行验证的原因。只给下一条排查命令，等我运行后再继续。

[返回学习目录](../README.md) · [继续学习 YOLO 目标检测](05-yolo.md)
