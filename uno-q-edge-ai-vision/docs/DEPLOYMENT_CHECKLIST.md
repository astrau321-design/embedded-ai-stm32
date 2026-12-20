# Deployment checklist — board + USB camera (loaned)

## Before leaving school / lab

- [ ] Arduino UNO Q board + USB-C cable (data cable, not charge-only)
- [ ] USB camera (note the model written on it) + any adapter needed
- [ ] Confirm loan duration and return conditions; photo of board state
- [ ] Mac charged, this repo cloned, App Lab installed (see MAC_SETUP.md)

## First power-up

- [ ] Connect UNO Q to Mac by USB-C; open Arduino App Lab; board detected
- [ ] Run an official blink / LED-matrix example (validates both processors)
- [ ] Note firmware / App Lab versions in `results/deployment-notes.md`
- [ ] Connect USB camera; run official camera/vision example if available;
      note resolution and FPS shown by the example

## Deploy this project

- [ ] Copy repo to the board's Linux side (git clone or App Lab transfer)
- [ ] Install Python deps on board (`pip install -r requirements.txt`,
      prefer `tflite-runtime` over full TensorFlow on target)
- [ ] Download model on board: `bash scripts/download_model.sh`
- [ ] Test on a still image first: `benchmark.py --model ... --image ...`
- [ ] Then camera loop; verify person detection visually before measuring

## Measure (this is the publishable part)

- [ ] Inference mean/p95 on board, 200+ iterations, log CSV in `results/`
- [ ] End-to-end camera FPS at noted resolution
- [ ] Frame → STM32 action latency from bridge timestamps + STM32 ack
- [ ] STM32 loop period/jitter; watchdog behaviour when camera is unplugged
- [ ] Memory: model size, runtime RSS
- [ ] Fill README results table ONLY from these logs, with conditions

## STM32U585 real-time side

- [ ] Fixed-period loop receives bridge messages (see src/bridge_protocol.py)
- [ ] LED matrix shows person count / direction; servo or motor if available
- [ ] Safe state if no heartbeat for > 500 ms (tune after measurement)

## Publish

- [ ] 60-second video: board + camera, live detection, real-time action,
      measured numbers on screen
- [ ] README results + architecture photo; push to GitHub
- [ ] LinkedIn post + CV line with measured figures only
- [ ] Return board/camera clean, with thanks; keep repo and logs
