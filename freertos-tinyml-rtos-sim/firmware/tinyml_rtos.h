#pragma once
#include <stdint.h>
/* FreeRTOS-style task contract for STM32 port (not yet flashed/measured).
 SensorTask prio3 100Hz -> xQueueSend(queue,0) bounded, drop counter
 InferenceTask prio2 -> tinyml_infer_int8(), deadline check
 CommsTask prio1, WatchdogTask checks heartbeat.
 No dynamic allocation in inference loop. */
int tinyml_infer_int8(const float x[12]);
