"""Deterministic FreeRTOS-style scheduling simulation + TinyML INT8 inference.

Host simulation only. No STM32/FreeRTOS on-target claim.
Tasks: Sensor 100Hz prio3, Inference prio2, Comms prio1, Watchdog.
Bounded queue, deadline accounting, jitter/latency stats.
"""
import json, math, random, statistics, time
from collections import deque
from dataclasses import dataclass

@dataclass
class Sample:
    seq:int; t_release:float; features:list

# TinyML MLP 12-16-3 INT8 weights (deterministic, synthetic)
random.seed(42)
W1=[[random.randint(-127,127) for _ in range(12)] for _ in range(16)]
W2=[[random.randint(-127,127) for _ in range(16)] for _ in range(3)]
SCALE=1/127

def infer_int8(x):
    h=[max(0.0,sum(x[j]*W1[i][j]*SCALE for j in range(12))/12) for i in range(16)]
    logits=[sum(h[j]*W2[i][j]*SCALE for j in range(16))/16 for i in range(3)]
    return max(range(3),key=lambda i:logits[i])

def simulate(duration_s=10.0, sensor_hz=100, queue_max=8, infer_ms=2.0, comms_ms=0.5):
    period=1/sensor_hz; n=int(duration_s*sensor_hz)
    queue=deque(); lat=[]; jitter=[]; drops=0; misses=0; watchdog=0; classes=[0,0,0]
    cpu_free=0.0; last_release=None
    for seq in range(n):
        # deterministic release jitter +-0.3ms (simulated timer)
        rel=seq*period+0.0003*math.sin(seq*1.7)
        if last_release is not None: jitter.append(abs((rel-last_release)-period)*1000)
        last_release=rel
        if len(queue)>=queue_max: drops+=1; continue
        feats=[math.sin(seq*0.1+j) for j in range(12)]
        queue.append(Sample(seq,rel,feats))
        # inference task runs when CPU free (preemptive priority abstraction)
        while queue:
            s=queue.popleft(); start=max(cpu_free,s.t_release)
            cls=infer_int8(s.features); classes[cls]+=1
            finish=start+infer_ms/1000+comms_ms/1000; cpu_free=finish
            latency=(finish-s.t_release)*1000; lat.append(latency)
            if latency>period*1000: misses+=1
            if latency>50: watchdog+=1
    def stats(v): return {"mean":round(statistics.mean(v),3),"p95":round(sorted(v)[int(.95*len(v))-1],3),"max":round(max(v),3)}
    return {"simulation_only":True,"on_target_claim":False,"duration_s":duration_s,"sensor_hz":sensor_hz,
      "samples":n,"processed":len(lat),"drops":drops,"deadline_misses_10ms":misses,"watchdog_events_50ms":watchdog,
      "latency_ms":stats(lat),"release_jitter_ms":stats(jitter),"classes":classes,
      "queue_max":queue_max,"assumed_inference_ms":infer_ms,"assumed_comms_ms":comms_ms,
      "memory_estimate_bytes":{"queue":queue_max*(12*4+16),"weights_int8":16*12+3*16,"activations":16*4+3*4},
      "note":"Assumed execution times; deterministic host simulation, not FreeRTOS/STM32 measurement."}

if __name__=="__main__":
    # host timing of inference function (host only)
    x=[0.1]*12; t0=time.perf_counter()
    for _ in range(10000): infer_int8(x)
    host_us=(time.perf_counter()-t0)/10000*1e6
    r=simulate(); r["host_inference_us_python"]=round(host_us,2)
    print(json.dumps(r,indent=2))
    open("results/results.json","w").write(json.dumps(r,indent=2))
