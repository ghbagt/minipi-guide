"""在练习话题上观察一条 Twist 的前向与偏航速度，按 Ctrl+C 结束。"""
import rospy
from geometry_msgs.msg import Twist


def show(message):
    vx = message.linear.x
    wz = message.angular.z
    print(f"vx={vx:+.2f} m/s   wz={wz:+.2f} rad/s", flush=True)


if __name__ == "__main__":
    rospy.init_node("minipi_listener", anonymous=True)
    rospy.Subscriber("/minipi_lab/cmd_vel", Twist, show, queue_size=10)
    rospy.spin()
