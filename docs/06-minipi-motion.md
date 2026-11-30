# 06 · Mini Pi+ 基础运控：写出第一条前进和转向指令

你可以先在普通电脑上预览，再在 ROS 1 练习图上看到消息，最后在小派旁观察步态。这里的“运控接口”是应用程序向现有行走控制器请求**机体速度**的接口。控制器负责平衡、步态和关节执行。本章采用厂家的 Mini Pi+ Orin 单机部署示例，现场的硬件与启动方式请通过文件和实时 ROS 图确认。

## 第 1 步 · 顺着启动脚本找到速度接口

在小派的 SSH 终端逐行**读取**以下文件。课程所参考的版本标识为 `motion-orin-2.1.2-20260203`。能在自己的版本里找到相应设置，比记住某一行行号更重要。

```bash
PROJECT=/home/nvidia/sim2real_master-feature-master_and_slave
cat "$PROJECT/version.json"
nl -ba "$PROJECT/sim2real_pi_plus_orin.sh"
PKG="$PROJECT/install/share/sim2real_master"
grep -nE 'include|sim2real_master_node' "$PKG/launch/joy_control_pi_plus_orin.launch"
grep -nE 'joy.yaml|joy_teleop' "$PKG/launch/joy_teleop.launch"
nl -ba "$PKG/joy.yaml" | head -n 55
```

| 从哪里读 | 怎么看、应该找到什么 |
|---|---|
| `PROJECT=…`、`cat` | 等号两侧紧贴；`"$PROJECT/…"` 把已有路径与文件名拼在一起。`cat` 显示本机安装版本。 |
| `nl -ba …orin.sh` | `nl` 带行号读文本，`-ba` 包含空行。参考版第 8 行用 `source ./install/setup.bash` 载入包路径，第 9 行用 `roslaunch sim2real_master joy_control_pi_plus_orin.launch` 启动。此处读脚本就能追踪入口。 |
| `PKG=…`、两条 `grep` | `install/share` 里是已安装包的配置。`-n` 显示行号，`-E` 支持正则式，这里的竖线表示匹配任一项。先找到节点和被包含的 launch，再找到手柄配置名。 |
| `nl … \| head -n 55` | 把编号后的内容送给 `head`，显示前 55 行。在 YAML 的 `walk` 项里读 `topic_name`、`message_type` 和 `axis_mappings`。|

