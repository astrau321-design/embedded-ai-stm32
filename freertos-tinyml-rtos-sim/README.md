# FreeRTOS-style Real-Time TinyML — host simulation

**Author:** Houssam ARDEM, Grenoble INP – Esisar. **Status: simulation only, no hardware, no on-target claim.**

## Why this differentiates
Most candidates show a model. This shows a *system*: periodic sensing, bounded queue/backpressure, priority tasks, deadline accounting, watchdog, INT8 inference, overload behaviour — the questions embedded recruiters ask.

## Architecture
```
SensorTask 100Hz prio3 -> bounded queue(8), drop counter
InferenceTask prio2 -> TinyML MLP 12-16-3 INT8 weights, deadline 10ms
CommsTask prio1 -> result
Watchdog -> heartbeat / latency >50ms event
No dynamic allocation in inference loop (C port contract in firmware/)
```

## Results (deterministic host simulation, assumed 2.0ms inference + 0.5ms comms)
1000 samples/10s, processed 1000, drops 0, deadline misses 0, watchdog 0,
latency mean/p95/max 2.5ms (by assumption), release jitter mean 0.287ms p95 0.449ms,
memory estimate queue 512B + weights 240B + activations 76B.
Host Python inference 37.9µs (host only, not MCU). See results/results.json.
Overload test (20ms inference) correctly produces deadline misses.

## Run
`python3 src/rtos_sim.py` · tests in tests/test_rtos_sim.py (4/4) · `gcc -c firmware/tinyml_rtos.c`

## Limits / next on hardware
Execution times assumed, scheduler abstracted, synthetic features, C weights placeholder.
On Nucleo: real FreeRTOS, DWT inference µs, stack high-water marks, .map RAM/Flash, logic-analyser jitter. Only then CV numbers.
