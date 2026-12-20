"""Pipeline tests: run anywhere, no hardware, no model file."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from benchmark import run, summarise  # noqa: E402
from bridge_protocol import BridgeMessage, message_from_detections  # noqa: E402
from detector import Detection, SyntheticDetector, filter_detections, nms  # noqa: E402


def test_nms_removes_duplicate_person():
    dets = SyntheticDetector().detect(None)
    kept = nms(filter_detections(dets, score_threshold=0.5))
    assert len(kept) == 1
    assert kept[0].label == "person"
    assert kept[0].score == 0.91


def test_filter_by_label_and_score():
    dets = [
        Detection("person", 0.9, 0, 0, 0.5, 0.5),
        Detection("person", 0.3, 0, 0, 0.5, 0.5),
        Detection("chair", 0.95, 0, 0, 0.5, 0.5),
    ]
    kept = filter_detections(dets, 0.5, labels={"person"})
    assert len(kept) == 1 and kept[0].score == 0.9


def test_bridge_message_roundtrip():
    msg = message_from_detections(
        seq=7, t_capture_ms=1000.0, t_infer_done_ms=1012.5,
        detections=[Detection("person", 0.9, 0.2, 0.1, 0.6, 0.9)],
    )
    assert msg.persons == 1
    assert abs(msg.cx - 0.4) < 1e-9
    assert BridgeMessage.from_line(msg.to_line()) == msg


def test_bridge_message_no_person():
    msg = message_from_detections(0, 0.0, 1.0, [])
    assert msg.persons == 0 and msg.cx == -1.0 and msg.best_score == 0.0


def test_benchmark_dry_run_summary():
    summary, rows = run(SyntheticDetector(), None, iterations=10)
    assert summary["iterations"] == 10
    assert summary["inference_ms_mean"] >= 0
    assert all(r["persons"] == 1 for r in rows)
    assert "host" in summary  # numbers always tied to the machine measured on


def test_summarise_percentiles():
    s = summarise([0.010] * 20)  # 10 ms each
    assert s["inference_ms_mean"] == 10.0
    assert s["fps_from_mean"] == 100.0
