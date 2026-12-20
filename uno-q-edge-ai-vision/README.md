# UNO Q Edge AI Vision

Real-time person/object detection on an Arduino UNO Q, with a deterministic
real-time decision loop on its STM32U585 microcontroller.

> **Status: software preparation phase (17 Dec 2026).** The board and USB
> camera are loaned by the school and are not on hand yet. Code in this repo
> is developed and tested on a Mac with test images. **No on-target results
> are claimed yet** — every number in the results table below is marked
> `TO MEASURE` until it is measured on the board.

## Why this project

Most edge-AI demos stop at "the model runs". This project closes the loop:

1. **Perception** — a lightweight detection model (TensorFlow Lite / ONNX)
   runs on the Qualcomm Dragonwing processor under Linux.
2. **Decision** — detections are sent to the STM32U585, which runs a
   deterministic real-time loop (LED matrix / actuator command, watchdog,
   fixed period).
3. **Measurement** — end-to-end latency (frame → decision → action), FPS,
   inference time and memory are measured on target, not estimated.

## Architecture

```
USB camera ──► Qualcomm Dragonwing (Linux)
                 │  capture + preprocessing
                 │  TFLite / ONNX inference (person/object detection)
                 │  non-max suppression, tracking-lite
                 ▼
               bridge (serial / RPC, timestamped messages)
                 ▼
               STM32U585 (real-time MCU)
                 │  fixed-period control loop
                 │  LED matrix / servo / motor command
                 │  watchdog: safe state if no detection heartbeat
                 ▼
               action + latency log
```

## Repository layout

```
uno-q-edge-ai-vision/
├── README.md                  this file
├── requirements.txt           Mac / Linux Python dependencies
├── src/
│   ├── detector.py            TFLite/ONNX detector wrapper (pre/post-processing)
│   ├── benchmark.py           latency / FPS measurement on images or camera
│   └── bridge_protocol.py     timestamped message format Linux → STM32U585
├── tests/
│   └── test_pipeline.py       unit tests runnable without hardware or model
├── models/
│   └── README.md              where to put the .tflite / .onnx model (not committed)
├── firmware_stm32u585/
│   └── README.md              real-time loop design notes (code after board access)
├── docs/
│   ├── MAC_SETUP.md           Arduino App Lab + Python setup on macOS
│   └── DEPLOYMENT_CHECKLIST.md  board + USB camera deployment checklist
├── scripts/
│   └── download_model.sh      fetch a lightweight COCO detection model
└── results/
    └── README.md              measured results go here (empty until on-target)
```

## Quick start (Mac, no hardware)

```bash
cd uno-q-edge-ai-vision
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest tests/ -q          # pipeline tests, no model needed
bash scripts/download_model.sh       # optional: lightweight detection model
python3 src/benchmark.py --model models/detect.tflite --image path/to/test.jpg
```

Without a model file, `benchmark.py --dry-run` exercises the full pipeline
with a synthetic detector so timing/logging code can be validated anywhere.

## Results (to be measured on target)

| Metric | Value | Conditions |
|---|---|---|
| Model | TO MEASURE | name, input size, quantisation |
| Inference time (mean / p95) | TO MEASURE | on Qualcomm Dragonwing, Linux |
| Camera FPS end-to-end | TO MEASURE | USB camera, resolution noted |
| Frame → STM32 action latency | TO MEASURE | timestamped bridge messages |
| STM32 loop period / jitter | TO MEASURE | fixed-period loop on STM32U585 |
| Memory (model + runtime) | TO MEASURE | on target |

No number will be published here until it comes from a log file in
`results/` produced on the board.

## Honesty / scope notes

- Board and USB camera are **loaned by the school** (Grenoble INP – Esisar);
  no hardware modification.
- No laboratory (LCIS) code or data is used in this public project.
- Model weights are downloaded from their official source and are not
  committed to this repo; see `models/README.md` for licence notes.

## Author

Houssam ARDEM — engineering student, Grenoble INP – Esisar (embedded systems,
AI). Looking for a 5–6 month end-of-studies internship from February 2027 in
embedded AI / edge AI.
