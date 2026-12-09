# LuxiPhase initial test records, July 20-21, 2026

These are the measurement records behind the LuxiEdge whitepaper's LuxiPhase section. LuxiPhase is a hypothesis under development. These records are initial evidence from one synthetic test, not a proven result.

## What was tested

Eight NVIDIA RTX PRO 6000 Blackwell Server Edition GPUs on one rented pod ran a synthetic load: a repeating cycle of heavy matrix multiplication and idle time. Two arms ran the same load. In the baseline arm all eight GPUs ran their busy periods in step. In the LuxiPhase arm the same work was coordinated across the GPUs. Board power was read from `nvidia-smi` and summed across the eight GPUs.

## Files

| File | What it holds |
|---|---|
| `hammer_run_2026-07-20.json` | Power run used in the whitepaper: 72 s per arm at 20 samples per second, full summed-power trace for both arms |
| `timing_run_2026-07-20.json` | Separate timing run: work units completed in 90 s per arm, and power. Used for the throughput cost |
| `gentle_run_2026-07-20.json` | An earlier, lighter run on the same pod (40 s per arm at 10 samples per second), reported for completeness. The whitepaper uses the harsher run |
| `hammer_run_power_traces.png` | Plot of the two power traces from the hammer run |
| `recompute.py` | Recomputes the headline figures from the JSON files in this folder |
| `SHA256SUMS` | Hashes of every file here |

Each JSON also records the SHA-256 of the original, unredacted run file it was made from (`source_file_sha256`). The unredacted originals hold control settings that are not published.

## Headline figures (recompute with `python3 recompute.py`)

| Measure | Baseline (in step) | LuxiPhase arm | Change |
|---|---:|---:|---|
| Standard deviation of summed board power | 693.6 W | 228.6 W | about 3x lower |
| Variance of summed board power | | | 9.21x lower |
| Coefficient of variation | 0.151 | 0.049 | 3.06x lower |
| Mean summed board power | 4,589 W | 4,631 W | +0.9% |
| Work rate (timing run) | 1,150.5 per second | 1,096.6 per second | 4.69% lower |

## Limits that travel with these numbers

1. Synthetic workload, not real inference. No model was served.
2. GPU board power only, as reported by `nvidia-smi`. Not wall-plug, PDU, rack, feeder or site power.
3. The throughput cost comes from a separate timing run with different settings. In that run the baseline arm sat at the GPUs' power limit, so that run is not a power-shape result.
4. One pod, one GPU model, one run per arm, internal. No repeat runs, no other GPU types, no third-party check.
5. The LuxiEdge Inference Engine was not part of this test.

## Not included

The control settings of the test, the test scripts and the LuxiPhase software are not published.
