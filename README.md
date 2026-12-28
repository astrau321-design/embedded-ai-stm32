# Embedded AI on STM32 — from Linux edge vision to real-time neural control

Two connected projects by **Houssam ARDEM** (Grenoble INP – Esisar, embedded
systems & AI), built to prove one thing with measurements, not claims:
**neural networks running in real time on real embedded hardware.**

| Project | What it proves | Status 20 Dec 2026 |
|---|---|---|
| [`uno-q-edge-ai-vision/`](uno-q-edge-ai-vision/) | Edge-AI vision on Qualcomm Linux (Arduino UNO Q) + deterministic decision loop on STM32U585 | Software ready & tested on Mac; board + USB camera loaned by school, on-target measurements pending |
| [`dpc-stm32-benchmark/`](dpc-stm32-benchmark/) | Differentiable Predictive Control (neural network) vs PID vs MPC, pure-C inference for classic STM32 | Simulation done; C inference host-tested; flashing + DWT/RAM/Flash measurements pending Nucleo loan |
| [`freertos-tinyml-rtos-sim/`](freertos-tinyml-rtos-sim/) | FreeRTOS-style 100Hz sensor + bounded queue + TinyML INT8 + deadline/watchdog | Host simulation 28 Dec 2026: 1000 samples, 0 drops/misses under assumed times; no on-target claim |
| [`tinyml-quantized/`](tinyml-quantized/) | TinyML MLP trained from scratch, INT8 weight quantization, C weight export | Host simulation done 25 Dec 2026: 100% synthetic test accuracy float and INT8, weights 1,036 B → 324 B; no on-target claim |

## Honest status — read this first

- **No on-target numbers are claimed yet.** Every results table says
  `TO MEASURE` until a log file produced on the board fills it.
- Simulation numbers are labelled simulation (see below).
- Hardware is **loaned by the school** (Grenoble INP – Esisar): Arduino UNO Q
  + USB camera, and a classic STM32 Nucleo to be requested. No purchase,
  no hardware modification, returned clean.
- **No LCIS laboratory code or data** is used in this public repo. The DPC
  implementation here is a clean reimplementation.
- Model weights are downloaded from their official source, not committed.

## Verified so far (20 Dec 2026, host machine)

- UNO Q pipeline: **6/6 unit tests pass** (NMS, filtering, bridge protocol
  round-trip, benchmark summary) without hardware or model file.
- DPC firmware: **host C test passes** — pure-C inference matches the Python
  model exactly (0 rpm → 12.000 V, 80 rpm → 7.870 V, 160 rpm → 0.000 V),
  output clamped to [0, 12] V, no dynamic allocation.
- Simulation benchmark (DC-motor speed loop, 100 Hz, load disturbance,
  reference 80 rpm) — **simulation only, not hardware**:

  | Controller | RMSE (rpm) | Settling (s) | Overshoot (rpm) |
  |---|---|---|---|
  | PID | 23.9 | 1.10 | 1.74 |
  | MPC | 18.2 | 0.63 | 0.02 |
  | DPC (neural) | 19.98 | 1.28 | 0.0 |

## Architecture in one picture

```
Project 1 — UNO Q:  USB camera → Qualcomm Dragonwing (Linux, TFLite detection)
                    → timestamped bridge → STM32U585 fixed-period loop → action

Project 2 — Nucleo: speed measurement → DPC neural net in pure C (100 Hz,
                    flashed in Flash) → PWM command; DWT cycle counter
                    measures inference time on target
```

Project 1 shows **edge AI under Linux + real-time MCU decision**.
Project 2 shows **firmware-level neural inference on a bare microcontroller**.
Together: the full embedded-AI stack, perception to actuation.

## What will be measured on target (the publishable part)

1. UNO Q: inference mean/p95, camera FPS end-to-end, frame→STM32 action
   latency, STM32 loop period/jitter, memory.
2. Nucleo: DPC inference time in µs (DWT, mean/max over 1,000 calls),
   RAM/Flash from linker `.map`, 100 Hz loop held, command curve vs host test.
3. A 60-second video per project with the measured numbers on screen.

Only then do these numbers go into the README tables, LinkedIn and the CV.

## CV lines (only after measurements — templates, do not use before)

- After UNO Q measurements: *"Edge-AI vision on Arduino UNO Q (Qualcomm Linux
  + STM32U585): person detection at [X] FPS, frame-to-action latency [Y] ms,
  deterministic real-time loop — measured on target, code on GitHub."*
- After Nucleo flashing: *"Neural predictive control (DPC) flashed on STM32
  [model]: pure-C inference in [X] µs at 100 Hz, [Y] KB Flash / [Z] KB RAM,
  benchmarked vs PID/MPC — measured with DWT, code on GitHub."*

## Work plan

See [`PLAN.md`](PLAN.md) — week-by-week real work plan, hardware requests,
and the exact remaining steps (GitHub account creation is the author's step).

## Author

Houssam ARDEM — final-year engineering student, Grenoble INP – Esisar
(embedded systems, systems, AI, cybersecurity). Looking for a 5–6 month
end-of-studies internship from February 2027 in embedded AI / edge AI /
control. English B2. Based in Valence, France, mobile.
