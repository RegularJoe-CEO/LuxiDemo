# Public evidence index

This index separates **current claims**, **working demonstrations**, and
**historical research**. Historical packs remain available because they explain
the development path and preserve both wins and losses.

## LuxiPhase initial test, July 20-21, 2026 (hypothesis, initial evidence)

[`luxiphase-initial-test-2026-07-20/`](luxiphase-initial-test-2026-07-20/) · one synthetic 8-GPU test of summed GPU board power; not a proven result, not real inference. Records behind Section 7 of the [whitepaper](../whitepaper/luxiedge-whitepaper.md). `python3 recompute.py` in that folder recomputes the headline figures (9.21x lower power variance, 693.6 W vs 228.6 W standard deviation, 4.69% lower throughput in a separate timing run).

## Inference, December 2026 (current)

### Qwen4-35B-A3B on the Luxi engine - 2026-12-12 to 2026-12-18

[`qwen4-35b-a3b-2026-12/`](qwen4-35b-a3b-2026-12/) · summary only: the per-run records, logs and scripts are in LuxiEdge's private engine repository; no binary for this model

- Same tokens and per-step logit fingerprints as the H100 reference on 7 single-GPU NVIDIA models, 2- and 4-GPU splits, a split across two data centers, an H100 to RTX 4090 to CPU handoff, 8 CPU models, one AMD Instinct MI350X, an RTX PRO 6000 and an L40S on Amazon Web Services, and a 262,144-token prompt
- Speed against vLLM normal and exact modes on the same pods; Luxi is slower than vLLM normal mode on typical serving loads
- Public page: https://luxiedge.com/proof#qwen4-35b-a3b

### Qwen4-35B-A3B first run on a fresh machine, per GPU type - 2026-12-18

[`qwen4-35b-a3b-first-run-cache-2026-12-18/`](qwen4-35b-a3b-first-run-cache-2026-12-18/) · summary only: the per-run records, logs and the compiled caches are in LuxiEdge's private engine repository; no binary for this model

- With a compiled GPU kernel cache for each GPU type, the first 250-problem GSM8K run in a new process took 21.2 to 37.6 s instead of 182.7 to 550.2 s on the B200, H100, RTX PRO 6000 and A100, and 105 to 113 s instead of 387 to 461 s on the 48 GB L40S, A40 and RTX A6000
- Same tokens as the reference and as the run that compiled from scratch on all 7 GPU models
- Public page: https://luxiedge.com/proof#qwen4-35b-a3b

## Haplotastic, December 2026

### Calling step, same VCF bytes across GPU models and clouds - 2026-12-09 and 2026-12-18

[`haplotastic-calling-step-cross-gpu-2026-12/`](haplotastic-calling-step-cross-gpu-2026-12/) · summary only: the per-machine logs, VCFs and build records are in LuxiEdge's private repositories; no Haplotastic package

- HG002 chromosome 20, 30x: the same final VCF (118,061 records, body md5 `0dfd53b3a1aeefa2361b70e1989a2bdf`) on six NVIDIA GPU models plus a MIG slice, Intel and AMD hosts, RunPod and Amazon Web Services
- The calling step only; the later filter and CNN steps were not rerun across GPU models
- Speed and accuracy against GATK: https://luxiedge.com/haplotastic

### Long-read Gate 2, same chr21 VCF bytes on an A100 GPU and on CPUs - 2026-12-25

[`haplotastic-longread-gate2-2026-12-25/`](haplotastic-longread-gate2-2026-12-25/) · summary only: the per-run logs, VCFs and build records are in LuxiEdge's private repositories; no Haplotastic package

