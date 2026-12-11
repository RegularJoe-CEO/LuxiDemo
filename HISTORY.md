# Luxi public evidence history

The older Luxi evidence is important. It records what was tried, what worked,
what failed, and which mechanisms led to the current engine. Historical does
not mean worthless; it means the result belongs to its original configuration
and should not be mistaken for the current headline.

## Timeline

### December 2025: deterministic numerical engine

TestFort independently evaluated a defined LuxiEdge numerical workload on an
NVIDIA H100. The report records repeated CPU/GPU receipt agreement, a sustained
load test, throughput, latency, and power for that workload.

This is the foundation now described as **LuxiQuant numerical** (REST /
operators / microbench). It is separate from transformer-inference measurements
and from the later **Luxi Book** option-pricing path.

### June 2026: attention and receipt mechanisms

Public demonstrations and research artifacts covered Waller/ATE behavior,
WNSM receipts, long-context mechanisms, and early H100/H200 shapes.

### July 11, 2026: public H100 research packs

The repository published:

- full 7B-class TRADE sustain measurements
- 12-layer device-resident energy
- a same-shape PyTorch/Flash comparison that Luxi lost
- WNSM free-ride evidence
- long-context memory scaling
- baseline/geodesic wedges
- continuous-batch sustain context

Those packs remain public without rewriting their raw results.

### July 21 to 22, 2026: packing and runtime breakthrough

The private engine reduced attention launches, integrated a pinned Flash
backend, and improved multi-sequence packing under local testing. These engineering records explain the step change
between the July 11 historical pack and Version 99.

### July 23, 2026: Version 99 technician-operated measurement

A TESTfort technician ran the frozen matched-prefill protocol on one H100.
LuxiEdge measured:

- 28,374.7 prefill positions/s
- 80.60% of default-vLLM throughput
- 91.78% of batch-invariant-vLLM throughput

The current public pack preserves the technician attestation, per-run table,
arithmetic audit, anomaly log, and selected receipts. The signed narrative is
still pending.

### Late July 2026: version-100 serve demo

Short-prompt (S=128) B16/B32 multi-run campaign on the TRADE energy path, with
raw files under `evidence/version-100-h100-gtm/`. The version-100 serve demo
binary (OpenAI-shaped API, toy generate path) was published in this period.

### Early August 2026: short-prompt prefill sweeps

- S=128 recipe and batch sweep
  (`evidence/prefill_accel_lock_20260807T233111Z/`)
- S=128 B16/B32 multi-run
  (`evidence/prefill_freeze_matched_20260807T210749Z/`)

Raw files are retained in both folders. Index:
[`HISTORICAL_BENCHMARKS.md`](HISTORICAL_BENCHMARKS.md).

### Mid August 2026: Luxi Book public Quant surface

Closed `luxi-book` binaries published under [`downloads/luxibook/`](downloads/luxibook/)
(marketing HTML for luxiedge.com stays on Replit, not in this repo):

- CSV European Black-Scholes / Black-76 + five Greeks + output-vector SHA-256
- macOS ARM64 CPU, Linux x86_64 CPU, Linux x86_64 CUDA
- Measured **output hash** on `example_book.csv`:
  `4a21b1e708fa5c694bf48237df5e5bd3b94599e6273d07986283c6c6b8e3c97a`
  (2026-08-15 multi-box matrix including A100/H100/H200; 2026-08-16 v0.2.0
  reconfirmed Mini + Linux CPU with Ed25519 `lxq2_` seals)

Public site order: **Book (sale) → LuxiRisk freebie → inference demoted**.
LuxiRisk v0.2 remains the free retail/crypto CLI with `lxr1_` receipts - not
the option book.

> **Note (2026-10-12):** Positioning corrected. LuxiQuant Risk State Engine
> (Risk Runtime v0.4.0) is the paid, evaluation-only LuxiQuant product; Luxi Book
> is the free public demonstration; LuxiRisk v0.2 is a free legacy demo calculator.

