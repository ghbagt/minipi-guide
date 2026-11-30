# 用 YOLO 在照片中找出物体

[课程目录](../README.md) · [前一节：HSV、颜色掩膜与线条拟合](04-classical-vision.md) · [本节完整 Python 程序](../examples/vision/yolo_detect.py)

准备一台 Windows 或 Linux 的普通 x86-64 学习电脑。在电脑上解压课程，进入能看到 `requirements-yolo.txt` 的仓库根目录。本节使用 **CPU + Python 3.12**，输入是静态照片。可以先把小派放在一旁，全程在电脑终端操作。

## 步骤 1　建立视觉练习环境

虚拟环境是一份独立的 Python 软件包目录。两个同学可以用相同版本的检测库做实验，同时让各自电脑上的其他项目继续使用自己的依赖。YOLO 的安装包依赖 PyTorch；选择 CPU 安装源就能在普通笔记本上运行。

**Windows**：在仓库文件夹的资源管理器地址栏输入 `cmd` 并回车，打开 **命令提示符**。依次执行：

```bat
py -3.12 -m venv .venv-yolo
.venv-yolo\Scripts\activate.bat
```

**Linux**：在仓库目录的 Bash 中依次执行：

```bash
python3.12 -m venv .venv-yolo
source .venv-yolo/bin/activate
```

第一行用指定版本的 Python 运行 `venv` 模块，创建 `.venv-yolo` 目录。第二行把该环境的 Python 放到当前终端的命令搜索路径前面。换一个终端时，需要在仓库目录再次执行第二行。若已经在 Windows PowerShell，可直接用 `.\.venv-yolo\Scripts\python.exe` 替代下文命令开头的 `python`。

以下三行在两种系统中通用：

```bash
python -m pip install torch==2.15.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-yolo.txt
python -c "import sys, torch, ultralytics; print(sys.executable); print(torch.__version__, ultralytics.__version__)"
```

- `python -m pip` 让当前解释器执行安装工具。第一行安装推理计算库 `torch` 和视觉算子库 `torchvision`，`--index-url` 指定 PyTorch 官方 CPU 安装源。
- `-r` 指向依赖清单，第二行安装本章使用的 Ultralytics 及其依赖。
- `-c` 执行双引号里的一小段 Python。`import` 导入模块，`sys.executable` 是解释器路径，`__version__` 是软件版本。分号依次隔开这三句。

