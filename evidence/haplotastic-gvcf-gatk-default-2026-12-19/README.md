# Haplotastic gVCFs pass GATK joint calling at GATK's default threshold (December 19, 2026)

Speed first: Haplotastic calls a 30x whole genome in 40 min 2 s for $0.48 on one RunPod RTX PRO 4500 Blackwell pod, with the same bytes on every rerun and across GPU models ([luxiedge.com/haplotastic](https://luxiedge.com/haplotastic)). These are internal measurements, not independent validation. Run logs and VCFs are kept in LuxiEdge's private repositories.

This follows the first joint-calling gate in `evidence/haplotastic-nfcore-audit-gvcf-2026-12-19/`, which passed only with GATK's call-confidence threshold set to 0. Haplotastic's quality scores are now on GATK's scale, and the same trio passes at GATK's default threshold (30). The calls themselves are unchanged.

## What changed

The gVCF step now gives each call a GATK-scale genotype quality and genotype likelihoods (FORMAT/GQ and FORMAT/PL). The scale comes from measured error rates on training chromosomes, all scored against GIAB v4.2.1: Haplotastic's calls on chromosomes 1-19, 21 and 22, and GATK HaplotypeCaller's own calls on chromosomes 21 and 22 of the same samples. Each Haplotastic call gets the score at which GATK's own calls are wrong at the same measured rate. For calls with two different alternate alleles, each allele is scored on its own, because GATK drops an allele whose own quality is under 30. Chromosome 20, the test chromosome, was not used to fit anything.

Checked record by record against the earlier gVCFs: positions, alleles, genotypes, QUAL, filters, depth and allele depths are identical; only GQ and PL changed. All three gVCFs pass GATK ValidateVariants in gVCF mode.

## Result: GIAB Ashkenazi trio, chromosome 20, 30x, GATK 4.6.2.0 at its default threshold

Errors are missed calls plus false calls against GIAB v4.2.1 (hap.py, chromosome 20). Lower is better.

| Sample | SNP single | SNP joint | Indel single | Indel joint | Indel joint before this change |
|---|---:|---:|---:|---:|---:|
| HG002 | 1,370 | 1,370 | 313 | 311 | 4,531 |
| HG003 | 1,308 | 1,307 | 372 | 369 | 4,848 |
| HG004 | 1,284 | 1,284 | 298 | 295 | 5,079 |

"Single" is each sample called on its own. "Joint" is GenomicsDBImport then GenotypeGVCFs on all three gVCFs with default settings. F1 is within 0.00013 of single-sample for every sample and variant type (the gate was 0.001). At the default threshold the joint call set keeps all 161,074 records, the same as with the threshold set to 0.

Family check (bcftools +mendelian2, HG002 as the child of HG003 and HG004, chromosome 20): the joint calls have 7,273 Mendelian errors; the single-sample calls merged with an uncalled genotype read as reference have 7,331. Joint calling adds no Mendelian errors.

## Limits

- One chromosome, three related GIAB samples, on an earlier build (November 21, 2026; the current build has been run on HG002 only). Whole genome and the current build are not yet tested.
- The score scale was fitted on the same three GIAB samples, on other chromosomes. It changes scores only and adds no new evidence. Other samples, coverages or sequencers may need a refit.
- The gVCF is still built after calling from the calls plus read depth, not written by the caller itself.
- Accuracy reflects about one week of tuning on one genome.
- No public Haplotastic package is in this repository.
