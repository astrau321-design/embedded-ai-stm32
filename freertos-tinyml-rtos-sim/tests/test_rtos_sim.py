import sys; sys.path.insert(0,'src')
from rtos_sim import simulate, infer_int8
def test_no_drops_nominal():
 r=simulate(2); assert r['processed']==200 and r['drops']==0 and r['deadline_misses_10ms']==0
def test_overload_misses():
 r=simulate(1,infer_ms=20); assert r['deadline_misses_10ms']>0
def test_infer_class():
 assert infer_int8([0]*12) in (0,1,2)
def test_honest_flags():
 r=simulate(1); assert r['simulation_only'] and not r['on_target_claim']
