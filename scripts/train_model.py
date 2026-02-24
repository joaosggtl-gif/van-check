"""Train a YOLOv8 model for vehicle damage detection.

Usage:
    python scripts/train_model.py --data path/to/dataset.yaml --epochs 100

The dataset should be in YOLO format with the following structure:
    dataset/
    ├── train/
    │   ├── images/
    │   └── labels/
    ├── val/
    │   ├── images/
    │   └── labels/
    └── dataset.yaml

Classes (defined in model/classes.yaml):
    0: scratch
    1: dent
    2: broken_light
    3: crack
    4: paint_damage
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def train(data_yaml: str, epochs: int = 100, imgsz: int = 640, batch: int = 16):
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")

    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        name="van_check_damage",
        project="runs/train",
    )

    best_model = Path("runs/train/van_check_damage/weights/best.pt")
    target = Path("model/yolov8_damage.pt")
    if best_model.exists():
        import shutil
        shutil.copy2(best_model, target)
        print(f"Best model saved to {target}")

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train damage detection model")
    parser.add_argument("--data", required=True, help="Path to dataset YAML")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    args = parser.parse_args()

    train(args.data, args.epochs, args.imgsz, args.batch)
