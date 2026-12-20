/* Host test (Mac/Linux, no board): checks the C inference stays in
   [0,12] V and decreases as speed rises toward/above the reference.
   Build: cc -I firmware tests/host_test.c firmware/dpc_inference.c -lm -o /tmp/host_test && /tmp/host_test */
#include <stdio.h>
#include <assert.h>
#include "dpc_inference.h"

int main(void) {
    const float speeds[] = {0.0f, 20.0f, 40.0f, 60.0f, 80.0f, 100.0f, 160.0f};
    float prev = 13.0f;
    for (unsigned i = 0; i < sizeof(speeds) / sizeof(speeds[0]); i++) {
        float u = dpc_control(speeds[i], 80.0f);
        printf("speed=%6.1f rpm  u=%.3f V\n", speeds[i], u);
        assert(u >= 0.0f && u <= 12.0f);
        assert(u <= prev + 1e-6f); /* command must not rise with speed */
        prev = u;
    }
    printf("host_test OK\n");
    return 0;
}
