"""Lightweight person/object detector wrapper (TFLite or ONNX).

Design goals:
- Runs on a Mac for development (test images, no board, no camera).
- Same pre/post-processing code is reused on the UNO Q (Linux side).
- No model file is bundled; see models/README.md and scripts/download_model.sh.
- A SyntheticDetector exercises the pipeline without any model, for tests
  and dry-run benchmarking. It is clearly labelled and never used for
  published results.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time


@dataclass
class Detection:
    label: str
    score: float
    x_min: float  # normalised 0..1
    y_min: float
    x_max: float
    y_max: float


# COCO labels subset we care about first; full list lives with the model.
PERSON_LABEL = "person"


def nms(detections: list[Detection], iou_threshold: float = 0.5) -> list[Detection]:
    """Greedy non-max suppression on normalised boxes."""
    ordered = sorted(detections, key=lambda d: d.score, reverse=True)
    kept: list[Detection] = []
    for det in ordered:
        if all(_iou(det, other) <= iou_threshold for other in kept):
            kept.append(det)
    return kept


def _iou(a: Detection, b: Detection) -> float:
    x1, y1 = max(a.x_min, b.x_min), max(a.y_min, b.y_min)
    x2, y2 = min(a.x_max, b.x_max), min(a.y_max, b.y_max)
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, a.x_max - a.x_min) * max(0.0, a.y_max - a.y_min)
    area_b = max(0.0, b.x_max - b.x_min) * max(0.0, b.y_max - b.y_min)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def filter_detections(
    detections: list[Detection],
    score_threshold: float = 0.5,
    labels: set[str] | None = None,
) -> list[Detection]:
    return [
        d for d in detections
        if d.score >= score_threshold and (labels is None or d.label in labels)
    ]


class SyntheticDetector:
    """Fake detector for pipeline tests / dry runs. NOT for results."""

    name = "synthetic (dry-run only)"

    def detect(self, image) -> list[Detection]:  # image ignored on purpose
        return [
            Detection(PERSON_LABEL, 0.91, 0.30, 0.20, 0.55, 0.90),
            Detection(PERSON_LABEL, 0.88, 0.32, 0.22, 0.56, 0.91),  # duplicate -> NMS
            Detection("chair", 0.40, 0.70, 0.60, 0.90, 0.95),        # low score
        ]


class TFLiteDetector:
    """TensorFlow Lite detector (e.g. SSD MobileNet / EfficientDet-Lite COCO).

    Requires `tflite-runtime` (Linux/board) or `tensorflow` (Mac dev).
    Import is lazy so the rest of the pipeline works without it.
    """

    def __init__(self, model_path: str | Path, labels: list[str] | None = None):
        self.model_path = Path(model_path)
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model not found: {self.model_path}. "
                "Run scripts/download_model.sh or see models/README.md."
            )
        self.labels = labels or []
        self.name = self.model_path.name
        try:
            from tflite_runtime.interpreter import Interpreter  # type: ignore
        except ImportError:
            from tensorflow.lite import Interpreter  # type: ignore
        self._interpreter = Interpreter(model_path=str(self.model_path))
        self._interpreter.allocate_tensors()
        self._input = self._interpreter.get_input_details()[0]
        self._outputs = self._interpreter.get_output_details()

    @property
    def input_size(self) -> tuple[int, int]:
        _, height, width, _ = self._input["shape"]
        return int(width), int(height)

    def detect(self, image_rgb) -> list[Detection]:
        """image_rgb: HxWx3 uint8 numpy array, already resized to input size
        by the caller (see benchmark.py) or resized here if numpy is present."""
        import numpy as np

        width, height = self.input_size
        frame = np.asarray(image_rgb)
        if frame.shape[1] != width or frame.shape[0] != height:
            # Nearest-neighbour resize without extra deps; replace with
            # cv2.resize on target if OpenCV is available.
            ys = (np.linspace(0, frame.shape[0] - 1, height)).astype(int)
            xs = (np.linspace(0, frame.shape[1] - 1, width)).astype(int)
            frame = frame[ys][:, xs]
        if self._input["dtype"] == np.float32:
            tensor = (frame.astype(np.float32) / 255.0)[None, ...]
        else:  # uint8 quantised model
            tensor = frame.astype(np.uint8)[None, ...]
        self._interpreter.set_tensor(self._input["index"], tensor)
        self._interpreter.invoke()
        # Standard TFLite detection outputs: boxes, classes, scores, count.
        boxes = self._interpreter.get_tensor(self._outputs[0]["index"])[0]
        classes = self._interpreter.get_tensor(self._outputs[1]["index"])[0]
        scores = self._interpreter.get_tensor(self._outputs[2]["index"])[0]
        count = int(self._interpreter.get_tensor(self._outputs[3]["index"])[0])
        detections = []
        for i in range(count):
            y_min, x_min, y_max, x_max = (float(v) for v in boxes[i])
            cls = int(classes[i])
            label = self.labels[cls] if cls < len(self.labels) else str(cls)
            detections.append(
                Detection(label, float(scores[i]), x_min, y_min, x_max, y_max)
            )
        return detections


def timed_detect(detector, image) -> tuple[list[Detection], float]:
    """Run detection, return (detections, inference_seconds)."""
    start = time.perf_counter()
    detections = detector.detect(image)
    return detections, time.perf_counter() - start
