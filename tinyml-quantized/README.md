# TinyML quantized — INT8 weight quantization, host simulation

A no-hardware TinyML study by Houssam ARDEM: train a small neural network,
quantize its weights to INT8, measure the accuracy/size trade-off on host,
and export C-ready weights for a future STM32 port.

## Honest status

- **Simulation / host only. No STM32 board was used and no on-target
  latency, RAM or Flash figure is claimed.**
- Data is **synthetic** accelerometer-like windows (idle / walk-like /
  run-like), generated with a fixed seed. The classes are well separated,
  so 100% test accuracy says the pipeline works — it is not a real-world
  activity-recognition result.
- Quantization is **weight-only INT8** with per-layer scales, simulated by
  dequantization on host. It is not a full integer inference kernel yet.

## Method

Simulated 3-axis windows (64 samples at 50 Hz) → 12 features (axis
mean/std, magnitude mean/std/max, 3 spectral bands) → MLP 12-16-3
(ReLU, softmax), trained from scratch in NumPy (Adam, seed 42,
1,800 samples, 80/20 split).

## Measured on host (25 Dec 2026)

| Metric | Float32 | INT8 weights (simulated) |
|---|---|---|
| Test accuracy (360 synthetic samples) | 100% | 100% |
| Weight storage | 1,036 B | 324 B (−68.7%) |
| Host latency / inference | 20.5 µs | 19.4 µs |

Host latency is a Mac/host Python figure, not comparable to MCU timing.
Raw numbers: [`results/results.json`](results/results.json).

## Run

```bash
python3 src/train_quantize.py          # trains, quantizes, writes results + C header
python3 -m unittest discover -s tests  # 3 tests
```

Exported weights: [`firmware/tinyml_weights.h`](firmware/tinyml_weights.h)
(INT8 weights, per-layer scales, float biases, feature mean/std).

## Next step (needs hardware)

Port the exported header to a Nucleo, write the integer/float inference
loop, and measure DWT cycles, RAM and Flash on target before claiming
any embedded figure.
