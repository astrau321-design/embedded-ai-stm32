#pragma once
/* DPC neural controller: speed (rpm) -> voltage command in [0, 12] V.
   Pure C, no dynamic allocation, deterministic. Safe to call from a
   fixed-period (100 Hz) control loop on STM32. */
float dpc_control(float speed_rpm, float ref_rpm);