**通关结果**：最后一条命令的解释器路径包含 `.venv-yolo`，终端打印 PyTorch 版本和 `8.4.222`。如果报 `No module named ultralytics`，先执行 `python -m pip show ultralytics`，看当前解释器能否找到刚装的软件包。[PyTorch 官方安装页](https://pytorch.org/get-started/locally/) · [本节依赖清单](../requirements-yolo.txt)

**本步 AI 提示词**：我刚创建第一个 Python 虚拟环境。请根据下面的操作系统、解释器路径和库版本，教我判断安装和运行是否在同一个环境里，并指出我应重跑哪一行。我的输出是「粘贴结果」。

## 步骤 2　第一次在 CPU 上检测一张照片

目标检测回答两个问题：画面里有什么，它位于哪个矩形范围内？YOLO11n 是本例选用的小型预训练模型。`n` 表示这一系列中的 nano 尺寸。`.pt` 文件存储训练得到的模型权重。**推理**是把已有权重应用到新图像的过程。本例使用随 Ultralytics 安装的公交车街景照片 `bus.jpg`，照片上同时有车和行人。[YOLO11 官方模型说明](https://docs.ultralytics.com/models/yolo11/) · [示例照片来源](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/assets/bus.jpg)

```bash
python examples/vision/yolo_detect.py
```

这一行从仓库根目录运行检测程序，采用默认照片、CPU 和 `0.50` 置信度阈值。第一次运行会从官方 GitHub 发布页下载约 5.6 MB 的 `yolo11n.pt` 到 `outputs/yolo/`，并核对 SHA-256 摘要。后续运行会复用本地文件。首次安装依赖和获取权重需要联网。如果实验室已分发官方权重，可将其放入 `outputs/yolo/yolo11n.pt`，或用 `--weights` 指向本地文件。示例初次运行也可能先打印 Ultralytics 设置目录。[本例使用的官方权重](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt)

打开配套程序，可以找到真正完成推理的四行：

```python
model = YOLO(str(weights))
with Image.open(args.image) as image:
    result = model.predict(image.convert("RGB"), device="cpu", imgsz=640,
                           conf=args.conf, iou=args.iou, verbose=False)[0]
```

| 代码 | 执行时发生什么 |
| --- | --- |
| `YOLO(str(weights))` | 把权重路径转换成字符串，从文件创建检测模型。 |
| `with Image.open(...) as image` | Pillow 打开照片，在缩进代码执行完后关闭文件。`image.convert("RGB")` 统一输入通道顺序。 |
| `model.predict(...)` | 库执行图像缩放与填充、神经网络计算、过滤和坐标还原。`device="cpu"` 指定处理器，`imgsz=640` 设定推理尺寸。 |
| `conf`、`iou`、`verbose` | 前两个参数控制筛选，后者决定是否打印库的详细日志。`[0]` 取当前这一张图的结果。 |

**通关结果**：终端出现 `detections=`，最后一行给出标注图片路径。打开 `outputs/yolo/bus-detected.jpg`，找到公交车和行人周围的矩形框。先用肉眼数框，再和终端数值比较。[完整示例源码](../examples/vision/yolo_detect.py)

**本步 AI 提示词**：请拿一张有公交车和行人的街景照片，按顺序解释输入图片、已训练权重、一次推理和标注图之间的关系。请让我自己回答，换一张图时哪一个文件需要更换？

## 步骤 3　读懂类别、置信度和框坐标

检测器为多个位置预测类别和框。类别 ID 是数字，`result.names` 帮你查到可读的类别名。置信度分数越高，表示模型对该候选检测给出的分数越高。实际可靠性要用标有正确答案的图片检验。

```python
height, width = result.orig_shape
for box in result.boxes:
    name = result.names[int(box.cls.item())]
    score = box.conf.item()
    xyxy = [round(value) for value in box.xyxy[0].tolist()]
```

- 第一行从原图形状取出高、宽。输入给模型的推理尺寸可以与原图不同。
- `for` 每次读一个检测框。`box.cls.item()` 读单个类别编号，`int(...)` 把编号转成整数，方括号用编号查名称。
- `box.conf.item()` 取得分数，脚本用三位小数显示。
- `xyxy` 的顺序是左上角 `(x1, y1)` 和右下角 `(x2, y2)`。原图左上角是原点，向右 x 增大，向下 y 增大。`.tolist()` 得到 Python 数表，`round` 只为便于阅读而取整。框中心的横坐标等于 `(x1 + x2) / 2`。

在 Python 3.12、Ultralytics 8.4.222、PyTorch 2.15.0 的 CPU 环境中，配套程序对默认照片的实收输出如下。最右侧行人的框中心横坐标为 `(671 + 810) / 2 = 740.5`，原图中线是 `810 / 2 = 405`，所以该行人在图像右侧。

```text
image=bus.jpg size=810x1080 detections=5
bus          conf=0.940 xyxy=[4, 229, 796, 728]
person       conf=0.888 xyxy=[671, 395, 810, 879]
person       conf=0.878 xyxy=[47, 400, 239, 904]
person       conf=0.856 xyxy=[223, 409, 344, 860]
person       conf=0.622 xyxy=[0, 556, 69, 872]
saved=outputs/yolo/bus-detected.jpg
```

**通关结果**：能从一行输出指出类别、分数、左上与右下角，并用两个 x 值算出框中心在图像中线的哪一侧。不同系统和推理库版本可能让数值略有变化。[预测输出字段说明](https://docs.ultralytics.com/modes/predict/#boxes)

**本步 AI 提示词**：我得到这行 YOLO 输出「粘贴一个框」，原图宽高为「粘贴 size」。请先让我算框的宽、高和中心，然后逐项核对。我想知道为什么使用原图尺寸计算左右位置。

## 步骤 4　改变阈值，解释一个目标为什么会消失

先固定同一张图，以默认结果为参照，再运行：

```bash
python examples/vision/yolo_detect.py --conf 0.99 --output outputs/yolo/bus-high-conf.jpg
```

`--conf 0.99` 要求分数达到更高门槛，`--output` 让这次结果另存为第二张图片。上一步各检测的置信度都小于 0.99 时，新输出为 `detections=0`，程序打印「没有符合当前阈值的检测框」并保存原场景。请结合照片和阈值解释这个零。

还可以显式改动 `--iou` 来控制重复框抑制：

```bash
python examples/vision/yolo_detect.py --conf 0.50 --iou 0.45 --output outputs/yolo/bus-iou45.jpg
```

**IoU** 是两个框的交集面积除以并集面积，范围为 0～1。**非极大值抑制（NMS）** 按分数优先保留候选框；YOLO11 默认在同类候选中抑制与已保留框重叠过高的低分框。降低 IoU 阈值会更容易抑制彼此接近的同类框。若候选本来就分得很开，改变这个阈值后总数可能相同。[官方推理参数解释](https://docs.ultralytics.com/modes/predict/#inference-arguments)

**通关结果**：三种参数下实测框数依次为 **5、0、5**。打开三份输出，能用自己的话区分 `conf` 做的“单个候选分数筛选”和 `iou` 做的“两个候选框重叠比较”。

**本步 AI 提示词**：我对同一张图改变 conf 和 iou，检测数分别是「贴上三次输出」。用两个相邻行人和一个重复框举例，让我判断每个参数改变的是哪一步。

## 步骤 5　把两种方法用在同一张球场图

上一章的合成场地图给出了已知目标：半径 20 像素的红球中心在 `(96,96)`，半径 4 像素的干扰点在 `(244,90)`。先口头预测模型会框哪一个，再在仓库根目录运行：

```bash
python examples/vision/yolo_detect.py --image assets/practice-field.png --output outputs/yolo/field-yolo.jpg
```

`--image` 选择课程附带的同一张图，`--output` 把新标注图另存。核对这次实测结果：

```text
image=practice-field.png size=320x240 detections=1
sports ball  conf=0.593 xyxy=[241, 86, 249, 95]
saved=outputs/yolo/field-yolo.jpg
```

这个框中心约在 `(245,90.5)`。观察标注图就能发现模型把右侧干扰点判成了球，也没有框住左侧目标。上一章的 HSV 掩膜同时选中两个红色区域，通过选最大轮廓可以定位左侧大圆。这个例子展示了画面、识别结果和已知目标之间的差异。回到真实足球照片时，仍要对照人工观察。[球场练习图](../assets/practice-field.png)

**通关结果**：从检测框算出中心，并用两个已知圆心解释模型在这张图上出现的一次误检和一次漏检。能指出 HSV 判断的是像素颜色，YOLO 输出的是训练类别和位置候选。

**本步 AI 提示词**：我的目标中心是 (96,96)，干扰点在 (244,90)，检测框是 [241,86,249,95]。请先让我算框中心，再问我“返回一个 sports ball”能否证明找对了球。

## 步骤 6　换成自己拍的小派场景

自己拍一张清晰照片，把球与其他物体放在同一画面。命名为 `my-ball.jpg` 并放在仓库根目录。运行：

```bash
python examples/vision/yolo_detect.py --image my-ball.jpg --output outputs/yolo/my-ball-detected.jpg
```

`--image` 指向你拍的输入；路径包含空格时，给整个路径加双引号。YOLO11n 的这份权重使用 COCO 类别，包括 `sports ball`。机器人足球在画面中过小、遮挡严重、光照与训练图像不同，都可能导致漏检。把漏检与误检也记下来。用同一张图做上一章的颜色分割，观察 HSV 方法选中的颜色区域和 YOLO 给出的矩形框各代表什么。

**通关结果**：记录图像大小、场景中肉眼可见的球数、模型给出的类别和框数，以及一次与 HSV 的差异。若没有球框，缩短拍摄距离或调整背景光线，再拍一张作对照。发现目标在图像左侧时，像素到小派机体方向的对应关系还要用相机安装朝向、坐标约定与实测校验。

**本步 AI 提示词**：我在同一张小派足球照片上做了 HSV 和 YOLO。HSV 得到「区域位置和颜色」，YOLO 得到「类别和分数或零框」。请根据现象设计一次只改变光照或距离的对照实验，让我预测结果再实测。

[返回学习目录](../README.md) · [继续学习小派运控接口](06-minipi-motion.md)