- HG002 PacBio HiFi Revio 48x chromosome 21 (133,605 reads, 762,798 pair-HMM comparisons): the same VCF md5 `2c81a2197dec54830c86fbfd0f19aac3` from the Python reference, the Mac mini M2 Pro CPU (ARM), the Linux x86 CPU (AMD EPYC 7742), and one NVIDIA A100 SXM 80GB, across 4, 8, 16 and 32 threads
- Measured chr21 time: 7.6 to 8.7 s on the A100 at 16 threads; 19.9 s CPU-only on Linux x86 at 32 threads; 5,722 s for the Python reference on the Mac mini M2 Pro
- Whole-genome time was measured later the same day: see the next entry (the earlier projection from chr21 is superseded)
- Public page: https://luxiedge.com/haplotastic

### Long-read whole-genome calling, measured - 2026-12-25

[`haplotastic-longread-wholegenome-2026-12-25/`](haplotastic-longread-wholegenome-2026-12-25/) · summary only: the per-run logs and build records are in LuxiEdge's private repositories; no Haplotastic package

- HG002 against GRCh38, AMD EPYC 9335 server (13.6-CPU allocation), 14 threads, one NVIDIA RTX PRO 4500 Blackwell, median of 5 runs from an aligned, sorted BAM to the VCF
- PacBio HiFi Revio 48x: 20.5 s GPU-assisted, 38.4 s CPU only; Oxford Nanopore R10.4.1 one flow cell: 43.9 s and 89.4 s
- Same VCF bytes in all 286 timed runs on three pods; GPU-assisted decompression was faster on the tested server configurations and slower on the tested desktop configuration; CPU decompression remains the default; long-read accuracy not published
- Public page: https://luxiedge.com/haplotastic

### Long-read caller update - 2026-12-28

[`haplotastic-longread-caller-update-2026-12-28/`](haplotastic-longread-caller-update-2026-12-28/) · summary only; no Haplotastic package

- SNP genotypes chosen after phasing; sites with two different variant bases called; a truth-free batch check on every PacBio HiFi run (warns outside a 40% to 60% short share; flagged all three runs of a 2022 pre-release batch and none of the 2023 and 2024 runs)
- Same VCF across thread counts; Python reference = C++ engine; whole-genome HG002 VCFs identical on two AMD servers (with and without AVX-512) and with CPU or GPU decompression
- Speed on one shared server (AMD EPYC 7B13, 14 threads, median of five): PacBio HiFi 67.3 s against 55.7 s for the December 25 build (CPU decompression), Nanopore 97.0 s against 92.4 s; the December 25 server has not been re-measured; long-read accuracy not published
- Public page: https://luxiedge.com/haplotastic

## Inference, November 2026 (current)

Overview: [`../INFERENCE.md`](../INFERENCE.md) · scope: [`../TEST_SCOPE.md`](../TEST_SCOPE.md) · package: [`../downloads/luxi-replay-demo/`](../downloads/luxi-replay-demo/)

### R1 replay package 1.0.1 clean-install test - 2026-11-10

[`r1-replay-package-1.0.1-2026-11-10/`](r1-replay-package-1.0.1-2026-11-10/) · complete for this test: every replay record, comparison and log is retained (per-install private keys and the downloaded model files are not)

- Package `luxi-replay-demo-1.0.1-linux-x86_64.tar.gz`, sha256 `c2114aa7…b3`, build `9f7931d9…6694`: the same engine files as 1.0.0 (54 identical files, 5 changed, 1 added, all listed)
- 32-token replay: identical to the signed November 9 H100 NVL short record (recovered November 10, shipped in the package) on RTX A6000, its host CPU Intel Xeon Gold 6342 and a sandbox x86_64 CPU; the 1.0.0 records and the nine November 9 host-CPU records also compare identical
- Full suite on RTX A6000: 136/136 answers and 546,114 tokens identical to the signed November 9 H100 NVL records (662.7 s at 32 slots, 0.362 GPU-board J per token)
- Offline verify, wrong-key rejection and every tested tamper edit rejected on both machines; an altered November 9 reference makes the demo report NO MATCH (exit 1)
- Known issue (noted November 10, after release): the `inspect` outputs in this folder (`rtxa6000/inspect_gpu.json`, `sandbox-cpu/inspect_cpu.json`) include `fixtures.tiny.nov09_reference.note`, which still says only the first 16 hex digits of the November 9 record were recovered. That sentence comes from `fixtures/tiny/fixture.json`, which 1.0.1 ships unchanged from 1.0.0, and it is out of date: the full record ships in the package, and this folder's demo summaries show it was checked in full (`nov09_reference_signature_verified` and `matches_nov09_reference` are both `true`). No check reads the note. The folder itself is unchanged; see [Known issue in 1.0.1](../downloads/luxi-replay-demo/README.md#known-issue-in-101)

