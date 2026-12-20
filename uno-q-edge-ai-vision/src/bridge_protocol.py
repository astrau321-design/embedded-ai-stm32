"""Timestamped message format: Linux (Qualcomm) -> STM32U585.

One JSON object per line over the bridge (serial/RPC). Timestamps use a
monotonic clock on the Linux side; the STM32 echoes the sequence number in
its acknowledgement so frame->action latency can be computed from logs.

Message example:
{"seq": 42, "t_capture_ms": 123456.7, "t_infer_done_ms": 123470.1,
 "persons": 1, "best_score": 0.91, "cx": 0.42, "cy": 0.55}
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass


@dataclass
class BridgeMessage:
    seq: int
    t_capture_ms: float
    t_infer_done_ms: float
    persons: int
    best_score: float
    cx: float  # normalised centre of best person detection, -1 if none
    cy: float

    def to_line(self) -> str:
        return json.dumps(asdict(self), separators=(",", ":")) + "\n"

    @classmethod
    def from_line(cls, line: str) -> "BridgeMessage":
        return cls(**json.loads(line))


def message_from_detections(seq, t_capture_ms, t_infer_done_ms, detections):
    persons = [d for d in detections if d.label == "person"]
    if persons:
        best = max(persons, key=lambda d: d.score)
        cx = (best.x_min + best.x_max) / 2.0
        cy = (best.y_min + best.y_max) / 2.0
        score = best.score
    else:
        cx = cy = -1.0
        score = 0.0
    return BridgeMessage(
        seq=seq,
        t_capture_ms=t_capture_ms,
        t_infer_done_ms=t_infer_done_ms,
        persons=len(persons),
        best_score=round(score, 4),
        cx=round(cx, 4),
        cy=round(cy, 4),
    )
