"""用 HSV 找出红球，再从图像下半幅的白色像素拟合场地线。"""
import argparse
from pathlib import Path

import cv2
import numpy as np


def red_mask(hsv, min_v):
    # 红色横跨 H=179 与 H=0 之间的接缝；两个闭区间取并集。
    low = cv2.inRange(hsv, (0, 120, min_v), (10, 255, 255))
    high = cv2.inRange(hsv, (170, 120, min_v), (179, 255, 255))
    return cv2.bitwise_or(low, high)


def find_ball(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    moments = cv2.moments(largest)
    if moments["m00"] == 0:  # 一个孤立像素或一条细线的轮廓面积可为零。
        return None
    cx = moments["m10"] / moments["m00"]
    cy = moments["m01"] / moments["m00"]
    return (cx, cy), cv2.boundingRect(largest)


def fit_field_line(mask):
    y, x = np.nonzero(mask)
    if len(x) < 2:
        return None
    points = np.column_stack((x, y)).astype(np.float32)
    vx, vy, x0, y0 = cv2.fitLine(points, cv2.DIST_L2, 0, 0.01, 0.01).ravel()
    direction = np.array([vx, vy])
    center = np.array([x0, y0])
    along = (points - center) @ direction
    across = (points - center) @ np.array([-vy, vx])
    # 本题中的场地线至少长 20 px，且长度至少是横向散布的 3 倍。
    if np.ptp(along) < 20 or np.ptp(along) < 3 * np.ptp(across):
        return None
    endpoints = center + np.array([along.min(), along.max()])[:, None] * direction
    angle = (np.degrees(np.arctan2(vy, vx)) + 90.0) % 180.0 - 90.0
    return float(angle), np.rint(endpoints).astype(int)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, default=Path("assets/practice-field.png"))
    parser.add_argument("--out", type=Path, default=Path("outputs/vision"))
    parser.add_argument("--min-v", type=int, default=80, help="红色像素的最低亮度，0 至 255")
    args = parser.parse_args()
    if not 0 <= args.min_v <= 255:
        parser.error("--min-v 的范围为 0 到 255")
    if not args.image.is_file() or args.image.stat().st_size == 0:
        parser.error(f"找不到非空输入图像：{args.image}")
    image = cv2.imdecode(np.fromfile(args.image, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        parser.error(f"无法解码图像：{args.image}")
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    height, width = image.shape[:2]
    print(f"width={width} height={height}")

    mask = red_mask(hsv, args.min_v)
    print(f"red_pixels={cv2.countNonZero(mask)}")
    overlay = image.copy()
    ball = find_ball(mask)
    if ball is None:
        print("ball=none")
    else:
        (cx, cy), (x, y, w, h) = ball
        print(f"ball_center=({cx:.1f},{cy:.1f}) box_xywh=({x},{y},{w},{h})")
        cv2.rectangle(overlay, (x, y), (x + w - 1, y + h - 1), (0, 255, 255), 2)
        cv2.circle(overlay, (round(cx), round(cy)), 3, (0, 255, 255), -1)

    white = cv2.inRange(hsv, (0, 0, 190), (179, 55, 255))
    white[:height // 2] = 0
    line = fit_field_line(white)
    if line is None:
        print("line=none")
    else:
        angle, (start, end) = line
        print(f"line_angle_deg={angle:.1f}")
        cv2.line(overlay, tuple(start), tuple(end), (255, 80, 0), 2)

    args.out.mkdir(parents=True, exist_ok=True)
    for name, picture in (("red-mask", mask), ("line-mask", white), ("overlay", overlay)):
        ok, png = cv2.imencode(".png", picture)
        if not ok:
            raise RuntimeError(f"无法编码 {name}")
        png.tofile(args.out / f"{name}.png")
    print(f"output_dir={args.out.as_posix()}")


if __name__ == "__main__":
    main()