### R1 replay package 1.0.0 clean-install test - 2026-11-10

[`r1-replay-package-2026-11-10/`](r1-replay-package-2026-11-10/) · complete for this test: every replay record, comparison and log is retained (per-install private keys and the downloaded model files are not)

- Package `luxi-replay-demo-1.0.0-linux-x86_64.tar.gz`, sha256 `b1f6cf0b…39c9`, build `9f7931d9…6694` (a new build identity, not the November 9 binaries)
- 32-token replay: identical records on RTX 5090, A40, AMD EPYC 7543, Intel Xeon Gold 6342 and a sandbox x86_64 CPU (all 10 cross-machine pairs); at the time of this test only the first 16 hex digits of the November 9 H100 NVL short replay's step root were available, and the root matched them; the full record, recovered later that day, matches these records (see the 1.0.1 test)
- Full suite: 136/136 answers and 546,114 tokens identical to the signed November 9 H100 NVL records on RTX 5090 and A40, and identical to each other job by job
- Offline verify, wrong-key rejection and rejection of every tested tamper edit on all three machines

### DeepSeek-R1-Distill-Qwen-7B GPU swap test - 2026-11-09

[`r1-distill-7b-gpu-swap-2026-11-09/`](r1-distill-7b-gpu-swap-2026-11-09/) · partial: see its Completeness section

- Nine GPU types each matched 136/136 sampled answers and 546,114 generated tokens against the signed H100 NVL reference, plus a separate 92/92 Qwen gate; 17 problems x 8 samples, not 136 distinct questions
- Seven CPU models each matched 2/2 small Qwen checks and the short signed R1 replay capped at 32 tokens; they did not run the full GPU workload
- vLLM 0.32 normal was faster and cheaper per token wherever the tested int8 configuration ran
- Includes every per-GPU comparison, gate, CPU-check and soak file, the 17 signed H100 NVL records, the public key and an offline verifier. Since November 10 it also has the per-GPU signed records in [`records/`](r1-distill-7b-gpu-swap-2026-11-09/records/) (282 records, recovered unchanged; all verify with the benchmark key and each GPU re-compares 136/136 with the offline verifier). Still not public: vLLM output rows, run logs, full run summaries and the test kit

## Luxi Book - Quant receipt (public try)

Not a thr/J pack. Closed binaries + measured SHA-256 on one example book:

