"""请求一次短时机体速度。无参数时仅在屏幕预览。"""
import argparse

from mini_pi_motion import run_plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vx", type=float, default=0.05, help="机体前向速度，m/s")
    parser.add_argument("--wz", type=float, default=0.0, help="机体偏航角速度，rad/s")
    parser.add_argument("--seconds", type=float, default=0.8, help="持续时间，秒")
    parser.add_argument("--mode", choices=("preview", "lesson", "robot"), default="preview")
    args = parser.parse_args()
    segment = (args.vx, args.wz, args.seconds)
    try:
        run_plan([segment], mode=args.mode)
    except (ImportError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"速度练习结束：{error}\n")


if __name__ == "__main__":
    main()
