"""TinyML INT8 weight-quantization study, host/simulation only.

Synthetic 3-axis accelerometer-like windows -> 12 features -> MLP 12-16-3.
No hardware, no on-target claim: accuracy/size/host latency measured on host.
Weight-only INT8 quantization with per-layer scales, simulated by
dequantization on host (not a full integer kernel).
"""
import json, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 42

def make_windows(n_per_class=600, seed=SEED):
    rng = np.random.default_rng(seed)
    t = np.arange(64) / 50.0  # 50 Hz, 1.28 s window (simulated)
    X, y = [], []
    # class: (freq Hz, amplitude, noise) idle / walk-like / run-like, synthetic
    params = [(0.3, 0.05, 0.02), (1.8, 0.6, 0.08), (2.8, 1.4, 0.15)]
    for c, (f, amp, noise) in enumerate(params):
        for _ in range(n_per_class):
            ff = f * rng.uniform(0.85, 1.15); aa = amp * rng.uniform(0.8, 1.25)
            ph = rng.uniform(0, 2*np.pi, 3)
            sig = np.stack([aa*np.sin(2*np.pi*ff*t+ph[i])*(0.6+0.4*i/2)
                            + rng.normal(0, noise, 64) for i in range(3)], axis=1)
            sig[:, 2] += 1.0  # gravity on z
            X.append(features(sig)); y.append(c)
    return np.array(X), np.array(y)

def features(sig):
    mag = np.linalg.norm(sig, axis=1)
    spec = np.abs(np.fft.rfft(mag - mag.mean()))
    bands = [spec[1:4].mean(), spec[4:8].mean(), spec[8:16].mean()]
    return np.array([sig.mean(0)[0], sig.mean(0)[1], sig.mean(0)[2],
                     sig.std(0)[0], sig.std(0)[1], sig.std(0)[2],
                     mag.mean(), mag.std(), mag.max(),
                     *bands])

def softmax(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)

def forward(X, W1, b1, W2, b2):
    return softmax(np.maximum(0, X @ W1 + b1) @ W2 + b2)

def train(X, y, epochs=300, seed=SEED):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, np.sqrt(2/12), (12, 16)); b1 = np.zeros(16)
    W2 = rng.normal(0, np.sqrt(2/16), (16, 3)); b2 = np.zeros(3)
    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]; v = [np.zeros_like(p) for p in params]
    Y = np.eye(3)[y]; n = len(X)
    for ep in range(1, epochs+1):
        h_pre = X @ W1 + b1; h = np.maximum(0, h_pre); p = softmax(h @ W2 + b2)
        dz = (p - Y) / n
        grads = [X.T @ ((dz @ W2.T) * (h_pre > 0)), ((dz @ W2.T) * (h_pre > 0)).sum(0),
                 h.T @ dz, dz.sum(0)]
        for i in range(4):
            m[i] = 0.9*m[i] + 0.1*grads[i]; v[i] = 0.999*v[i] + 0.001*grads[i]**2
            params[i] -= 0.01 * (m[i]/(1-0.9**ep)) / (np.sqrt(v[i]/(1-0.999**ep)) + 1e-8)
        W1, b1, W2, b2 = params
    return W1, b1, W2, b2

def quantize_int8(W):
    scale = np.abs(W).max() / 127.0
    q = np.clip(np.round(W / scale), -127, 127).astype(np.int8)
    return q, float(scale)

def main():
    X, y = make_windows()
    rng = np.random.default_rng(SEED); idx = rng.permutation(len(X))
    X, y = X[idx], y[idx]
    split = int(0.8 * len(X))
    Xtr, ytr, Xte, yte = X[:split], y[:split], X[split:], y[split:]
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Xtr_n, Xte_n = (Xtr-mu)/sd, (Xte-mu)/sd
    W1, b1, W2, b2 = train(Xtr_n, ytr)
    q1, s1 = quantize_int8(W1); q2, s2 = quantize_int8(W2)
    acc_f = float((forward(Xte_n, W1, b1, W2, b2).argmax(1) == yte).mean())
    acc_q = float((forward(Xte_n, q1.astype(float)*s1, b1, q2.astype(float)*s2, b2).argmax(1) == yte).mean())
    # weight storage bytes: float32 vs int8 weights + float32 biases/scales/norm
    float_bytes = int((W1.size + W2.size + b1.size + b2.size) * 4)
    int8_bytes = int(q1.size + q2.size + (b1.size + b2.size + 2) * 4)
    def latency(args, reps=200):
        t0 = time.perf_counter()
        for _ in range(reps): forward(Xte_n[:1], *args)
        return (time.perf_counter()-t0)/reps*1e6
    res = {
        "dataset": "synthetic accelerometer-like windows, 50 Hz simulated, 1800 samples, 12 features, 3 classes",
        "model": "MLP 12-16-3, ReLU, softmax", "seed": SEED,
        "test_samples": int(len(yte)),
        "accuracy_float32": round(acc_f, 4), "accuracy_int8_weights_simulated": round(acc_q, 4),
        "weight_storage_float32_bytes": float_bytes,
        "weight_storage_int8_bytes": int8_bytes,
        "size_reduction_percent": round(100*(1-int8_bytes/float_bytes), 1),
        "host_latency_us_per_inference_float": round(latency((W1,b1,W2,b2)), 1),
        "host_latency_us_per_inference_int8_simulated": round(latency((q1.astype(float)*s1,b1,q2.astype(float)*s2,b2)), 1),
        "note": "Host simulation only. No STM32/on-target measurement. INT8 = weight-only, dequantized on host, not a full integer kernel.",
    }
    (ROOT/"results").mkdir(exist_ok=True); (ROOT/"firmware").mkdir(exist_ok=True)
    (ROOT/"results/results.json").write_text(json.dumps(res, indent=2)+"\n")
    def arr(name, a, typ):
        flat = ", ".join(f"{v:.8g}" if typ=="float" else str(int(v)) for v in a.ravel())
        return f"static const {typ} {name}[{a.size}] = {{{flat}}};\n"
    hdr = ("/* Generated by src/train_quantize.py - host simulation, not on-target validated. */\n"
           "#pragma once\n#include <stdint.h>\n"
           "#define TINYML_INPUTS 12\n#define TINYML_HIDDEN 16\n#define TINYML_CLASSES 3\n"
           + arr("tinyml_feature_mean", mu, "float") + arr("tinyml_feature_std", sd, "float")
           + arr("tinyml_w1_int8", q1, "int8_t") + f"static const float tinyml_w1_scale = {s1:.8g}f;\n"
           + arr("tinyml_b1", b1, "float")
           + arr("tinyml_w2_int8", q2, "int8_t") + f"static const float tinyml_w2_scale = {s2:.8g}f;\n"
           + arr("tinyml_b2", b2, "float"))
    (ROOT/"firmware/tinyml_weights.h").write_text(hdr)
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
