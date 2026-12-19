# Haplotastic current build: rebuilt, same whole-genome bytes on RunPod and AWS, scored with nf-core (December 19, 2026)

**Question:** does the full current Haplotastic build (calling, filter and CNN steps) reproduce its published HG002 result from a clean rebuild, and does it write the same bytes on a second GPU model, host CPU vendor, driver and cloud?

**Result: yes.** Rebuilt from its reproduce kit on two fresh machines, the build wrote the same HG002 whole-genome VCF record bytes as its November 24, 2026 timed run on both: 4,700,086 records, body md5 `e490c44e8e6c5ff654a23e85cfeb2c6a` (`bcftools view -H`). The two VCF files differ only in one header line that records the run date. Accuracy is unchanged: 34,745 SNP and 9,760 indel errors on HG002.

Internal measurements, not independent validation. This folder is a summary; the per-machine logs, VCFs and build records are kept in LuxiEdge's private repositories. Speed first: on the RunPod RTX PRO 4500 Blackwell pod type used for the published timing, the rerun took 38 min 34 s for the 30x whole genome (published: 40 min 2 s, about 6x faster than GATK 4.6.2.0 best practice timed on HG003 on the same pod type). Speed and accuracy against GATK, with the limits: [luxiedge.com/haplotastic](https://luxiedge.com/haplotastic).

## What was run

| Item | Value |
|---|---|
| Build | The current build (November 23-24, 2026): GPU calling chain and add-on stage, then the filter and small CNN steps |
| Input | GIAB HG002, 30x Illumina, GRCh38, chromosomes 1-22 |
| Output compared | 22 per-chromosome calling-step tables, the calling VCF, the final VCF, the CNN outputs |

## Per machine

| | RunPod | Amazon Web Services |
|---|---|---|
| GPU | RTX PRO 4500 Blackwell Server | RTX PRO 6000 Blackwell Server (g7e.4xlarge) |
| GPU driver | 595.112.07 | 620.70.10 |
| Host CPU | AMD EPYC 9335 (13.6-CPU limit) | Intel Xeon Platinum 8559C (16 vCPU) |
| 22 per-chromosome calling-step tables | identical | identical |
| Calling VCF body md5 | `97b1a10f650ab8933198336a15baab21` | `97b1a10f650ab8933198336a15baab21` |
| Final VCF body md5 | `e490c44e8e6c5ff654a23e85cfeb2c6a` | `e490c44e8e6c5ff654a23e85cfeb2c6a` |
| CNN outputs | 0 differing lines | 0 differing lines |
| HG002 errors, SNP / indel (hap.py, GIAB v4.2.1) | 34,745 / 9,760 | 34,745 / 9,760 |

## Scored with nf-core pipelines

**nf-core/variantbenchmarking 1.6.1** (hap.py and rtgtools vcfeval against GIAB v4.2.1, HG002, chromosomes 1-22) gives the same counts as LuxiEdge's own scoring:

| Type | Truth | Found | Missed | False | Errors |
|---|---:|---:|---:|---:|---:|
| SNP | 3,365,127 | 3,337,450 | 27,677 | 7,068 | 34,745 |
| Indel | 525,469 | 519,503 | 5,966 | 3,794 | 9,760 |

**nf-core/raredisease 4.0.0** (precalled VCF entry, singleton, demo rank model plus ClinVar) ran end to end on the same VCF. Of the 100 top-ranked variants, 73 are real by GIAB, 1 is a false call in the GIAB confident regions, and 26 fall outside those regions. The same pipeline on the earlier November 21 build ranked 20 false calls into its top 100.

## Limits

- **Two GPU models** for the full current build. The calling step alone was checked on more (see [haplotastic-calling-step-cross-gpu-2026-12](../haplotastic-calling-step-cross-gpu-2026-12/README.md)).
- **One genome** (HG002) for this cross-machine byte check. The accuracy reflects about one week of tuning on one genome.
- **NVIDIA only**, both with AVX-512 host CPUs.
- The VCF needed header-only changes to enter nf-core/raredisease (full contig header, sample name) and multi-allelic splitting; it has no FORMAT/PL field.
- The raredisease rank model is a demo model, not a clinical one.
- No public Haplotastic package is in this repository.
