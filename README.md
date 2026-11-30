# Mini Pi+ 小派机器人入门教程

这是一份给大一、大二同学的上手参考。你会从第一次登录小派学起，用 Python 读一张球场图，找到球心、拟合白线，再学会向小派发送“向前走”或“向左转”的速度请求。每一步都有可输入的命令、代码解释、可对照的结果，以及一条可以直接改写使用的 AI 学习提示词。

## 从哪里开始

| 你手边有什么 | 从哪里进入 | 第一次可以看到的结果 |
|---|---|---|
| 一台装有 Python 的普通电脑 | [02 · Python 基础](docs/02-python.md) | 在终端算出“以 0.05 m/s 走 0.8 s”的理想位移为 0.040 m。 |
| 普通电脑，想先看图像效果 | [04 · HSV、颜色二值化与线条拟合](docs/04-classical-vision.md) | 在仓库的球场样图上找到球心 `(96, 96)`，并在结果图中看见拟合白线。 |
| 老师已经分配了小派的地址、账号和个人目录 | [01 · SSH 与 Linux](docs/01-ssh-linux.md) | 在远端分清登录账号、家目录、工作目录，写一份自己的练习文件。 |
| 已经会登录并能运行 ROS 1 | [03 · ROS 基础](docs/03-ros1.md) → [06 · 小派运控接口](docs/06-minipi-motion.md) | 在接收窗口看到你写的第一条 Twist，再在现场试走。 |

## 学习目录

| 章节 | 原理和工具 | 动手观察 |
|---|---|---|
| [01　SSH 与 Linux](docs/01-ssh-linux.md) | 加密连接、主机指纹、口令与密钥、路径和权限、编辑和查找、SCP 传输 | 登录小派，在自己的目录核对一份文件，再把仓库复制到小派。 |
| [02　Python 基础](docs/02-python.md) | 数字与字符串、列表、元组、字典、条件、循环、函数、模块、命令行参数 | 修改时长和转向参数，解释输出的米数和弧度。 |
| [03　ROS 1 基础](docs/03-ros1.md) | 节点、Master、消息、话题、参数、服务、发布与订阅 | 用三个终端发送、接收、测频，再自己读写消息字段。 |
| [04　经典视觉](docs/04-classical-vision.md) | OpenCV 的 BGR 与 HSV、红色双区间、二值掩膜、轮廓、质心、直线拟合 | 从样图找到球与线，改阈值观察为什么会漏检。 |
| [05　YOLO 目标检测](docs/05-yolo.md) | 预训练权重、CPU 推理、类别、检测框、置信度与重叠筛选 | 在真实照片上读框、调阈值，并用自己的照片重复实验。 |
| [06　小派基础运控](docs/06-minipi-motion.md) | 厂家启动链、手柄映射、Twist、机体坐标、定时发布与停车 | 写一个短时速度函数，观察练习话题，再现场验证前进和转向。 |

## 把代码放到电脑上

1. 在 GitHub 仓库首页点击 **Code → Download ZIP**，将压缩包完整解压。若使用老师发的课程压缩包，也先完整解压。
2. 打开同时包含 `README.md`、`docs`、`examples` 和 `assets` 的文件夹。这就是**仓库根目录**。后面命令中的 `examples/…` 都从这里找。第 01 章介绍如何将这个文件夹以 `minipi-guide` 为名复制到自己的小派学习目录。
3. Windows 可在该文件夹的资源管理器地址栏输入 `powershell` 并回车。Linux 在文件管理器中选择“在终端打开”。先跑下面的普通 Python 示例。

**Windows PowerShell**

```powershell
py -3 examples/basics/motion_values.py
```

**Linux Bash**

```bash
python3 examples/basics/motion_values.py
```

两条命令都用 Python 解释器运行指定文件。默认会打印三行：

```text
forward: travel=0.040 m, yaw=0.000 rad
left: travel=0.000 m, yaw=0.120 rad
stop: travel=0.000 m, yaw=0.000 rad
```

**通关结果**　找出第一行的 `0.040`，用“速度 × 时间”算一次。  
**本步 AI 提示词**　“我第一次运行 Python，屏幕显示了这三行。请先让我猜 travel、yaw、m、rad 的意思，再带我从一行输出推回代码中的两个输入量。”

## 环境怎么选

- **Python 数值练习与运控预览**使用标准库。两个视觉章节在普通学习电脑上各建一个虚拟环境。第 04 章提供 Python 3.11/3.12 的 OpenCV 安装命令，第 05 章给出 Python 3.12 的 CPU 版 YOLO 安装和权重获取方式。[OpenCV 依赖](requirements-vision.txt) · [YOLO 依赖](requirements-yolo.txt)
- **ROS 消息练习**沿用小派部署流程中的 ROS 1 Noetic。独立练习 Master 默认使用回环地址的 11371 端口。只要同一台 Linux 电脑具备 Noetic，便能完成收发实验。实机环节另外连接现场的 Master，先确认控制器、手柄和步态状态。[厂家部署说明](https://hightorque-robotics.github.io/mini-pi-soccer-docs/tutorials/)
- **网络与 AI 学习**　需要课程提供的 VPN 入口时使用下方链接。GPT 充值请咨询2797687455。[VPN 注册链接](https://sakuracat.com/#/register?code=AozaQEJx)

## 怎样用好每一步

先预测结果，再运行示例，最后对照该步的“通关结果”。向 AI 提问时，给出**输入位置、命令、实际输出和你的猜测**。如果输入目标是机器人，可只提供必要的终端片段，账号凭据与 SSH 私钥不要贴进对话。

本课程的视觉数值来自随附样图或指定模型的 CPU 推理；ROS 的示例结果来自独立的本机通信实验。真实小派的机型、当前话题、控制模式和身体反应按第 06 章在现场核对。
