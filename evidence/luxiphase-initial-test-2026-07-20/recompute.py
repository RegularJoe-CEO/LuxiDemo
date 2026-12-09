#!/usr/bin/env python3
"""Recompute the headline figures from the records in this folder only.
Usage: python3 recompute.py   (run inside this folder; needs only Python 3)"""
import json, statistics as st
def load(n): return json.load(open(n))
h=load('hammer_run_2026-07-20.json')
b=h['arms']['baseline_in_step']['trace_sum_W']; l=h['arms']['luxiphase']['trace_sum_W']
sb,sl=st.pstdev(b),st.pstdev(l)
print('Hammer run (power):')
print(f'  baseline  n={len(b)} mean={st.mean(b):.1f} W  std={sb:.1f} W  cv={sb/st.mean(b):.4f}')
print(f'  luxiphase n={len(l)} mean={st.mean(l):.1f} W  std={sl:.1f} W  cv={sl/st.mean(l):.4f}')
print(f'  variance ratio (baseline/luxiphase) = {sb**2/sl**2:.2f}x   cv ratio = {(sb/st.mean(b))/(sl/st.mean(l)):.2f}x   mean delta = {100*(st.mean(l)/st.mean(b)-1):+.2f}%')
t=load('timing_run_2026-07-20.json')['arms']
rb=t['baseline_in_step']['total_dual_gemm_iters']/t['baseline_in_step']['measure_s']
rl=t['luxiphase']['total_dual_gemm_iters']/t['luxiphase']['measure_s']
print('Timing run (throughput):')
print(f'  baseline {rb:.1f} work units/s   luxiphase {rl:.1f} work units/s   change = {100*(rl/rb-1):+.2f}%')
g=load('gentle_run_2026-07-20.json')['arms']
gb=g['baseline_in_step']['trace_sum_W']; gl=g['luxiphase']['trace_sum_W']
print('Gentler run (power):')
print(f'  variance ratio = {st.pstdev(gb)**2/st.pstdev(gl)**2:.2f}x   cv ratio = {(st.pstdev(gb)/st.mean(gb))/(st.pstdev(gl)/st.mean(gl)):.2f}x')
