# Dorado-only results for issue 1639

This file replaces the "REPORT.md, Line H" citation in
`proofs/dorado-drift/DORADO_DRIFT.md`. It reports stock Oxford Nanopore
Dorado runs only. It contains no LuxiEdge engine settings, build flags,
profiles, or output hashes.

All figures below were recomputed on 29 November 2026 from existing output
files. No new GPU runs were performed.

## Software, models, and hardware

- Dorado 2.1.2 (linux-x64), installed from
  `https://cdn.oxfordnanoportal.com/software/analysis/dorado-2.1.2-linux-x64.tar.gz`.
- Models: `dna_r10.4.1_e8.2_400bps_fast@v5.0.0` and
  `dna_r10.4.1_e8.2_400bps_hac@v5.0.0`.
- Command for the batch matrix and the 12-run A100 series:
  `dorado basecaller --device cuda:0 -b <N> --emit-fastq <model> sub40.pod5`
  with `-b 0` for Dorado's automatic batch size.
- GPUs and drivers, as recorded in the run files:
  - NVIDIA A100-SXM4-80GB, driver 595.91.07
  - NVIDIA H100 80GB HBM3, driver 595.91.07
- Input: `sub40.pod5`, 40 reads. See "Input reads" below for the public
  source and the 40 read IDs.

When automatic batch size was used, Dorado logged that it could not find
a saved batch-size benchmark and then calculated an optimized batch size
for that GPU and model.

## Input reads

The 40 reads are a subset of Oxford Nanopore's public plasmid validation
dataset `plasmid_2025.04`, which is part of the Oxford Nanopore
Technologies Benchmark Datasets (ont-open-data).

- Dataset page: https://epi2me.nanoporetech.com/plasmid_2025.04/
- AWS registry (license statement): https://registry.opendata.aws/ont-open-data/
- Browse: https://42basepairs.com/browse/s3/ont-open-data/plasmid_2025.04
- Raw POD5 prefix:
  `s3://ont-open-data/plasmid_2025.04/raw/FBC24981_rep2/pod5/`
- Object names in that prefix begin with `FBC24981_f1e239a2_ce156b78_`.
- License: Creative Commons Attribution-NonCommercial 4.0 International
  (CC BY-NC 4.0)
- License deed: https://creativecommons.org/licenses/by-nc/4.0/
- Legal code: https://creativecommons.org/licenses/by-nc/4.0/legalcode

Every one of the 40 Dorado FASTQ records from the A100 fast series has
`PU:Z:FBC24981` and a read-group run ID of
`f1e239a2-1f01-435e-984d-a99e164e2bc5`. Those two values match the
public flow-cell folder and the `FBC24981_f1e239a2_...` object names.
The sequencing start tag on those records is
`DT:Z:2025-03-14T11:36:17.266000+00:00`. The 40 read IDs are in
`read-ids-40.txt` in this folder, and are listed at the end of this
file.

`sub40.pod5` itself is a 40-read extract. It is not in the public
LuxiDemo repo. Because `plasmid_2025.04` is published under CC BY-NC 4.0,
this file does not redistribute the POD5. The reads can be rebuilt from
the public bucket, for example:

```bash
aws s3 sync --no-sign-request \
  s3://ont-open-data/plasmid_2025.04/raw/FBC24981_rep2/pod5/ FBC24981_rep2/
pod5 filter FBC24981_rep2/*.pod5 --output sub40.pod5 --ids read-ids-40.txt
```

That reconstruction command was not run for this draft. The 40 IDs were
taken from existing Dorado FASTQ outputs, not re-extracted from the
public S3 objects.

The 40 reads are low quality. The median `qs:f` value in the A100
fast-model FASTQ headers is 4.70 (minimum 2.73, maximum 13.00; 23 of 40
are below 5).

## How hashes were compared

Two checks were used, both from existing files:

1. File-level md5 after sorting FASTQ records by read ID, keeping each
   record's original header, sequence, and quality lines. This is the
   check suggested in Dorado issue 1639.
2. Per-read SHA-256 of the sequence and of the quality string, compared
   by read ID. Those hashes are in `dorado-results.csv`.

Unsorted file md5 values are also reported, because those were the
figures originally cited.

## A100, fast model, 12 runs at batch 512 and 864

Source: 12 stock Dorado FASTQ files written on 25 October 2026
(series started 8:39 AM CDT / 13:39 UTC). Six runs at `-b 512` and six
at `-b 864`, all on the same NVIDIA A100-SXM4-80GB. These are the runs
behind the original "different on all 12 runs" file-md5 statement.

Each of the 12 unsorted FASTQ files has a different md5, and each run
wrote the 40 reads in a different order (12 distinct permutations).

