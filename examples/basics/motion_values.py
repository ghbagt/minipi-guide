"""用速度和时间计算理想变化量，输出到终端。"""
import argparse
import math


VELOCITIES = {
    "forward": (0.05, 0.00),
    "left": (0.00, 0.15),
    "right": (0.00, -0.15),
    "stop": (0.00, 0.00),
}


def ideal_change(velocity, seconds):
    vx, wz = velocity
    return vx * seconds, wz * seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn", choices=["left", "right"], default="left")
    parser.add_argument("--seconds", type=float, default=0.8)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds 需要大于零的有限数值")

    actions = ["forward", args.turn, "stop"]
    for action in actions:
        velocity = VELOCITIES[action]
        travel, yaw = ideal_change(velocity, args.seconds)
        print(f"{action}: travel={travel:.3f} m, yaw={yaw:.3f} rad")


if __name__ == "__main__":
    main()
