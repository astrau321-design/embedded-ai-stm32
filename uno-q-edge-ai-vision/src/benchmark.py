"""Latency / FPS benchmark for the detector pipeline.

Modes:
  --dry-run                 synthetic detector, no model/camera (Mac dev)
  --model M --image IMG     run on one test image, N iterations
  --model M --camera 0      USB camera loop (on the UNO Q, later)

Outputs a JSON summary (mean/p95 inference ms, FPS) and optionally a CSV
log. Numbers are only meaningful for the machine they were measured on;
the summary records hostname/platform so Mac numbers can never be mistaken
for on-target numbers.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import socket
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detector import SyntheticDetector, filter_detections, nms, timed_detect  # noqa: E402
from bridge_protocol import message_from_detections  # noqa: E402


def summarise(times_s: list[float]) -> dict:
    ms = sorted(t * 1000.0 for t in times_s)
    p95 = ms[min(len(ms) - 1, int(0.95 * len(ms)))] if ms else 0.0
    mean = statistics.mean(ms) if ms else 0.0
    return {
        "iterations": len(ms),
        "inference_ms_mean": round(mean, 3),
        "inference_ms_p95": round(p95, 3),
        "inference_ms_min": round(ms[0], 3) if ms else 0.0,
        "fps_from_mean": round(1000.0 / mean, 2) if mean > 0 else 0.0,
    }


def run(detector, image, iterations: int, warmup: int = 3) -> tuple[dict, list[dict]]:
    rows = []
    for i in range(warmup + iterations):
        t0 = time.perf_counter()
        detections, infer_s = timed_detect(detector, image)
        kept = nms(filter_detections(detections, score_threshold=0.5))
        msg = message_from_detections(
            seq=i,
            t_capture_ms=t0 * 1000.0,
            t_infer_done_ms=(t0 + infer_s) * 1000.0,
            detections=kept,
        )
        if i >= warmup:
            rows.append(
                {
                    "seq": msg.seq,
                    "inference_ms": round(infer_s * 1000.0, 3),
                    "persons": msg.persons,
                    "best_score": msg.best_score,
                }
            )
    summary = summarise([r["inference_ms"] / 1000.0 for r in rows])
    summary.update(
        {
            "detector": detector.name,
            "host": socket.gethostname(),
            "platform": platform.platform(),
            "note": "Measured on the host above. On-target numbers must be "
                    "re-measured on the UNO Q before publication.",
        }
    )
    return summary, rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="synthetic detector, no model needed")
    parser.add_argument("--model", help="path to .tflite model")
    parser.add_argument("--image", help="test image path (jpg/png)")
    parser.add_argument("--iterations", type=int, default=50)
    parser.add_argument("--csv", help="optional CSV log output path")
    args = parser.parse_args()

    if args.dry_run:
        detector, image = SyntheticDetector(), None
    elif args.model and args.image:
        from detector import TFLiteDetector
        import numpy as np
        from PIL import Image

        detector = TFLiteDetector(args.model)
        image = np.asarray(Image.open(args.image).convert("RGB"))
    else:
        parser.error("use --dry-run, or --model + --image")

    summary, rows = run(detector, image, args.iterations)
    print(json.dumps(summary, indent=2))
    if args.csv:
        with open(args.csv, "w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"CSV log written to {args.csv}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
