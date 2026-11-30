"""用 YOLO11n 在 CPU 上处理一张照片，打印检测框并保存标注图。"""

import argparse
from pathlib import Path

from PIL import Image
from torch.hub import download_url_to_file
from ultralytics import YOLO
from ultralytics.utils import ASSETS


MODEL_URL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt"
MODEL_SHA256 = "0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1"
MODEL_PATH = Path("outputs/yolo/yolo11n.pt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, default=ASSETS / "bus.jpg", help="输入照片")
    parser.add_argument("--weights", type=Path, help="已下载的本地检测权重，默认使用 YOLO11n")
    parser.add_argument("--conf", type=float, default=0.50, help="最低置信度")
    parser.add_argument("--iou", type=float, default=0.70, help="NMS 重叠阈值")
    parser.add_argument("--output", type=Path, default=Path("outputs/yolo/bus-detected.jpg"))
    args = parser.parse_args()
    if not args.image.is_file():
        parser.error(f"找不到图片 {args.image}")
    if args.image.resolve() == args.output.resolve():
        parser.error("请为标注图选择另一个文件名，以保留输入照片。")
    if not 0 <= args.conf <= 1 or not 0 <= args.iou <= 1:
        parser.error("--conf 和 --iou 取值范围为 0 到 1。")

    weights = args.weights or MODEL_PATH
    if not weights.is_file():
        if args.weights is not None:
            parser.error(f"找不到指定的本地权重 {weights}")
        weights.parent.mkdir(parents=True, exist_ok=True)
        download_url_to_file(MODEL_URL, str(weights), hash_prefix=MODEL_SHA256)

    model = YOLO(str(weights))
    with Image.open(args.image) as image:
        result = model.predict(image.convert("RGB"), device="cpu", imgsz=640,
                               conf=args.conf, iou=args.iou, verbose=False)[0]

    height, width = result.orig_shape
    print(f"image={args.image.name} size={width}x{height} detections={len(result.boxes)}")
    for box in result.boxes:
        name = result.names[int(box.cls.item())]
        score = box.conf.item()
        xyxy = [round(value) for value in box.xyxy[0].tolist()]
        print(f"{name:12s} conf={score:.3f} xyxy={xyxy}")
    if len(result.boxes) == 0:
        print("没有符合当前阈值的检测框。")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.save(filename=str(args.output))
    print(f"saved={args.output.as_posix()}")


if __name__ == "__main__":
    main()
