# Haplotastic long-read caller update (December 28, 2026)

**What changed.** The long-read caller (PacBio HiFi and Oxford Nanopore) was updated on December 28, 2026:

- SNP genotypes are now chosen after the reads are sorted onto the two copies of each chromosome (phasing), using the copy each read came from. Before, one fixed cutoff on the share of reads showing the variant decided whether one copy or both carried it.
- Sites where the two copies carry two different variant bases are now called as such. Before, only one variant base was kept per site.
- Every PacBio HiFi run checks its own sequencing batch, with no truth set. At homopolymers of 10 or more bases it counts the reads one base short and one base long, and warns when the short share falls outside 40% to 60%. Public 2023 and 2024 PacBio Revio runs (GIAB and SPRQ, four samples) measured 43% to 58%; a 2022 pre-release PacBio batch measured 73% to 74%. The check flagged all three runs of the 2022 batch and none of the 2023 and 2024 runs. It changes no calls; the counts go to the run's statistics file.

## Same bytes

- The VCF is the same at every thread count and work split tested (1 to 8 threads).
- The Python reference and the C++ engine write the same VCF: on a Linux x86 server (a 2 Mb region of HG003) and on a Mac mini M2 Pro (a synthetic test contig).
- Whole-genome HG002 runs (PacBio HiFi and Nanopore) wrote the same VCF on two AMD servers, one with AVX-512 and one without, and with CPU or GPU decompression (ten timed runs per dataset on the second server).

## Speed

The [December 25 whole-genome times](../haplotastic-longread-wholegenome-2026-12-25/) were measured with the build before this update. Re-measured against it on one shared RunPod server (AMD EPYC 7B13, 14 threads, one NVIDIA RTX PRO 4500 Blackwell; median of five runs per build, builds alternated, December 28, 2026):

| HG002 whole genome | December 25 build | December 28 build |
|---|---:|---:|
| PacBio HiFi Revio 48x, CPU decompression | 55.7 s | 67.3 s |
| PacBio HiFi Revio 48x, GPU decompression | 53.4 s | 69.0 s |
| Oxford Nanopore, one flow cell, CPU decompression | 92.4 s | 97.0 s |
| Oxford Nanopore, one flow cell, GPU decompression | 55.4 s | 65.8 s |

Times on that shared server do not carry over to the December 25 server (AMD EPYC 9335), which has not been re-measured.

## Limits

- Internal measurements, not independent validation.
- Long-read accuracy is not published.
- The batch check covers PacBio HiFi only; Nanopore runs report the counts without a warning.
- This folder is a summary; the per-run logs are kept in LuxiEdge's private repositories. No public Haplotastic package is in this repository.
