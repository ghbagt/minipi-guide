"""生成 HSV 与直线拟合练习共用的球场图。"""
import argparse
from pathlib import Path

import cv2
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/vision/practice-field.png"))
    args = parser.parse_args()
    image = np.empty((240, 320, 3), dtype=np.uint8)
    # 列方向分成数条草带，用细微的亮度差模拟场地背景。
    for x in range(0, 320, 40):
        green = 110 + 10 * ((x // 40) % 2)
        image[:, x:x + 40] = (52, green, 40)
    cv2.rectangle(image, (46, 14), (271, 52), (235, 235, 235), 3)
    cv2.line(image, (105, 239), (258, 126), (235, 235, 235), 4)
    cv2.circle(image, (244, 90), 4, (30, 30, 220), -1)

    # 一个圆的两半分别采用色环首端和末端的红色。
    rows, cols = np.indices(image.shape[:2])
    ball = (cols - 96) ** 2 + (rows - 96) ** 2 <= 20 ** 2
    image[ball] = (30, 30, 220)
    image[ball & (cols < 96)] = (72, 30, 220)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    ok, png = cv2.imencode(".png", image)
    if not ok:
        raise RuntimeError("无法编码 PNG")
    png.tofile(args.output)
    print(f"saved={args.output.as_posix()} width=320 height=240")


if __name__ == "__main__":
    main()
