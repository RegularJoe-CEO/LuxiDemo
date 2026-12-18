# Haplotastic calling step: same VCF bytes across NVIDIA GPU models and clouds (December 9 and 18, 2026)

**Question:** does the Haplotastic GPU calling step write the same VCF bytes on different NVIDIA GPU models, host CPUs and clouds?

**Result: yes, on every machine tested.** HG002 chromosome 20 at 30x gave the same final VCF on every GPU: 118,061 records, body md5 `0dfd53b3a1aeefa2361b70e1989a2bdf`. The intermediate calling-chain VCF was also identical every time (`7393f62380b986c6ae99a6f7c228a42b`).

Internal measurements, not independent validation. This folder is a summary; the per-machine logs, VCFs and build records are kept in LuxiEdge's private repositories. Speed first: Haplotastic called a 30x whole genome (HG002) in 40 min 2 s on one RunPod RTX PRO 4500 Blackwell pod, about 6x faster than GATK 4.6.2.0 best practice timed on HG003 on the same pod type (November 2026). Speed and accuracy against GATK, with the limits: [luxiedge.com/haplotastic](https://luxiedge.com/haplotastic).

## What was run

| Item | Value |
|---|---|
| Build | GPU calling step of the November 21, 2026 build: the calling chain plus its add-on stage |
| Input | GIAB HG002 chromosome 20, 30x Illumina, GRCh38 |
| Output compared | Final VCF body (header lines removed) and the intermediate calling-chain VCF |

## Per machine

| GPU | Architecture | Host CPU | Cloud, date | Build change | Output |
|---|---|---|---|---|---|
| RTX PRO 6000 Blackwell, MIG 1g.24gb slice | sm_120 | AMD EPYC 9554 | RunPod, Dec 9 | none | identical |
| RTX PRO 4000 Blackwell | sm_120 | AMD EPYC 7443 | RunPod, Dec 9 | CPU helper libraries rebuilt for AVX2 | identical |
| L4 | sm_89 | AMD EPYC 7713 | RunPod, Dec 9 | CPU helper libraries rebuilt for AVX2 | identical |
| RTX A6000 (2 pods) | sm_86 | Intel Xeon Gold 6342 | RunPod, Dec 9 | one GPU kernel rebuilt for sm_80 | identical |
| A100 SXM4 80GB | sm_80 | Intel Xeon Platinum 8470 | RunPod, Dec 9 | one GPU kernel rebuilt for sm_80 | identical |
| RTX PRO 6000 Blackwell Server | sm_120 | Intel Xeon Platinum 8559C | Amazon Web Services, Dec 18 | none | identical (calling step for chromosome 20 in 1 min 18 s) |
| L40S | sm_89 | AMD EPYC 7R13 | Amazon Web Services, Dec 18 | CPU helper libraries rebuilt for AVX2 | identical (calling step for chromosome 20 in 1 min 39 s) |

Rebuilding for older hardware did not change the output: the sm_80 rebuild of the pair-HMM GPU kernel and the AVX2 rebuild of the CPU helper libraries gave the same bytes as the archived binaries.

Earlier, same build: RTX PRO 6000 Blackwell (November 29, same chromosome 20 md5). Earlier builds: identical output on RTX PRO 6000, H200 and RTX PRO 4500 (November 4).

## Limits

- **The calling step only.** The current build adds a filter and a small CNN after this step. Those were not rerun across GPU models here.
- **Chromosome 20** for the cross-machine byte check.
- **NVIDIA only.** No AMD or Intel GPU was tried. The GPU kernels would need a HIP port for AMD, not a build flag.
- **Ampere needs a rebuild.** The archived pair-HMM kernel ships for sm_89 and newer; A100 and RTX A6000 needed it rebuilt for sm_80. Turing and older were not tried.
- **Older CPUs need a rebuild.** The archived helper libraries use AVX-512; hosts without it need them rebuilt for AVX2 (output unchanged).
- No public Haplotastic package is in this repository.