| Field | Value |
|-------|--------|
| Workload | `example_book.csv` · European BS / Black-76 · five Greeks |
| Output vector hash (v0.3.0) | `3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b` |
| ATM_CALL (v0.3.0) | `10.4505835721855647` |
| Boxes (current, v0.3.0) | AMD EPYC (Zen 4) Linux VM · Apple M1 Pro, CPU ([`../downloads/luxibook/evidence/v0.3.0-cpu-2026-12-09/`](../downloads/luxibook/evidence/v0.3.0-cpu-2026-12-09/)); H200 · H100 · A100 · RTX A6000 · RTX 4090 · L4 · RTX 5090 · RTX PRO 6000, CPU and GPU mode ([`../downloads/luxibook/evidence/v0.3.0-gpu-2026-12-10/`](../downloads/luxibook/evidence/v0.3.0-gpu-2026-12-10/)) |
| Boxes (v0.2.1, old math, hash `4a21b1e7…`) | H200 · H100 · A100 · RTX 5090 · RTX 4090, each on the CPU and CUDA pricing paths: 20 signed receipts across two books ([`../downloads/luxibook/evidence/v0.2.1-phi-fix-matrix/`](../downloads/luxibook/evidence/v0.2.1-phi-fix-matrix/)) |
| Boxes (historical, pre-fix) | Mac Mini CPU · RunPod x86 CPU · A100 · H100 · H200 (two GPU runs each), 2026-08-15 |
| Binaries | [`../downloads/luxibook/`](../downloads/luxibook/) |
| Date | 2026-12-09 (v0.3.0, CPU); 2026-12-10 (v0.3.0, GPU); 2026-08-16 (v0.2.1 matrix) |

**Non-claim:** this book / these boxes / this kernel - not universal CPU↔GPU.

Tables: [`../RESULTS.md`](../RESULTS.md) · how to run: [`../DEMOS.md`](../DEMOS.md)

## Historical transformer measurements (September 2026)

