"""在课程练习话题上用原生 rospy 写一次短时前进请求。"""
import time

import rospy
from geometry_msgs.msg import Twist


def main():
    rospy.init_node("minipi_first_twist", anonymous=True, disable_signals=True)
    publisher = rospy.Publisher("/minipi_lab/cmd_vel", Twist, queue_size=1)
    deadline = time.monotonic() + 5.0
    while publisher.get_num_connections() == 0:
        if time.monotonic() >= deadline:
            raise SystemExit("请在同一个练习 Master 上先打开订阅窗口。")
        time.sleep(0.05)

    command = Twist()
    command.linear.x = 0.05
    try:
        for _ in range(8):
            publisher.publish(command)
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("收到中断，开始发送零速度。")
    finally:
        for _ in range(10):
            publisher.publish(Twist())
            time.sleep(0.1)
        rospy.signal_shutdown("练习结束")


if __name__ == "__main__":
    main()
