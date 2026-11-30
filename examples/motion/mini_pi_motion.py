"""Mini Pi+ 的 ROS 1 速度发布辅助函数，默认在终端预览。"""

import math
import os
import signal
import time


PERIOD = 0.1
LESSON_TOPIC = "/minipi_lab/cmd_vel"
ROBOT_TOPIC = "/cmd_vel"
CONTROLLER = "/sim2real_master_node"
MODES = ("preview", "lesson", "robot")


def checked_plan(plan):
    """先检查所有段，避免走到一半才发现下一段写错。"""
    if not isinstance(plan, (list, tuple)) or not plan:
        raise ValueError("plan 应是至少含一段动作的列表或元组。")
    result = []
    for number, segment in enumerate(plan, start=1):
        if not isinstance(segment, (list, tuple)) or len(segment) != 3:
            raise ValueError(f"第 {number} 段需要 (vx, wz, seconds) 三个数。")
        if any(type(value) not in (int, float) for value in segment):
            raise ValueError(f"第 {number} 段需要数字，例如 0.15。")
        try:
            values = tuple(float(value) for value in segment)
        except OverflowError:
            raise ValueError(f"第 {number} 段的数超出浮点数范围。") from None
        if not all(math.isfinite(value) for value in values) or values[2] <= 0:
            raise ValueError(f"第 {number} 段需要有限数值，且时长必须大于零。")
        result.append(values)
    return result


def run_plan(plan, mode="preview"):
    """依次执行 (vx, wz, seconds)。提前中断返回 False，正常结束返回 True。"""
    if mode not in MODES:
        raise ValueError(f"mode 需要是 {', '.join(MODES)} 之一。")
    segments = checked_plan(plan)
    if mode == "preview":
        for number, (vx, wz, duration) in enumerate(segments, start=1):
            print(f"第 {number} 段  linear.x={vx:g}  angular.z={wz:g}  时长={duration:g} s")
        print("随后发送零速度；以上为预览，未连接 ROS。")
        return True

    if not os.environ.get("ROS_MASTER_URI"):
        raise RuntimeError("未设置 ROS_MASTER_URI，请先按教程载入对应环境。")
    import rosgraph
    import rospy
    from geometry_msgs.msg import Twist

    topic = ROBOT_TOPIC if mode == "robot" else LESSON_TOPIC
    master = rosgraph.Master("/minipi_lab_check")
    master.getPid()
    if not rospy.core.is_initialized():
        rospy.init_node("minipi_velocity_sender", anonymous=True, disable_signals=True)
    if rospy.resolve_name(topic) != topic:
        raise RuntimeError("话题名发生重映射。请核对环境。")

    interrupted = False

    def request_stop(signum, frame):
        nonlocal interrupted
        interrupted = True

    signals = [signal.SIGINT, signal.SIGTERM]
    if hasattr(signal, "SIGHUP"):
        signals.append(signal.SIGHUP)
    pub = rospy.Publisher(topic, Twist, queue_size=1, latch=False)
    previous = {}
    try:
        for sig in signals:
            previous[sig] = signal.signal(sig, request_stop)
        deadline = time.monotonic() + 5.0
        while not interrupted and pub.get_num_connections() == 0 and time.monotonic() < deadline:
            time.sleep(0.05)
        if interrupted:
            return False
        if pub.get_num_connections() == 0:
            raise RuntimeError("5 秒内未连上订阅者。练习时先开监听窗口，真机时核对运控节点。")
        if mode == "robot":
            publishers, subscribers, _ = master.getSystemState()
            others = set(dict(publishers).get(topic, [])) - {rospy.get_name()}
            if others:
                raise RuntimeError("已有速度发布者：" + ", ".join(sorted(others)))
            if CONTROLLER not in dict(subscribers).get(topic, []):
                raise RuntimeError(f"当前话题上未找到预期运控订阅者 {CONTROLLER}")
            while not interrupted and not controller_connected(rospy, topic):
                if time.monotonic() >= deadline:
                    raise RuntimeError(f"{CONTROLLER} 已登记订阅，但未建立速度连接。")
                time.sleep(0.05)

        print(f"发布到 {topic}，Ctrl+C 可结束动作。", flush=True)
        try:
            for vx, wz, duration in segments:
                if interrupted or rospy.is_shutdown():
                    break
                command = Twist()
                command.linear.x = vx
                command.angular.z = wz
                next_tick = time.monotonic()
                deadline = next_tick + duration
                while not interrupted and not rospy.is_shutdown() and next_tick < deadline:
                    if pub.get_num_connections() == 0:
                        raise RuntimeError("订阅连接已断开。")
                    pub.publish(command)
                    next_tick = time.monotonic() + PERIOD
                    time.sleep(max(0.0, min(next_tick, deadline) - time.monotonic()))
        finally:
            for _ in range(10):
                pub.publish(Twist())
                time.sleep(PERIOD)
            print("已调用发布全零 Twist 10 次；请观察接收端及实际状态。", flush=True)
        return not interrupted and not rospy.is_shutdown()
    finally:
        pub.unregister()
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def controller_connected(rospy, topic):
    """通过本发布节点的 ROS Slave API 核对传输连接的对端名字。"""
    from xmlrpc.client import ServerProxy
    with ServerProxy(rospy.get_node_uri()) as node:
        status, _, links = node.getBusInfo(rospy.get_name())
    return status == 1 and any(
        peer == CONTROLLER and direction == "o" and name == topic and connected
        for _, peer, direction, _, name, connected, *rest in links
    )
