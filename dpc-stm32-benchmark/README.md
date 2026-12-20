# DPC vs PID vs MPC — Neural Predictive Control Benchmark on STM32

Benchmark of three controllers on the same DC-motor speed loop:
classical PID, model predictive control (MPC), and differentiable
predictive control (DPC) — a small neural network trained to reproduce
the predictive policy, deployed as pure C inference.

## Status (honest labelling)
- Simulation benchmark: done, see `results/simulation_results.csv`.
- On-target STM32 measurement (inference time µs, RAM/Flash, 100 Hz loop): **pending hardware session**.
- No LCIS code or data is included; this is a clean reimplementation.

## Structure
- `sim/` Python model, PID, MPC, DPC training
- `firmware/` pure-C neural inference for STM32
- `results/` response curves and metrics
- `docs/` method and limits

## Author
Houssam ARDEM — Grenoble INP – Esisar, embedded AI / embedded systems.
