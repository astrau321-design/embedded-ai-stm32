/* Pure-C DPC inference: 1 -> 16 (tanh) -> 1. Weights exported from sim/.
   No dynamic allocation. Measure with DWT cycle counter on target. */
#include <math.h>
#include "dpc_weights.h"
float dpc_control(float speed_rpm, float ref_rpm) {
    float x = speed_rpm / 160.0f; (void)ref_rpm;
    float acc = DPC_B2;
    for (int i = 0; i < 16; i++)
        acc += tanhf(x * DPC_W1[i] + DPC_B1[i]) * DPC_W2[i];
    float u = acc * 12.0f;
    return u < 0.0f ? 0.0f : (u > 12.0f ? 12.0f : u);
}
