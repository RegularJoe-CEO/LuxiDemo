# Haplotastic long-read whole-genome calling: measured performance (December 25, 2026)

**Result:** Haplotastic completed whole-genome long-read variant calling in 20.5 seconds for PacBio HiFi and 43.9 seconds for Oxford Nanopore using GPU-assisted BAM decompression.

Testing used public HG002 data against GRCh38 on an AMD EPYC 9335 server with a 13.6-CPU allocation, 14 threads and one NVIDIA RTX PRO 4500 Blackwell GPU (one RunPod pod, $0.72/h).

| Dataset | CPU only | GPU-assisted |
|---|---:|---:|
| PacBio HiFi Revio, 48x | 38.4 seconds | 20.5 seconds |
| Oxford Nanopore R10.4.1, one PromethION flow cell | 89.4 seconds | 43.9 seconds |

Results are median times across five runs, measured from a previously read, aligned and sorted BAM file to the completed VCF. Alignment and sorting are excluded. The VCF bytes were the same in all 286 timed runs on three pods: HiFi and Nanopore, CPU and GPU, 1 to 32 threads, one GPU and two.

These measurements replace the whole-genome projection made from chromosome 21 in [`../haplotastic-longread-gate2-2026-12-25/`](../haplotastic-longread-gate2-2026-12-25/) (about 9 to 10 minutes on one A100), which was a projection, not a measurement.

Internal benchmark, not independent validation. This folder is a summary; the per-run logs and build records are kept in LuxiEdge's private repositories. No public Haplotastic package is in this repository.

## What was run

| Item | Value |
|---|---|
| PacBio HiFi input | GIAB `HG002_PacBio-HiFi-Revio_20231031_48x_GRCh38-GIABv3.bam` |
| Nanopore input | Oxford Nanopore open data, `giab_2025.01/basecalling/sup/HG002/PAW70337/calls.sorted.bam` (dna_r10.4.1_e8.2_400bps_sup@v5.0.0), one flow cell |
| Server | RunPod Secure Cloud, $0.72/h; AMD EPYC 9335, 13.6-CPU allocation; one NVIDIA RTX PRO 4500 Blackwell |
| What the GPU does | Decompresses the BAM; every block is checked against its checksum in the BAM; the CPU does the rest |
| Timing | Wall time from the aligned, sorted BAM to the completed VCF, 14 threads, median of 5 runs |

## Limits

- Performance depends on hardware and storage. GPU acceleration improved performance on the tested server configurations but was slower on the tested desktop configuration. CPU decompression remains the default.
- One public human genome (HG002): one PacBio HiFi dataset and one Oxford Nanopore flow cell.
- These are internal computational performance measurements. They do not establish variant-calling accuracy or clinical performance. Long-read accuracy is not published.
- No public Haplotastic package is in this repository.