After sorting records by read ID, all 12 files have the same md5:
`aaf14336084e4a194be7698064d53f8e`. That single sorted md5 covers both
batch 512 and batch 864. All 40 reads have identical sequence and
identical quality scores on all 12 runs.

| Run file | Batch | Unsorted file md5 | Sorted-by-ID file md5 |
|---|---|---|---|
| d_b512_k1.fq | 512 | 6ee747f4c61d9bc2176693e812b94621 | aaf14336084e4a194be7698064d53f8e |
| d_b512_k2.fq | 512 | f2355db6584e75361a31eec9abef0ace | aaf14336084e4a194be7698064d53f8e |
| d_b512_k3.fq | 512 | e152bf2d3ae01341bd010128f0fb55e3 | aaf14336084e4a194be7698064d53f8e |
| d_b512_w1.fq | 512 | 36fb1f665dbd6fadb7161ce128ed562a | aaf14336084e4a194be7698064d53f8e |
| d_b512_w2.fq | 512 | dd7a569ecb3a3b66e5b543d569ed11ed | aaf14336084e4a194be7698064d53f8e |
| d_b512_w3.fq | 512 | 9e3fe34cba477a6039f071ab300e28cd | aaf14336084e4a194be7698064d53f8e |
| d_b864_k1.fq | 864 | c8a7e30258aa5090de95ed9c6eb1ced4 | aaf14336084e4a194be7698064d53f8e |
| d_b864_k2.fq | 864 | 0a5ee89765133c52e565ee372f8e2011 | aaf14336084e4a194be7698064d53f8e |
| d_b864_k3.fq | 864 | 1a6297b744ac78b94c191cc26a0ee3a1 | aaf14336084e4a194be7698064d53f8e |
| d_b864_w1.fq | 864 | a03bbbbd65609b37b9e996b2c59a343d | aaf14336084e4a194be7698064d53f8e |
| d_b864_w2.fq | 864 | b0afdecea3029a924761c50befa762ee | aaf14336084e4a194be7698064d53f8e |
| d_b864_w3.fq | 864 | b58553040873a8cbab19996cef1ca4ba | aaf14336084e4a194be7698064d53f8e |

The per-read sequence and quality hashes from this series also match
the A100 fast-model batch-matrix outputs at auto, 256, 512, and 1024
from the previous day (24 October 2026, 10:06 AM CDT).

## Same GPU, same batch size: repeats still match after sorting

On existing repeats, stock Dorado produced the same per-read sequences
and quality scores:

- A100 fast, auto batch, two runs: 40 of 40 identical.
- A100 hac, auto batch, two runs: 41 of 41 identical.
- H100 fast, auto batch, two runs: 40 of 40 identical.
- H100 hac, auto batch, two runs: 41 of 41 identical.
- A100 fast, batch 512, six runs, and batch 864, six runs: 40 of 40
  identical, including across those two batch sizes, as in the table
  above.

## Batch size, compared by read ID

These comparisons use the 24 October 2026 batch matrix (`-b 0`, 64, 256,
512, and 1024). Auto was run twice. Counts are of reads with an
identical sequence after matching by read ID. Edit distances were
recomputed with edlib from the same existing outputs.

### A100, fast model (40 output reads)

Auto, 256, 512, and 1024 all match one another (40 of 40). Batch 64
differs from auto: 0 of 40 sequences identical, 26,052 edits in 561,279
bases (4.64%). Batch 64 also differs from 256, 512, and 1024 in the
same way, because those three match auto.

### A100, hac model (41 output reads)

The two auto runs match each other (41 of 41). Batches 64, 256, 512,
and 1024 all match one another (41 of 41). Auto differs from those
fixed batches: 1 of 41 sequences identical, 0 of 41 with both sequence
and quality identical, 16,398 edits in 356,818 bases (4.60%).

On hac, both on the A100 and on the H100, Dorado wrote 41 output
records from the 40 input reads. Input read
`83bd65bb-f54a-4410-bd6e-0d2084d97edc` is absent from the hac output,
and two additional IDs appear:
`52c1a8ec-8d0d-4833-b8f1-ae904a2f31e4` and
`952c9055-9c11-4399-bffd-eb1e322f30d4`. The Dorado log still reports
"Simplex reads basecalled: 40".

### H100, fast and hac

On the H100, auto, 64, 256, 512, and 1024 all match by read ID, for
both models (fast: 40 of 40; hac: 41 of 41). Unsorted FASTQ md5 values
still differ across those files. After sorting by read ID, the H100
fast files share md5 `1d340d6320f63f0ce8f9d6bf2dc3482a`, and the H100
hac files share md5 `4759248f94b2d566cb1d38719d515135`.