参考包在通常的单机命名空间下，手柄节点 `/joy_teleop` 产生 `/cmd_vel`，消息为 `geometry_msgs/Twist`。轴 1 映射到 `linear.x`，轴 3 映射到 `angular.z`，轴 0 映射到 `linear.y`。YAML 的缩放系数作用于**摇杆轴值**；Python 已直接写目标速度，无须再乘一次。模式变更另有 `/joy_msg`。足球应用 `RoboCup_Workspace` 也是一个速度来源，公开的 `dplanner` 源码中可以查到同样的字段赋值。对于仅含 `install/` 等目录的发布包，运控程序可能以编译后的可执行文件交付。[厂家 SDK 下载](https://hightorque-robotics.github.io/mini-pi-soccer-docs/guide/sdk.html) · [足球应用发布速度的位置](https://github.com/HighTorque-Robotics/RoboCup_Workspace/blob/4ba814303459a2a865105ccd1d4330d54170ebcf/core/src/dplanner/src/motion_hub_communicator.cpp#L505-L510)

**通关结果**　你能根据自己看到的配置写出“发布者 → 话题与类型 → 预期订阅者”。参考图为 `/joy_teleop → /cmd_vel (geometry_msgs/Twist) → /sim2real_master_node`。如果使用从机 launch，记录里面的 remap；在第 5 步核对实际名称。  
**借助 AI 学习**　“这是我读到的 launch 和 YAML 的几行。请先让我画出节点、话题和字段，帮我指出哪些是配置、哪些仍要通过 rosnode/rostopic 在运行时确认。”

## 第 2 步 · 从坐标和单位预测一条指令

在**电脑的仓库根目录**预览右转。Windows 可以把下面的 `python3` 换成 `py -3`，Linux 使用 `python3`。

```bash
python3 examples/motion/send_velocity.py --vx 0 --wz -0.15 --seconds 0.8
```

| 字段 | 值怎么解释 |
|---|---|
| `--vx` → `linear.x` | 机体前向速度，单位 m/s。正数请求向前走。 |
| `--wz` → `angular.z` | 绕朝上的 z 轴的角速度，单位 rad/s。正数请求左转，负数请求右转。 |
| `--seconds` | 维持此次速度请求的秒数；取有限正数。结束时程序请求零速度。 |

从数字预判：`0.05 × 0.8 = 0.04 m` 是匀速前进的理想位移；`−0.15 × 0.8 = −0.12 rad` 约为向右 6.9° 的理想转角。双足机器人有起步过程、步态节奏和速度死区；实际转角要通过观测或姿态反馈取得。

**通关结果**　无需 ROS 即可在屏幕里看到 `linear.x=0  angular.z=-0.15  时长=0.8 s`。把 `--vx` 改为 `0.04`，现在两个字段同时非零，是“向前同时右转”的请求。  
**借助 AI 学习**　“从机器人背后看，分别给我一组直行、原地左转和右弧运动的数值。请先遮住答案，让我用 vx 与 wz 的符号判断并计算理想转角。”

## 第 3 步 · 用原生 rospy 写一条短时命令

回到第 03 章的独立练习图。在 **A** 按该章运行 `roscore`，**B、C** 同样进入仓库目录并 `source examples/ros/lab_env.bash`。B 运行订阅脚本，保持它打开：

```bash
python3 examples/ros/listen_velocity.py
```

在 C 运行最短的完整发布案例：

```bash
python3 examples/motion/first_twist.py
```

对照文件，按以下顺序把消息构造和发布的主体敲一遍。这里的片段位于脚本 `main()` 内，其余初始化、连接等待和收尾见[完整可运行代码](../examples/motion/first_twist.py)。

```python
command = Twist()
command.linear.x = 0.05
for _ in range(8):
    publisher.publish(command)
    time.sleep(0.1)
```

1. `rospy.init_node(..., anonymous=True, disable_signals=True)` 给这个程序注册唯一节点名。本例让 Python 接收 Ctrl+C，以便进入自己的收尾代码。
2. `rospy.Publisher("/minipi_lab/cmd_vel", Twist, queue_size=1)` 声明发送位置和消息类型，待发队列长度为 1。发布者和订阅者建立连接需要时间。代码用 `get_num_connections()` 检查连接数，用单调时钟 `time.monotonic()` 给等待设置五秒上限。
3. `Twist()` 创建初始六个分量均为零的消息。点号取出嵌套字段，`command.linear.x = 0.05` 仅设置前向速度。
4. `range(8)` 产生八个序号，`_` 表示本例不使用序号。每轮调用 `publish` 发送同一速度，再 `sleep(0.1)` 等十分之一秒，频率约为 10 Hz。
5. 完整程序用 `try … except KeyboardInterrupt … finally` 包围动作。正常执行和常规键盘中断都会进入 `finally`，连续发布十条新的全零 `Twist()`，最后关闭本节点。

**通关结果**　B 先看到一组 `vx=+0.05 m/s   wz=+0.00 rad/s`，随后连续看到全零。修改自己的副本时，把赋值换成 `command.angular.z = 0.12`，再运行应只看到 wz 为正，其他分量回零。B 已启动却收不到时，先比较 B 与 C 的 `ROS_MASTER_URI`。  
**借助 AI 学习**　“我准备把前进改成原地左转。请只看我的三行 Twist 赋值，让我找出为什么两个字段都非零，并解释改完后订阅端应该显示什么。”

## 第 4 步 · 写自己的速度函数调用，学会改参数

打开配套的[命令行示例](../examples/motion/send_velocity.py)。它将用户输入变成一段动作，核心为：

```python
segment = (args.vx, args.wz, args.seconds)
run_plan([segment], mode=args.mode)
```

第一行把三个数按固定顺序放入元组；第二行把这一段放进列表送给执行函数。`argparse` 里的 `type=float` 把命令行文字转成小数，`choices` 限定运行模式，默认 `preview`。执行函数按时间循环发布、常规结束时发零；默认实机接口的控制源与订阅端检查也写在这个函数里。[运控辅助源码](../examples/motion/mini_pi_motion.py)

**动手写**　在 C 的仓库根目录内，打开自己的 `examples/motion/my_turn.py`。让它和 `mini_pi_motion.py` 在同一个文件夹，Python 才能按下面的名字直接导入。先输入命令，再把 Python 代码保存到文件。

```bash
nano -I examples/motion/my_turn.py
```

```python
from mini_pi_motion import run_plan

def turn_right(seconds):
    return [(0.0, -0.12, seconds)]

if __name__ == "__main__":
    run_plan(turn_right(0.6), mode="preview")
```

- `from … import …` 取出执行函数。`def` 定义自己的函数，`seconds` 接受调用时传来的时长。
- `return` 把动作表交给调用处。前向取零，偏航取负，因而请求右转。
- 只有直接运行这个文件时，`__name__` 才等于 `"__main__"`。最后一行先计算动作表，再选择预览模式。
- 在 nano 按 Ctrl+O、回车保存，Ctrl+X 退出；其他编辑方式见第 01 章。

```bash
python3 examples/motion/my_turn.py
```

**通关结果**　预览显示 `linear.x=0  angular.z=-0.12  时长=0.6 s`。在自己的文件把 `preview` 改成 `lesson`，再运行一次。B 应先看到负 wz，然后回零。这里的 `lesson` 固定发到练习话题。  
**借助 AI 学习**　“点评我的 turn_right(seconds)，重点看参数传递、返回数据的结构、速度单位。请留一个只改函数体就能练习的左转变体，让我自己预测运行结果。”

## 第 5 步 · 在小派上确认实际运控接口与控制状态

现场需要 Mini Pi+、平整空地及熟悉本机启停与接管的同学或老师。先按照现场机型手册，让小派站稳、解锁，确认手柄能正常行走和停住，确认释放手柄话题后仍可用的**独立停机方式**。没有这些条件时，前四步都能单独完成。[厂家实机流程及产品手册入口](https://hightorque-robotics.github.io/mini-pi-soccer-docs/tutorials/)

结束自己的练习 Master。用一个**新的 SSH 窗口 R** 进入机器原来使用的 ROS 1 环境。重新按第 01 章设置 `LAB`，回到 `$LAB/minipi-guide`。本窗口连接现场实际 Master，使用厂家安装的 ROS 1 Noetic 环境。先读环境和节点：

```bash
export ROS_HOME="$LAB/ros-home" ROS_LOG_DIR="$LAB/ros-home/log" PYTHONDONTWRITEBYTECODE=1
mkdir -p -- "$ROS_LOG_DIR"
source /opt/ros/noetic/setup.bash
source /home/nvidia/sim2real_master-feature-master_and_slave/install/setup.bash
printf '%s %s %s\n' "$ROS_VERSION" "$ROS_DISTRO" "$ROS_MASTER_URI"
rospack find sim2real_master
rosnode list
rostopic type /cmd_vel
rostopic info /cmd_vel
rosnode info /sim2real_master_node
```

前两行把本终端的缓存和日志指向自己的目录，两条 `source` 让本机找到 ROS 与厂家包。`printf` 应显示 `1 noetic` 和现场确认的 Master，`rospack find` 给出实际包目录。最后四行可从图、话题、节点三个角度交叉核对。若仍指向本课端口，回到实际运控使用的会话。若只有 `/cmd_vel_slave_…`，请与现场人员核对该从机及映射，本章实机示例针对单机默认接口。

**通关结果**　记录话题类型、速度发布者、运控订阅者的真实名字。单机参考图的类型是 `geometry_msgs/Twist`，订阅者含 `/sim2real_master_node`。调试中的 echo 也可能列在订阅者中，仅看到“有人订阅”还不足以确认控制器。  
**借助 AI 学习**　“下面是经我去掉主机地址后的 rostopic info 输出。请带我分辨每个发布者与订阅者，指出哪些现场状态还需要由操作者确认。”

## 第 6 步 · 现场分别试一次前进和转向

1. 让摇杆回中、机器人停稳，确认有现场人员可立即停机。由当前操作者按本机既有方式交接速度控制。如果采用厂家教程描述的单机手柄流程，且查明 `/joy_teleop` 是现有速度发布者，交接命令为 `rosnode kill /joy_teleop`，它请求该节点退出，会释放手柄话题控制。现场有控制选择器时，按该选择器的操作流程交接。正在运行的足球策略也需由其操作者正常释放速度话题。
2. 在 R 重新执行 `rostopic info /cmd_vel`，确认速度话题当前没有其他发布者，指定运控订阅者仍在。配套函数会核对当时的发布者、运控订阅注册及与该控制器的实际连接。保持控制权到本次动作为止。
3. **先发全零**。在 R 的仓库根目录单独输入下行。正常结束且身体仍站稳，才做下一项。

```bash
python3 examples/motion/send_velocity.py --vx 0 --wz 0 --seconds 0.5 --mode robot
```

4. **试一次短前进**。`--mode robot` 显式选择真实 `/cmd_vel`。现场操作者确认模型、空地、方向和停机方式后，再单独手动输入：

```bash
python3 examples/motion/send_velocity.py --vx 0.05 --wz 0 --seconds 0.8 --mode robot
```

5. **等机器人收步、站稳，再单独试左转**。这里保持前向为零，改变偏航角速度。小值下身体可能没有明显响应，先观察并核对步态、死区、手柄基线和实时订阅者。数值是教学请求示例，实际动作幅度需现场验证。

```bash
python3 examples/motion/send_velocity.py --vx 0 --wz 0.12 --seconds 0.6 --mode robot
```

6. 机器人停稳，程序退出后交还控制。若此前按厂家流程停了手柄节点，且它尚未恢复，在已加载 SDK 的现场终端运行下行。该 launch 会占用终端；在另一个已载入现场环境的终端再次查 `rostopic info /cmd_vel`，再由现场操作者验证手柄响应。若使用选择器，则按原方式还权。

```bash
roslaunch sim2real_master joy_teleop.launch use_filter:=true
```

`use_filter:=true` 向 launch 传布尔参数。在正常网络和进程状态下，发送程序接到 Ctrl+C 会提前结束当前动作并尝试发零。SSH 断开、网络中断或进程被强制终止时，软件收尾可能到不了控制器。观察到异常时使用现场已验证的停机手段。

**通关结果**　把三件事分别记下来：发出的字段和值、身体实际向哪里动及是否停稳、手柄恢复后的响应。机器人动作需要现场验收；本仓库已在独立的本机 ROS 1 环境验证消息的正负号、连接和零速度收尾。  
**借助 AI 学习**　“我会贴指令值、话题的实际接收结果和现场现象。请分别分析三个层次，帮我判断下一条应该查询的状态，先不要建议增大速度。”

[返回学习路线](../README.md) · [回看 ROS 消息实验](03-ros1.md)
