# Haplotastic long-read Gate 2: same chr21 VCF bytes on an A100 GPU and on CPUs (December 25, 2026)

**Question:** does the Haplotastic long-read path write the same chromosome 21 VCF bytes on a GPU as on CPUs, across CPU architectures and thread counts, and how long does chromosome 21 take?

**Result: yes, on every machine and thread count tested.** GIAB HG002 PacBio HiFi Revio 48x chromosome 21 (133,605 reads, 762,798 pair-HMM comparisons) gave the exact same VCF md5 `2c81a2197dec54830c86fbfd0f19aac3` from the Python reference, from the native CPU path on a Mac mini M2 Pro (ARM), from the native CPU path on Linux x86 (AMD EPYC 7742), and from the GPU path on one NVIDIA A100 SXM 80GB. All 9 full chromosome 21 runs on the A100 pod matched that md5: the GPU at 4, 8, 16 (twice) and 32 threads, and the pod's CPU at 4, 8, 16 and 32 threads.

LuxiEdge's same-answer guarantee covers GPUs, CPUs and drivers. This Gate 2 measurement covers the GPU, CPU and architecture rows listed below; it ran on one GPU model and one driver version.

Internal measurement, not independent validation. This folder is a summary; the per-run logs, VCFs and build records are kept in LuxiEdge's private repositories. No public Haplotastic package is in this repository.

## What was run

| Item | Value |
|---|---|
| Input | GIAB HG002 chromosome 21, PacBio HiFi Revio 48x (133,605 reads, 762,798 pair-HMM comparisons) |
| Output compared | chr21 VCF md5 against the Python reference, `2c81a2197dec54830c86fbfd0f19aac3` |
| GPU session | One RunPod pod, 1x NVIDIA A100 SXM 80GB, AMD EPYC 7742 host, December 25, 2026 |

## Measured chromosome 21 time

Wall time for the full chromosome 21 run, start to VCF.

| Path | Machine | Threads | chr21 wall time | Same VCF md5 |
|---|---|---:|---:|---|
| Python reference | Mac mini M2 Pro (ARM) | | 5,722 s | yes |
| Native CPU | Mac mini M2 Pro (ARM) | 10 | 40.8 s | yes |
| Native CPU | Linux x86, AMD EPYC 7742 | 4 | 100.2 s | yes |
| Native CPU | Linux x86, AMD EPYC 7742 | 8 | 52.1 s | yes |
| Native CPU | Linux x86, AMD EPYC 7742 | 16 | 29.2 s | yes |
| Native CPU | Linux x86, AMD EPYC 7742 | 32 | 19.9 s | yes |
| Native GPU | 1x NVIDIA A100 SXM 80GB | 4 | 17.9 s | yes |
| Native GPU | 1x NVIDIA A100 SXM 80GB | 8 | 11.0 s | yes |
| Native GPU | 1x NVIDIA A100 SXM 80GB | 16 | 8.744 s and 7.647 s (two runs) | yes, both |
| Native GPU | 1x NVIDIA A100 SXM 80GB | 32 | 9.8 s | yes |

The fastest measured chromosome 21 run is 7.6 to 8.7 s on the A100 at 16 threads, down from 5,722 s for the Python reference on the Mac mini M2 Pro and 40.8 s for the native CPU path on the same Mac mini (10 threads). With the GPU, the remaining time is mostly CPU work outside the pair-HMM step, which is why 32 threads was not faster than 16 on the GPU path.

## Projected whole-genome time

Projected from chr21 (~1.4% of genome), not yet measured whole-genome: about 9 to 10 minutes on 1x A100 with 16 threads, and about 24 minutes CPU-only at 32 threads.

## Limits

- Chromosome 21 only. The whole-genome times above are projections, not measurements.
- One GPU model (NVIDIA A100 SXM 80GB) and one driver version in this session. Other GPU models were not run for long reads here.
- Timings are single runs, except the A100 at 16 threads (two runs).
- Long-read accuracy against a truth set is not reported here.
- No public Haplotastic package is in this repository.