### September 25 to 26, 2026: Qwen2-7B vs vLLM 0.25.1 and SGLang 0.5.19 on H100

Prefill (2k to 32k-token prompts) and decode measured against vLLM 0.25.1
default and batch-invariant modes on one H100 SXM, with engines alternated in
matched blocks and 6 runs per cell. Tables, method, determinism
and disclosure: [`BENCHMARKS.md`](BENCHMARKS.md).

On September 26 the same tests ran against SGLang 0.5.19 deterministic and
normal modes on a separate H100 pod, and a drift demo compared each engine's
output under batch load with its output alone
([`INFERENCE.md`](INFERENCE.md#drift-demo)).

The opening page used to carry this summary, which still lives in
[`BENCHMARKS.md`](BENCHMARKS.md) and in the evidence packs. Luxi ran Qwen2-7B
on an H100 with bit-identical results across every batch size tested (1, 16,
and 64 when generating tokens; 1 against 16, 4, and 2 on 2k, 8k, and 32k-token
prompts), across repeated runs and separate processes. On long prompts (2k to
32k tokens) it was 3 to 7 percent faster than vLLM 0.25.1. When generating tokens it matched vLLM's speed. Against vLLM's batch-invariant mode, Luxi was faster on every test in that pack, including 1.5 to 2.7 times faster token generation. It also beat SGLang's deterministic mode on every test in that pack, at 1.18 to 1.24 times faster on 2k to 32k prompts and 1.21 to 2.86 times faster generation. LuxiEdge makes no energy-per-token claim.

### October 10 to 11, 2026: orbital proofs, Citra, and the product page

The public proof folders landed on main: jaxsgp4 GPU versus CPU, Luxi SGP4
byte match, and the OrbVeil catalog. A later H100 session repeated the
keplemon 1.649 m ISS gap at commit `67d6497` and relaunched the published
near-earth Luxi hashes. The OrbVeil catalog was not run on that GPU. The line-by-line
record is [`RESULTS.md`](RESULTS.md). The opening page is now the product
page. LuxiRisk is the featured download.

### October 17, 2026: LuxiSize joins LuxiBook

LuxiBook became the one free download, with LuxiSize as its sizing calculator.
The LuxiQuant Risk State Engine is the only product with "risk" in its name.

### December 9, 2026: LuxiBook v0.3.0

LuxiBook v0.3.0 replaced the pricing math (`exp`, `ln` and the normal CDF) with the corrected Luxi primitives. Prices and Greeks moved in their last digits, so the `example_book.csv` output hash went from `4a21b1e7…` to `3d92aba6…`. Measured on two CPUs (an AMD EPYC Zen 4 Linux VM and an Apple M1 Pro); the GPU mode was not run on a GPU that day. The v0.2.1 binaries stay linked for older receipts.

### December 10, 2026: LuxiBook v0.3.0 on GPUs

The v0.3.0 GPU mode was run on eight NVIDIA GPUs (H200, H100, A100, RTX A6000, RTX 4090, L4, RTX 5090 and RTX PRO 6000). It gave the CPU path's output hashes on `example_book.csv`, `stress_book_a.csv` and an 11,317-trade Deribit book, and every receipt verified. No binary changed. Evidence: [`downloads/luxibook/evidence/v0.3.0-gpu-2026-12-10/`](downloads/luxibook/evidence/v0.3.0-gpu-2026-12-10/).

## How to read old packs

Use each pack’s original:

- model or shape
- work-unit definition
- precision
- hardware
- timing window
- comparator

Do not combine a throughput number from one pack with a number from another.
Do not carry a result from a research lane into a faithful-model lane.
Do not treat numerical-engine ops/s as option-book or inference throughput.

The current index is [`evidence/README.md`](evidence/README.md).
Measured tables: [`RESULTS.md`](RESULTS.md).