Qwen2-7B-Instruct and earlier engine builds. These speed, energy and determinism results do not transfer to the November v27 build or the replay package. Overview: [`../INFERENCE.md`](../INFERENCE.md#historical-qwen2-7b-on-h100-september-2026) · scope: [`../TEST_SCOPE.md`](../TEST_SCOPE.md)

### Qwen2-7B vs vLLM 0.25.1 on H100 - 2026-09-25/26

[`h100-qwen2-7b-vs-vllm-0.25.1-2026-09-25/`](h100-qwen2-7b-vs-vllm-0.25.1-2026-09-25/) · tables and method: [`../BENCHMARKS.md`](../BENCHMARKS.md)

- Long prompts (2k to 32k tokens): 3–7% faster than vLLM 0.25.1
- Token generation: matches vLLM's speed
- vs vLLM batch-invariant mode: faster on every test
- Bit-identical output across every batch size tested (1, 16 and 64 when generating; 1 against 16, 4 and 2 on long prompts)
- Includes per-run rows, gate rows and Hugging Face comparisons

### Qwen2-7B vs SGLang 0.5.19 on H100 - 2026-09-26

[`h100-qwen2-7b-vs-sglang-0.5.19-2026-09-26/`](h100-qwen2-7b-vs-sglang-0.5.19-2026-09-26/) · tables and method: [`../BENCHMARKS.md`](../BENCHMARKS.md)

- Different H100 pod from the vLLM pack; do not mix absolute numbers across the two packs
- vs SGLang deterministic mode (fp16 and bf16): faster on every test; 2k to 32k prompts 1.18–1.24× faster, generation 1.21–2.86× faster
- vs normal SGLang: 2k to 32k prompts 1.3–4.6% faster; generation about equal speed
- Includes per-run rows, gate results and setup logs

### Qwen2-7B output drift under batching and live traffic on H100 - 2026-09-26

[`h100-qwen2-7b-drift-demo-2026-09-26/`](h100-qwen2-7b-drift-demo-2026-09-26/) · summary: [`../INFERENCE.md#drift-demo`](../INFERENCE.md#drift-demo)

- Each prompt's output under batch load compared with the same engine's output alone: 20 prompts, 256 greedy tokens, fp16
- Luxi: 80 of 80 batch conditions identical in tokens and logprobs (batch conditions only; the long prompt from a fresh-process re-run)
- Normal vLLM 0.25.1 changed the visible answer in 12 of 140 conditions and normal SGLang 0.5.19 in 11 of 140; their deterministic modes stayed identical in 140 of 140
- Includes an open Luxi fault seen in one long-running process, with its raw records
- Includes the method sheet, per-prompt table, scripts, prompts and summary files

## Prior third-party-operated transformer measurement

### Version 99 matched prefill, 2026-07-23 (TESTfort)

[`h100-qwen2-7b-v99-matched-prefill-2026-07-23/`](h100-qwen2-7b-v99-matched-prefill-2026-07-23/)

- Earlier stack: thr trailed vLLM; modest board-energy edge; det + soak held
- Kept as independent lineage - **not** the current thr claim
- Covers the earlier Version 99 build only; it does not cover the 2026-09 vLLM or SGLang results or the drift demo

Formal signed narrative: pending.

## Independently evaluated numerical engine

TestFort’s December 2025 report covers a defined deterministic numerical
workload (not Luxi Book, not inference thr/J):

The previous public URL `https://luxiedge.com/luxiedge-validation-report.pdf` returned HTTP 404 on 2026-10-11. The measured figures remain the December 2025 row in [`RESULTS.md`](../RESULTS.md).

This evidence belongs to LuxiQuant numerical execution and is separate from
transformer inference and from the option book.

## Current correctness status

| Surface | Public status |
|---|---|
| R1 replay package 1.0.1 | Public closed binary (1.0.0, same engine files, still available); RTX A6000 (1.0.1), RTX 5090 and A40 (1.0.0) and three CPUs tested on 2026-11-10, raw outputs retained |
| R1 GPU swap test, 2026-11-09 | Per-GPU comparison files, the signed H100 NVL reference and the per-GPU signed records (recovered 2026-11-10) public; vLLM output rows, run logs and the test kit private |
| Luxi Book example receipt | Measured on listed boxes; public binaries |
| Faithful Qwen2-7B CUDA (historical) | Website reported a limited acceptance result; raw public pack still required |
| Llama 3.1 resident inference | Internal correctness milestone; no public performance/energy claim |

## Historical H100 research

| Pack | Original purpose |
|---|---|
| [`h100-7b-class-TRADE`](h100-7b-class-TRADE/) | Full 28-layer 7B-class TRADE sustain ladder |
| [`h100-stack12-TRADE-cuda`](h100-stack12-TRADE-cuda/) | Device-resident 12-layer stack energy |
| [`h100-stack12-H2H`](h100-stack12-H2H/) | Same-shape TRADE versus PyTorch/Flash, including the Luxi loss |
| [`h100-WNSM-free-ride`](h100-WNSM-free-ride/) | WNSM payload/free-ride behavior under load |
| [`h100-LONGCTX-scaling`](h100-LONGCTX-scaling/) | O(N) versus dense O(N²) memory scaling |
| [`h100-BASELINE-vs-geo`](h100-BASELINE-vs-geo/) | Single-layer baseline and geodesic wedges |
| [`h100-serve-sustain-2026-07-11`](h100-serve-sustain-2026-07-11/) | Continuous-batch sustain context; CPU-bound serve path on H100 host |
| [`version-100-h100-gtm`](version-100-h100-gtm/) | Late-July 2026 short-prompt (S=128) B16/B32 multi-run raw files |
| [`prefill_freeze_matched_20260807T210749Z`](prefill_freeze_matched_20260807T210749Z/) | August 2026 short-prompt (S=128) B16/B32 multi-run raw files |
| [`prefill_accel_lock_20260807T233111Z`](prefill_accel_lock_20260807T233111Z/) | August 2026 short-prompt (S=128) recipe and batch sweep raw files |

These packs have not been deleted or reinterpreted. Their numbers remain tied
to their original model/shape, code, comparator, and measurement method.

See also [`../HISTORICAL_BENCHMARKS.md`](../HISTORICAL_BENCHMARKS.md).

## Reading rule

For every result, identify:

1. hardware,
2. model or mathematical workload,
3. accepted work unit,
4. precision and backend,
5. timing window,
6. energy boundary,
7. validation status.

Do not combine throughput from one pack with power from another.
Do not treat Book receipts as thr/J evidence, or thr/J packs as option pricing.
