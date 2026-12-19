# Haplotastic in nf-core: drop-in VCF, an audit trail for clinical labs, and a first joint-calling gate (December 19, 2026)

Speed first: Haplotastic calls a 30x whole genome in 40 min 2 s for $0.48 on one RunPod RTX PRO 4500 Blackwell pod, with the same bytes on every rerun and across GPU models ([luxiedge.com/haplotastic](https://luxiedge.com/haplotastic)). This folder covers three steps that make that output easier to use in standard nf-core pipelines. These are internal measurements, not independent validation. Run logs and VCFs are kept in LuxiEdge's private repositories.

## 1. A VCF that nf-core pipelines take with no hand fixes

A new post-processing step runs after the caller; the caller is unchanged. It writes one contig header line per reference sequence, names the sample HG002, splits multi-allelic records with a per-allele AF, keeps the caller's own allele fraction as INFO/HAF, and adds genotype likelihoods (FORMAT/PL) so `bcftools roh` runs without extra options.

| Check on the HG002 whole-genome VCF (4,700,086 records) | Result |
|---|---|
| Calls (CHROM, POS, REF, ALT, QUAL, FILTER, GT, GQ, DP, AD), field by field | identical |
| Errors against GIAB v4.2.1 (nf-core/variantbenchmarking 1.6.1) | 34,745 SNP and 9,760 indel, same as before |
| `bcftools roh` without `-G` | runs (it failed on the original) |
| File md5 before / after | `1013fa4f3cc9dceaab36e3ea18d973f5` / `1a5c9cb117bb56e64d6b5a8bdd50931c` |

## 2. An audit trail around the rare-disease demo (nf-core/provenancereport 1.0.1)

The nf-core/raredisease 4.0.0 run on the Haplotastic HG002 VCF was wrapped with nf-core/provenancereport. The report lists 16 files with their md5s: the caller VCF, the VCF the pipeline read, the format-fixed VCF, the ranked output, the run command, the config, the sample sheet, the rank model and the pipeline's software versions. It also includes the GIAB check of the top-ranked variants and the proof that the format step changed no call. All 4 VCF checksums match the values recorded when the files were made. It ships with an RO-Crate record linking files, steps and parameters, and a slot for the lab director's sign-off file.

What a clinical lab gets: one document that shows exactly which inputs, software versions and settings produced a result. With a deterministic caller, anyone can rerun the same inputs and check that they get the same bytes.

## 3. Joint calling across a family: first gate passed on one chromosome

Joint calling turns each sample's gVCF into a cohort call set (GATK GenomicsDBImport, then GenotypeGVCFs). A new step builds a GATK-style gVCF from the Haplotastic calls plus read depth. On the GIAB Ashkenazi trio (HG002, HG003, HG004), chromosome 20, 30x, the gVCFs pass GATK's gVCF validation and run through GenomicsDBImport and GenotypeGVCFs (GATK 4.6.2.0).

Errors against GIAB v4.2.1 (hap.py, chromosome 20), single-sample calls vs the same calls after joint genotyping:

| Sample | SNP single | SNP joint | Indel single | Indel joint |
|---|---:|---:|---:|---:|
| HG002 | 1,370 | 1,370 | 313 | 311 |
| HG003 | 1,308 | 1,307 | 372 | 369 |
| HG004 | 1,284 | 1,284 | 298 | 295 |

Joint genotyping keeps the per-sample accuracy (F1 within 0.001 of single-sample for every sample and type) and fills in the family genotypes: sites with a missing genotype across the trio drop from 93,468 to 916.

## Limits

- Joint calling used GATK's call-confidence threshold set to 0. At GATK's default (30), about 4,500 to 5,100 indels per sample fall below the cut because Haplotastic's quality scores are not on GATK's scale. Calibrating them is the next step.
- The joint-calling gate is one chromosome, on an earlier build (November 21, 2026; the current build has been run on HG002 only). Whole genome and the current build are not yet tested.
- The gVCF is built after calling from the calls plus read depth, not written by the caller itself.
- Accuracy reflects about one week of tuning on one genome.
- No public Haplotastic package is in this repository.