One FASTQ was kept per H100 batch size. The two H100 auto-batch repeats
exist as per-read hash files and match; only one auto FASTQ was kept.

## A100 versus H100 (secondary)

These runs used different GPU architectures. Oxford Nanopore has
already noted that identical results are not guaranteed across
architectures. The numbers are included because they were part of the
original public write-up, and they were recomputed from the existing
files.

Standard command (`--emit-fastq`, automatic batch size):

- Fast: 0 of 40 sequences identical, 31,433 edits in 561,279 bases
  (5.60%), using the A100 lengths as the base count.
- Hac: 1 of 41 sequences identical, 16,455 edits in 356,818 bases
  (4.61%), using the A100 lengths as the base count.

A later pair of runs used
`--no-trim --disable-read-splitting --emit-sam --emit-moves` (still
stock Dorado, automatic batch size). Those are the files behind the
original "5.63% / 4.60%" A100 versus H100 figures:

- Fast: 0 of 40 sequences identical, 31,453 edits. If the A100 lengths
  are summed the base count is 562,989 (5.59%). The original write-up
  reported 31,453 / 558,443 (5.63%), which is the same edit count with
  the other side's lengths as the denominator.
- Hac: 0 of 40 sequences identical, 16,480 edits in 358,631 bases
  (4.60%) when the A100 lengths are summed.

No new runs were done to investigate the A100 batch-64 or A100 hac
auto-versus-fixed differences, or the A100 versus H100 differences.

## Per-read hashes

See `dorado-results.csv` in this folder. Each column is a SHA-256 of the
basecalled sequence or of the quality string for one condition, plus
the sequence length. Conditions included: A100 fast auto, A100 fast
batch 64, A100 hac auto, A100 hac batch 64, H100 fast auto, and H100
hac auto. The A100 hac batch 64 column also stands for A100 hac 256,
512, and 1024, which matched it. Rows cover the 40 input IDs and the
two extra hac split IDs (42 rows).

## The 40 read IDs

Sorted alphabetically:

```
08687a8d-d59a-4447-842c-5ae30d0c9500
1b903da7-cbdb-42e7-a4e2-6da271a74612
1d72cdba-40b9-4aa4-a780-40910581fcda
25d6f34e-6203-449a-a8be-b50eda2843e8
2f9a514e-27eb-4db6-bd61-8efe315210ef
3a572e74-eed5-419e-9a97-5f48c6d7a8e4
42e0429f-d6b2-442b-a8cd-0225481b88e2
47d21c4b-2ce2-403a-9c31-6980d004ebb3
547da66b-7933-4baa-b011-af0c0be1ce6a
56a66fac-b12e-459b-871f-fde0c517ef18
59e3170f-8811-484e-a3ab-b97d4d2dc8d3
5bcfabb2-6f94-4c7d-94eb-5eb003549b70
65370e26-5e26-431b-bbad-8edfd13d67ab
6a275a67-c9ed-414c-b372-2d03be8d8327
74d367d1-2050-4165-aa23-c88190a8c5c4
78a4dd7b-017c-4156-a17d-6ed94536faf4
83bd65bb-f54a-4410-bd6e-0d2084d97edc
84da6e76-b27c-41a4-8c93-f9e130dc0564
895e0237-d2fc-4568-bfff-011edf9ae7b5
9ff77b4e-13a7-4529-891c-40aab6749a77
ae332f1c-cf49-4399-8c67-eca2a6ac0677
b087f681-2133-4b30-b372-d0d52ef2c50f
b137c5d2-48f8-4602-9aac-35fbf84b0371
b17cff22-730d-4042-bf5d-0057faed876a
bb84c628-ed89-46ce-b0aa-d493f71f3d5c
bc5da505-5550-49b3-ba2c-0e45cc29a36e
be034374-1f0e-4db6-8c51-be67e4d66dbc
c65a0529-d856-4225-a85f-413bbe971e15
cd0d7453-3398-4cf2-9096-360763f46168
d9863949-f023-44b5-8b14-cc60c55d9d15
d9d0e8b9-db0d-4d99-8880-72861c564534
db023cd8-7bef-4648-aaf4-3de6a2b3dbe4
df31a6ce-7a10-4dfa-a5a5-0e2256109980
df337280-7387-43fa-8563-002ded67dfcb
eb791859-e635-4503-a61e-ef5a1a09f949
ebe4433c-78cb-4eab-a7ab-a17df98292aa
f1807e3d-5558-4aee-a145-09dd33cf6294
f1f6f1e4-24ca-4bfa-878c-d3cc42548f1e
face0731-d0be-4fb9-9921-ccde819e0e7f
fe8c0e97-dd91-4437-b5fe-0c8277e21cc7
```
