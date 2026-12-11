# LuxiEdge: exact, repeatable, verifiable computation

**Eric Waller, LuxiEdge. December 2026.** Numbers in square brackets refer to the references in Appendix A.

## Contents

- Section 1. Abstract and Introduction
- Section 2. The problem
- Section 3. What LuxiEdge guarantees, and what it does not
- Section 4. Methods (the disclosure line is drawn here)
- Section 5. Results I: inference across GPUs, CPUs, drivers, CUDA builds and GPU counts
- Section 6. Results II: scientific and financial workloads
- Section 7. LuxiPhase: a hypothesis under development, with initial evidence
- Section 8. Capabilities in development: LuxiSite and MumbleLang
- Section 9. Open-source footprint
- Section 10. Limits, threats to validity and what would change our minds
- Section 11. Reproduce it yourself
- Section 12. Patent and availability
- Appendix A. References and public evidence register
- Appendix B. Glossary

---

# Section 1. Abstract and Introduction

## Abstract

LuxiEdge is one computation engine, covered by U.S. Patent No. 12,824,439 (issued December 8, 2026) [26; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439], that returns bit-identical output on every machine we test and attaches a SHA-256-digested, signed record to every result, so anyone can check a result by re-running it on different hardware. This paper introduces what the engine does and why it matters. It reports results, not the method.

The core result is in AI inference. In an internal test on November 9, 2026, the frozen engine (v27, identifier 795c71736e22e2f6) ran a public 8-bit reasoning model, DeepSeek-R1-Distill-Qwen-7B w8a8, and reproduced 136 of 136 sampled answers and all 546,114 generated tokens per GPU on nine NVIDIA GPU types, matching a signed H100 NVL reference token for token, with matching per-step fingerprints [2, 18]. On November 29, 2026, the public replay package matched that reference in 17 of 17 short-replay runs across eight GPU models, three driver versions and three PyTorch CUDA builds, with one SHA-256 token digest and one step Merkle root across every run [2, 5, 6]. Seven CPU models matched a 32-token signed replay [19]. Split across 1, 2 and 4 A100 GPUs, a 32B model gave byte-identical answers at every GPU count while the comparison engine's answers changed with the GPU count [17, 19]. SGP4 orbit propagation hashed the same on macOS arm64, Linux arm64, emulated x86 and an H100 [7, 22].

In three measured workloads LuxiEdge was also faster than the comparison tool. On that 32B test, LuxiEdge was 0.7% to 3.1% faster than vLLM 0.34.0 normal mode at every GPU count [17, 19]. Its genomic variant caller, Haplotastic, was about 6x faster than GATK best practice on the same machine type [20]. In the LuxiQuant Risk State Engine, authenticating risk state was about 11.1x faster on an H100 NVL than CPU hashing, with matching roots [21]. Each figure is scoped in Section 1.3.

Why it matters: floating-point results depend on the order of operations, and chips, drivers, math libraries and GPU counts all change that order. When the result is a model's answer, a genome, a bank's risk or a satellite's position, a changing answer means nobody can check anyone else's work by re-running it. The same engine also keeps catastrophe-model losses from changing run to run [8, 23] and gives the same answer on a laptop as on a data-center GPU [9, 24]. Every figure here is an internal measurement on named hardware, with its limits stated. Identical output shows a computation was reproduced. It does not show the answer is correct.

---

## 1.1 The problem: the answer depends on the machine

A simple sum shows it. Add 0.1, 0.2 and 0.3 in one order and a computer returns 0.6. Add them in another order and it returns 0.6000000000000001 [26]. Spread that over billions of operations on different processors and the same program gives different results on different machines.

This is not a rare corner case in modern AI. Published work has measured that, under bfloat16 with greedy decoding, DeepSeek-R1-Distill-Qwen-7B "can exhibit up to 9% variation in accuracy and 9,000 tokens difference in response length due to differences in GPU count, type, and evaluation batch size" (Yuan et al., arXiv 2506.09501) [53]. The same pattern shows up outside AI. In public catastrophe-model runs, the open-source Oasis LMF engine (oasislmf 2.5.8, PiWind) gave 10 distinct output hashes in 10 runs on 2 machines [8, 23].

The cost is not the size of the difference. It is what the difference forces people to do: re-validate results when hardware changes, accept evaluation scores that move when the GPU type or count moves, maintain regression tests that break for no reason, and trust a remote result because it cannot be checked by re-running it.

Good tools already exist for part of this. Batch-invariant and deterministic modes in vLLM and SGLang give the same answer on the same hardware regardless of batch size. Reproducible-sum libraries make individual operations repeatable. Other groups, including Gensyn's REE, publicly claim bitwise-identical results across supported hardware [64]. LuxiEdge's focus is the cross-machine case: the same bytes when the GPU type, the GPU count, the driver or the processor family changes, with a record anyone can check offline.

## 1.2 What LuxiEdge is

LuxiEdge is one core engine applied to many workloads. The site describes it in three promises: **exact** (no floating-point drift), **repeatable** (the same answer across tested configurations) and **verifiable** (matching hashes, and signed records checked against trusted keys) [15].

The patent that covers the engine, U.S. Patent No. 12,824,439 (issued December 8, 2026), "Systems and Methods for Deterministic Computation and Stateless Execution" [26; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439]. In the company's public summary, a computation is turned into an exact set of instructions before any processor runs it, and each run stands on its own, with nothing left over from the last job to change the answer [26]. That is as far as this paper goes on mechanism. Section 4 states exactly what is and is not disclosed.

## 1.3 What we measured

Every number below is an internal measurement unless stated otherwise. No third party has yet reproduced these results. That is why the signed records are public and the replay package is downloadable [16].

**Inference across GPU types.** On November 9, 2026, frozen engine v27 ran DeepSeek-R1-Distill-Qwen-7B w8a8 on nine NVIDIA GPU types: H100 NVL, H200, A100 SXM 80GB, RTX PRO 6000 Blackwell Server Edition, RTX A6000, A40, RTX 5090, RTX 4090 and RTX 3090. The workload was 17 problems with 8 sampled answers each (136 answers, not 136 distinct questions), at temperature 0.6. Every GPU reproduced all 136 answers and all 546,114 generated tokens, token for token, against a signed H100 NVL reference, with matching per-step fingerprints, and each passed a separate 92-case Qwen2-7B gate [2, 3, 18]. Each machine used its own build of the same frozen source [2].

**Inference across drivers and CUDA builds.** On November 29, 2026, the unchanged public replay package (release 1.0.1, tarball sha256 `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3`) ran a 32-token replay 17 times on 9 rented machines covering eight GPU models (RTX 3090, RTX 4090, RTX 5090, A40, RTX A6000, A100 80GB PCIe, L4, L40S), three NVIDIA driver versions (550.144.03, 580.65.06 and 595.112.07) and three PyTorch CUDA builds (cu126, cu129 and cu130). All 17 runs produced the same token ids, the same per-step fingerprints and the same step Merkle root, `158ee5ae768cb633...`, which equals the signed November 9 H100 NVL record. Every record verified [2, 5, 6]. The full 136-answer suite also reproduced exactly on an RTX 3090 under two drivers (595.112.07 and 580.65.06, on different hosts) [2, 3, 5, 6], and earlier on an RTX 5090, an A40 and an RTX A6000 [3, 4].

Limits that travel with this result: 32 tokens is a short test, one run per setting. Driver 550.144.03 is below the package's stated 570 minimum and is not supported. The CUDA axis is the PyTorch build the package loads, not the system CUDA toolkit. cu126 and cu130 ran the short replay only, on four of the eight GPU models. Only the RTX 3090 was seen on two drivers [5, 6].

**Full suite on ten GPU types with the public package (November 30, 2026).** The unchanged public replay package 1.0.1 ran the full 136-answer suite on ten NVIDIA GPU types: A40, RTX 3090, A100 SXM4 80GB, L4, L40S, RTX 4090, H100 80GB HBM3 (SXM), H100 NVL, RTX 5090 and RTX PRO 6000 Blackwell Server Edition, on drivers 595.112.07 and 580.126.09, with a second RTX 3090 host on 580.65.06. Every run matched the signed November 9 H100 NVL records, 136 of 136 answers and 546,114 tokens, so all 45 pairs of GPU types were identical. In the same test, vLLM 0.34.0 in batch-invariant mode, on the same 8-bit model file, agreed with itself within the Ampere cards and within the Hopper cards but kept 0 of 136 answers the same between the two families, and did not start on the Ada or Blackwell cards. One run per GPU type, one cloud [47]. The records are on the main branch of the public LuxiDemo repository (merged December 7, 2026, pull request #18). Re-checked on December 8, 2026 from the main branch at commit 6544038 (the folder is unchanged from commit 8048fb1, the merge of pull request #18): the folder's SHA256SUMS passes on all 160 listed files; the 187 signed records (17 per run, 11 runs) verify with each run's own key; the 136 answers and 546,114 tokens from every run are identical to each other and to the signed November 9 H100 NVL records; and the vLLM pattern described above was recomputed from the published token files.

**Replay package 1.0.2 and temperature 0 (December 7, 2026).** Release 1.0.2 of the public replay package ships the same engine files as 1.0.1; the four files that differ from 1.0.1 are the build information file, the license text, the README and the command-line front end, which adds commands to run your own prompts and accepts temperature 0 as greedy decoding. On one RTX 3090 (driver 595.112.07) it matched the signed November 9 H100 NVL records on all 136 answers and 546,114 tokens. Eight public prompts run at temperature 0 gave identical outputs on two runs, and identical outputs to the same prompts written as top-1 jobs (2,722 tokens in all) [48]. One GPU type, one pod, one day. Identical output is not correctness: at temperature 0 the model gave the same wrong answer to a simple question on every run (it answered "Sydney" for the capital of Australia, as the folder README notes). Section 5.5b has the table and limits.

**Inference across batch sizes.** LuxiEdge also reports byte-identical output whether requests run together or individually (November 13, 2026: 17 requests, four GPU models) and across 64 and 128 answers in flight on six GPUs (November 9, 2026) [2] (LuxiEdge internal record, available on request).

**Inference on CPUs.** Seven CPU models, AMD EPYC 9654, 7742, 9355, 7352 and 7452, Intel Xeon Platinum 8568Y+ and Intel Xeon Gold 6342, each matched two small Qwen checks and a signed replay capped at 32 tokens. The CPUs did not run the full 136-answer workload [19].

**Inference across GPU counts.** On November 25, 2026, DeepSeek-R1-Distill-Qwen-32B w8a8 was split across 1, 2 and 4 NVIDIA A100 SXM4 80GB GPUs (64 sampled answers). LuxiEdge's 64 answers were byte-identical at every GPU count, tokens and per-step fingerprints. vLLM 0.34.0 on the same machines kept 0 of 64 identical between any two GPU counts, in both normal and batch-invariant modes. On the 7B model, 136 of 136 answers matched the November 9 H100 NVL record on 1, 2 and 4 A100 GPUs and on 1 and 2 H100 GPUs [17, 19].

Both GPU-count results are LuxiEdge internal records, checked against the raw run files on December 8, 2026 and not yet in the public evidence repository. The 32B result is checked against a LuxiEdge 4-GPU reference run, not a signed record; the 7B result matches the signed November 9 record (LuxiEdge internal record, available on request).

**Speed, scoped.** On that 32B test, LuxiEdge produced 2,556, 1,795 and 1,066 output tokens per second on 4, 2 and 1 GPUs, against 2,479, 1,783 and 1,045 for vLLM 0.34.0 normal mode: 3.1%, 0.7% and 2.0% faster (the 4- and 2-GPU figures are medians of three runs; the 1-GPU figures are an average of two runs, an exception to the three-repeat rule), and 2.4% to 21% faster than vLLM's batch-invariant mode [17, 19]. These results are scoped to this model, these GPUs and this vLLM version. LuxiEdge is not offered as a replacement for a production serving stack. Its point is the same answer on a different machine.

**Beyond inference.** The same engine is behind the rest of the lineup. Sections 6 and 7 give full scope; the short form:

- **Haplotastic (genomics).** 40 minutes and $0.48 of rented pod time per 30x whole genome on one RTX PRO 4500 Blackwell pod type, about 6x faster than GATK 4.6.2.0 best practice and about 10x faster than GATK with its CNN filter on the same machine type, with fewer SNP and indel errors than GATK's CNN mode on three GIAB samples; byte-identical run to run [20]. Cross-GPU identity was measured on an earlier build and has not been re-measured for this one [20].
- **LuxiQuant Risk State Engine (quantitative-finance risk).** On Risk Runtime v0.4.2, a replay of 73,288 public Deribit option trades into a 482,000-position by 1,000-scenario matrix had a median of 1.20 ms per trade, and all 192 checkpoints matched a fresh rebuild bit for bit. Separately, authenticating 10% of a 1 GB resident state was about 11.1x faster on an H100 NVL than CPU hashing, with matching roots; that ratio is the authentication step only, not end-to-end risk speed [21]. It maintains risk state; it does not price, generate scenarios or run live trading.
- **Orbital and Space.** SGP4 orbit propagation gave byte-identical results on macOS arm64, Linux arm64, x86 (emulated under qemu) and an NVIDIA H100 on two published grids, and the same hash on a 15,940-object catalog across three platforms [7, 22].
- **Insurance and Catastrophe.** Where stock Oasis gave 10 distinct hashes in 10 runs, LuxiEdge gave 1. On an extreme-value stress case, stock totals differed from an exact reference on 5,851 of 6,006; LuxiEdge's differed on none [8, 23].
- **Edge and Robotics.** The same answer on a laptop as on a data-center GPU. As a simple illustration, an exact 10-million-value GPU sum gave the same hash on an L4, x86 and Apple silicon; free libraries can match this one, so it is an example, not the case for the engine [9, 24].
- **LuxiEnergy.** A four-layer stack for running, shaping and scheduling GPU work: the LuxiEdge engine (execute), LuxiPhase (shape), LuxiPak (schedule) and two coordination layers on the roadmap (LuxiEdge internal record, available on request) LuxiPak passed 21 of 21 gates at synthetic scale, 8 to 256 nodes (LuxiEdge internal record, available on request). LuxiPhase is a hypothesis under development, not a proven result: one synthetic 8-GPU test gave initial evidence, and verification on real inference workloads is planned and not done. Section 7 covers it in full (LuxiEdge internal record, available on request).
- **LuxiSite.** LuxiEdge is developing LuxiSite, load-shaping and phase control that aims to make AI power draw smoother and its peaks lower, for data-center power providers. It is described here at capability level only; no results are reported for it.
- **MumbleLang.** LuxiEdge is also developing MumbleLang, semantic and structured prompt compression: it turns human requests into a compact structured form that keeps their meaning. It is described here at capability level only; no results are reported for it.

## 1.4 Open-source footprint

We show our work in public projects, not logos [15]. Changes merged upstream:

- **guided AlphaFold:** two merged pull requests, a fix for a missing argument in NMR structure output (https://github.com/sai-advaith/guided_alphafold/pull/4) and opt-in SHA-256 run receipts for reproducibility checks (https://github.com/sai-advaith/guided_alphafold/pull/5), both merged July 27, 2026 [30, 31].
- **Rust-Bio:** two merged pull requests, a PairHMM banding initialization fix (https://github.com/rust-bio/rust-bio/pull/688) and a partial-order alignment fix (https://github.com/rust-bio/rust-bio/pull/690), both merged September 16, 2026. A third is under review (https://github.com/rust-bio/rust-bio/pull/689) [32, 33, 34].
- **Oasis LMF:** the open-source catastrophe loss engine merged two fixes into main, written by its maintainers, for a reproducibility issue LuxiEdge found and reported (issue https://github.com/OasisLMF/OasisLMF/issues/2211; fixes https://github.com/OasisLMF/OasisLMF/pull/2243, merged November 11, 2026, and https://github.com/OasisLMF/OasisLMF/pull/2244, merged November 25, 2026) [35, 36, 37].

Under review: ESA dSGP4 (https://github.com/esa/dSGP4/pull/40) and Skyfield (https://github.com/skyfielders/python-skyfield/pull/1147). Reproducibility reports have gone to jaxsgp4 (https://github.com/cmpriestley/jaxsgp4/issues/23, https://github.com/cmpriestley/jaxsgp4/issues/26) and Citra (https://github.com/citra-space/keplemon/issues/21), among others [39, 40, 41, 42, 43, 44, 50, 51]. The public evidence repository, with checkers, raw artifacts and signed records, is https://github.com/RegularJoe-CEO/LuxiDemo [1].

## 1.5 What this paper does and does not claim

It claims identical results on the machines and settings listed, with the limits listed. It does not claim identical results on hardware we have not tested; we have not shown AMD or Apple GPUs for the inference engine. It does not claim that identical output is correct output. It does not claim independent validation. It describes outcomes and how to check them, and it keeps the engine's internal method private.

## 1.6 How the paper is organized

Section 2 sets out why results drift and what others have done about it. Section 3 states what the engine guarantees and what it does not. Section 4, Methods, describes the test design and verification in full and the engine only at the level of its public patent summary; that is where the disclosure line sits. Sections 5 to 7 give results for inference, for scientific and financial workloads, and then the LuxiPhase hypothesis and its initial evidence. Section 8 covers two capabilities in development, LuxiSite and MumbleLang. Section 9 lists the open-source record. Section 10 covers limits. Section 11 explains how to reproduce the results. Section 12 covers the patent and availability.

---

# Section 2. The problem

This section explains three problems in public terms: why AI answers change when the hardware changes, what others have already done about it, and the power-swing and prompt-sprawl problems behind three of LuxiEdge's capabilities. It says why each problem happens. It does not say how LuxiEdge addresses any of them.

## 2.1 Why AI answers drift across hardware

**Floating-point arithmetic depends on order.** Computers store most numbers with finite precision, so each addition rounds. Rounding makes addition non-associative: the grouping changes the result. In standard double-precision arithmetic, (0.1 + 0.2) + 0.3 gives 0.6000000000000001, while 0.1 + (0.2 + 0.3) gives 0.6 [52]. One rounding difference is tiny. A large model performs billions of such operations per answer, and the order in which a processor groups them depends on how the work is split across its cores.

**The order changes with the machine and the load.** Several public sources describe where the order comes from:

- **Batch size and server load.** Thinking Machines Lab showed that, in their analysis, the main reason LLM inference endpoints give different answers to the same request is that the batch size varies with server load, and common kernels are not "batch-invariant": the way they split a reduction depends on the batch [54]. Their post also shows that the same matrix multiplication on the same data and the same GPU repeats bit for bit, so run-to-run randomness on one machine is not the whole story [54].
- **GPU type, GPU count and batch size together.** Yuan et al. measured that under bfloat16 with greedy decoding, DeepSeek-R1-Distill-Qwen-7B "can exhibit up to 9% variation in accuracy and 9,000 tokens difference in response length due to differences in GPU count, type, and evaluation batch size," and traced the cause to floating-point non-associativity [53]. Reasoning models are hit hardest, because a small rounding difference in an early token can send the chain of thought down a different path [53].
- **Different GPU architectures pick different kernels.** Cooper et al. report that the same model, prompt and software stack produce different outputs on different GPUs, because inference frameworks select different matrix-multiplication kernels on each architecture, with different reduction orders [57].
- **Library and toolkit versions.** NVIDIA's cuBLAS documentation states that its routines give the same bit-wise results run to run only on GPUs with the same architecture and the same number of SMs, and that "bit-wise reproducibility is not guaranteed across toolkit versions" [55]. PyTorch's documentation states that "completely reproducible results are not guaranteed across PyTorch releases, individual commits, or different platforms," and may differ between CPU and GPU even with identical seeds [56].

**It is not only AI.** In October 2026 LuxiEdge reported to the open-source Oasis LMF catastrophe-loss engine that identical runs of its public PiWind model did not produce identical outputs under default settings: 27 of 30 output files differed between two runs, with 15 different output hashes from 15 runs across two machines. The report traced the differences to a lookup step returning results in a different order on each run, which changed the order of float32 loss accumulation [58]. Oasis maintainers merged fixes [35, 36, 37].

**Why it matters.** When the same job can return different bytes on different machines, results cannot be checked by re-running them elsewhere. Evaluation scores move when the GPU type or count moves [53]. Regression tests break without a code change. Reinforcement-learning pipelines that assume the sampler and trainer agree silently drift apart, a case Thinking Machines discusses directly [54]. Audits of past results depend on finding the original hardware and software.

## 2.2 Prior work

Others have done serious work on this problem. Each tool below solves a real part of it, within a stated scope. This list must be re-checked on publication day, because the field is moving quickly.

| Work | What it achieves | Scope, as its authors state it |
|---|---|---|
| **Thinking Machines Lab, batch-invariant kernels** (He et al., Sep 2025) [54] | Deterministic LLM inference that does not depend on batch size, with a companion open-source kernel library | Batch invariance. Their batch-invariant matmul lost about 20% performance against cuBLAS in their test [54]. |
| **vLLM batch invariance** (beta) [59] | Model output that is deterministic and does not depend on batch size or on the order of requests in a batch | In beta; supported on NVIDIA GPUs of compute capability 8.0 or higher, some AMD Instinct GPUs and Intel XPUs; some tensor-parallel cases not yet supported [59]. vLLM's general reproducibility guidance applies only "on the same hardware and the same vLLM version" [60]. |
| **SGLang deterministic inference** (Sep 2025) [61] | Deterministic inference building on Thinking Machines' batch-invariant work, compatible with chunked prefill, CUDA graphs, radix cache and non-greedy sampling; and reproducible RL training | Reported overhead 34.35% (vs 61.5% for the original kernels); dense models at the time of writing; tensor parallelism beyond two GPUs listed as future work [61]. |
| **PyTorch deterministic algorithms** [56] | Same results run to run for many operations on one platform | Explicitly not guaranteed across releases, platforms, or CPU vs GPU [56]. |
| **NVIDIA CUB (CCCL 3.1) reproducible reductions** [62] | Three determinism levels for reductions; `gpu_to_gpu` gives bitwise-identical float and double sums across GPU architectures | Reductions (sums) only; other type and operator combinations are rejected [62]. A building block, not a full model pipeline. |
| **Intel oneMKL Conditional Numerical Reproducibility** [63] | Bitwise-reproducible results run to run for oneMKL functions | Fixed thread count and a specific instruction-set branch; strict mode extends some routines across thread counts [63]. CPU math library scope. |
| **ReproBLAS** [79] | Reproducible summation of floating-point numbers, with BLAS-level routines built on it | Summation and linear-algebra routines. Its repository describes binned accumulators with a stated error bound that depends on a "fold" setting, and values that interact must use the same fold [79]. A numerical library scope, not an LLM inference pipeline. |
| **Gensyn REE** (v0.8.0) [64] and **Verde** [65] | REE runs model inference in a containerized pipeline that its documentation says produces bitwise-identical results across supported hardware, with receipts that can be re-verified; Verde is a dispute-resolution protocol for delegated ML work that relies on bitwise reproducibility across hardware | REE's "reproducible" mode is the one that guarantees cross-hardware identity; its quantized path is documented as experimental and H100 only; receipts from earlier versions may not re-verify on v0.8.0; REE guarantees reproducibility, not correctness [64]. |
| **Cooper et al.** (arXiv 2609.25624) [57] | Bitwise-identical linear-layer outputs across NVIDIA Ampere, Ada and Hopper GPUs, 1.17x to 3.1x faster end to end than the prior state of the art they compare against | Linear layers; three NVIDIA generations [57]. |
| **Cankaya** (arXiv 2606.00279) [68] | Bitwise-precise re-computation of vLLM and Hugging Face inference across NVIDIA GPU variants by software emulation, for audit | Verification by emulation, aimed at AI governance [68]. |
| **det-infer** (Hugging Face kernel) [66] | Pinned SHA-256 digests for its listed models that reproduce byte for byte on L4, H200 and RTX PRO 6000 Blackwell, under torch 2.11 to 2.13 and builds from cu126 to cu132, with exact batch invariance | Listed models and cards; about 8% decode-throughput cost on its smallest model [66]. |
| **EigenAI** (arXiv 2602.00182) [67] | Bit-exact inference with signed, re-executable results, verified by byte equality | Runs on a fixed GPU architecture [67]. |
| **tritify** (arXiv 2611.13730) [69] | Integer-only forward pass, bit-identical across CPU instruction sets and CPU/GPU, with a reproducing SHA-256 of the output | Exact integer arithmetic at run time; models and inputs tested [69]. |
| **mojolearn** (open-source machine-learning library) [78] | Bitwise-identical results across Apple M-series, NVIDIA and AMD GPUs and Arm and x86-64 CPUs in its default "identical" mode, including a training run shared by an NVIDIA H100 and an AMD MI325X | Alpha; the contract holds within one release, and a release may change output bits; transformer inference uses a 15-bit integer profile by default [78]. |

**What this means for this paper.** Same-machine determinism is solved in mainstream tools. Cross-hardware bitwise identity has been publicly claimed or shown by several groups, at different scopes. LuxiEdge does not claim to be the only or the first. Its results (Section 5) are reported with their own scope so readers can compare records, not slogans.

LuxiEdge reports the most robust and broadest combined verified scope: byte-identical results across GPU types, GPU counts, NVIDIA drivers, CUDA builds and CPUs, with every limit stated next to every number. On CUDA builds det-infer reports a wider range, cu126 through cu132 across nine combinations, while LuxiEdge has three builds and two of those ran the 32-token replay only. The driver axis rests on one card, the RTX 3090, across two drivers. LuxiEdge also reports byte-identical output whether requests run together or individually (November 13, 2026: 17 requests, four GPU models) and across 64 and 128 answers in flight on six GPUs (November 9, 2026), the batch-size axis that vLLM, SGLang and Thinking Machines target. Gensyn REE cannot be compared on hardware count because its documentation says supported hardware without listing devices.

**Reported verified scope, compared.** Compared on what each entry in the table above reports in its cited sources, LuxiEdge reports the most robust and broadest combined verified scope: byte-identical results across GPU types, GPU counts, NVIDIA drivers, CUDA builds and CPUs, with every limit stated next to every number. Axis by axis:

- **GPU types, full suite.** On November 9, 2026, the full 136-answer suite (17 problems with 8 sampled answers each at temperature 0.6, up to 16,384 new tokens; 546,114 generated tokens per GPU) matched a signed H100 NVL reference on nine NVIDIA GPU types (frozen engine v27, DeepSeek-R1-Distill-Qwen-7B w8a8; internal measurement on one cloud, RunPod; no third-party reproduction) [2, 3, 18]. Of the entries that list their cards, det-infer reports byte-identical digests on L4, H200 and RTX PRO 6000 Blackwell against digests minted on an RTX 6000 Ada, along generations of up to 1,500 tokens [66], and Cooper et al. report bitwise-identical linear-layer outputs across NVIDIA Ampere, Ada and Hopper GPUs [57]. Gensyn REE states bitwise-identical results across its supported hardware, but the documentation cited does not publish a per-device count, so it is not compared by count here [64]. mojolearn reports identity across GPU vendors (Apple, NVIDIA and AMD), a vendor range LuxiEdge has not tested; LuxiEdge's GPU results are on NVIDIA GPUs only [78].
- **Drivers.** On November 29, 2026, the full 136-answer suite matched on an RTX 3090 under two drivers, 595.112.07 and 580.65.06, on different hosts; the RTX 3090 is the one card seen on two drivers [2, 3, 5, 6]. The November 29 matrix below adds a third driver, 550.144.03, on one 32-token run on an L40S; that driver is below the package's stated 570 minimum and is not supported [5, 6]. None of the other entries in the table states a driver-version axis in the sources cited [54, 57, 59, 61, 64, 66, 67, 68, 69, 78].
- **CUDA builds and the November 29 matrix.** On November 29, 2026, a 32-token replay (not the full suite), one run per setting, gave the same token ids, per-step fingerprints and step Merkle root as the signed November 9 H100 NVL record in 17 runs on 9 rented machines covering eight GPU models, three drivers and three CUDA builds [5]. The CUDA builds are the PyTorch 2.13.0 wheels cu126, cu129 and cu130 that the package loads, not system CUDA toolkits; cu126 and cu130 are unsupported variants, ran the short replay only, and ran on four of the eight GPU models; cu128 was not run [5]. On this axis det-infer reports a wider range: compiled variants from cu126 to cu132 under torch 2.11 to 2.13, nine card, torch and toolchain combinations against one digest set [66].
- **GPU counts.** The 136 answers were identical on 1, 2 and 4 A100 GPUs and 1 and 2 H100 GPUs and equal to the November 9 H100 NVL record (7B model, November 24, 2026; internal measurement, one run per setup; LuxiEdge internal records) [17, 19] (LuxiEdge internal record, available on request).
- **CPUs.** Seven CPU models (AMD EPYC 9654, 7742, 9355, 7352 and 7452; Intel Xeon Platinum 8568Y+ and Xeon Gold 6342) each matched the signed record on a 32-token replay and on 2 of 2 small Qwen checks; the CPUs did not run the full suite [19]. On this axis tritify reports bit-identical output across CPU instruction-set architectures and across CPU and GPU [69], and Gensyn REE includes CPU kernels and Apple silicon support [64].

Batch-size invariance, the axis that vLLM, SGLang, Thinking Machines and det-infer address directly [54, 59, 61, 66], is also part of the LuxiEdge results: byte-identical output whether requests run together or individually (November 13, 2026: 17 requests, four GPU models, one run per GPU) (LuxiEdge internal record, available on request) and across 64 and 128 answers in flight on six GPUs (November 9, 2026) [2, 18]. Identical output is evidence of reproducibility, not of correctness [2, 18, 64].

## 2.3 The power-swing and prompt-sprawl problems

### 2.3.1 Why AI power draw swings and peaks

Large AI training jobs run thousands of GPUs in lockstep. In each iteration, every GPU does a compute-heavy phase and then a communication-heavy phase where all GPUs synchronize. Compute draws far more power than communication, so the whole cluster's power rises and falls together. Choukse et al. describe these swings as growing with job size, and warn that if their frequency lines up with critical frequencies of the utility, they "can cause physical damage to the power grid infrastructure" [70]. NVIDIA explains why this differs from ordinary data-center load: uncorrelated tasks average out, while synchronized AI work makes a cluster's total power "mirror and amplify the power pattern of a single node" [71].

**Why it matters to power providers.** NVIDIA notes that generation can take one minute to 90 minutes to respond to a sudden ramp, that repeating transients can cause resonance and stress equipment, and that a sudden drop leaves generation with excess energy and other grid customers with voltage spikes or sags [71]. The Energy Systems Integration Group reports that rapid, major changes in large-load consumption, such as from AI training, can excite power oscillations on the grid [72]. NERC has documented a July 2024 event in which a transmission fault led data-center loads to drop about 1,500 MW at once on the customer side, raising frequency and voltage [73]. Sites absorb swings today with generation headroom, UPS systems, batteries, power caps and newer hardware features such as NVIDIA's rack-level power smoothing, which NVIDIA reports can cut peak grid demand by up to 30% [71].

This is the problem behind **LuxiPhase** (Section 7) and **LuxiSite**, LuxiEdge's load-shaping and phase-control capability for smoother AI power draw and lower peaks, aimed at data-center power providers. This paper describes the problem and the capability, not how either works.

Inference power also varies, on a different scale. Analyzing measured GPU power profiles from a public dataset of generative-AI workloads, Xie et al. find a sub-second periodicity in inference power (a shared peak near 0.75 seconds for offline and online inference), with most of the variance in the 1 to 10 second band for offline inference and at 10 to 100 seconds and longer for online inference; they present this as a characterization of the workloads measured, not a universal law [77]. That is a GPU-level measurement, not a measurement of fleet-scale synchronized swings; the large synchronized swings above are documented for training.

### 2.3.2 Why long, loosely structured prompts cost context and drift in meaning

People write requests to AI systems the way they talk: with repetition, hedging, background and implied constraints. Prompts are also growing on purpose; techniques such as chain-of-thought and in-context examples push prompts past tens of thousands of tokens, which slows inference and raises cost [76]. Length has a quality cost too. Models use long inputs unevenly: performance is often highest when the relevant information is at the beginning or end and degrades significantly when it sits in the middle, even for long-context models [74]. Reasoning performance also degrades at input lengths far shorter than a model's technical maximum [75]. A long, loosely structured prompt therefore spends context on words that carry little meaning, and makes it easier for the constraints that matter to be missed.

Compressing prompts is an active research area, and the difficulty is keeping the meaning intact; LLMLingua, for example, works to "maintain semantic integrity under high compression ratios" [76]. This is the problem behind **MumbleLang**, LuxiEdge's semantic and structured prompt-compression capability. This paper describes the problem and the capability, not how it works.

---

# Section 3. What LuxiEdge guarantees, and what it does not

Section 2 described the problem and what others have done about it. This section states what LuxiEdge promises, in the words its public pages already use, and sets each promise next to what it does not cover. It says what holds and where it stops. It does not say what inside the engine makes it hold; Section 4 (Methods) is where that line is drawn.

## 3.1 Three promises: Exact, Repeatable, Verifiable

LuxiEdge describes its engine with one sentence: computation that is exact, repeatable and verifiable on every machine we test [15]. Each word has a public definition, and each has a measured boundary.

| Promise | What it means (public definition) | How it is shown | Where it stops |
|---|---|---|---|
| **Exact** | No floating-point drift: results are checked against the exact answer [15] | Comparison with an exact or correctly rounded reference, where one exists. Example: a sum of 10 million synthetic float32 dollar values, stock GPU error $14,930.04, LuxiEdge $0.00, same hash on an L4, x86 and Apple silicon (October 13, 2026, synthetic data) [9, 15, 24]. Example: in an extreme-TIV stress test of the Oasis catastrophe model, stock totals differed from an exact reference on 5,851 of 6,006 totals and LuxiEdge's on none [8, 23] | "Exact" is only demonstrated where an exact reference can be computed. A large language model has no exact reference answer, so for inference the claim is reproducibility, not exactness against a truth. Free libraries also match the exact-sum example; it illustrates the promise and is not a lead result [9, 24] |
| **Repeatable** | Same answer across tested configurations: "matching outputs across the repeats, batch sizes and machines tested for each named workload" [15] | Replays of a frozen job compared with a signed reference, token by token and step by step. Example: 136/136 sampled answers matched the signed H100 NVL reference on nine NVIDIA GPU types, November 9, 2026, internal measurement, one cloud [2, 18]. Batch sizes: the same 136 answers also matched at 64 and 128 answers in flight on six GPUs (November 9, 2026), and 17 requests gave byte-identical output whether run together or individually on four GPU models (November 13, 2026) [2; see Section 5.2] (LuxiEdge internal record, available on request) | Repeatability is claimed only for the named workload, build and configurations that were tested. It is not claimed for untested machines, models or settings [15] |
| **Verifiable** | "Matching hashes show the same bytes. Receipts checked against trusted signing keys bind records to those keys" [15] | SHA-256 digests and Ed25519-signed records, checked by an offline verifier. In the public replay package, a changed token, fingerprint, prompt, seed or temperature, a dropped token, a re-signed forgery and a wrong trusted key were all rejected [2, 5, 17, 19] | A signature binds a record to a key, "not proof of which physical machine ran a job" [15, 16] |

**What "the same answer" means for inference.** For the inference results in this paper, two runs match only if every generated token is identical and every recorded per-step verification fingerprint is identical [2, 16, 18]. One differing token anywhere in 546,114 generated tokens per GPU would show as a mismatch. Section 4 describes the test design; this section does not describe how a fingerprint is formed.

**"On every machine we test" is a scope, not a slogan.** The site's own wording ties each promise to a named workload and the machines tested for it: "For the workloads and configurations we test, the same input gives the same answer, bit for bit, across the named machines, and the result can be checked. Laptop, ARM-board and GPU results each have their own measured scope" [15]. The patent describes a method whose instructions can be sent to any processor; that is a description of the method, not a test result [15, 26]. U.S. Patent No. 12,824,439 (issued December 8, 2026) [26; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439].

## 3.2 The guarantee is attached to a named build and a named job

Each result in this paper belongs to one engine build, one model file and one frozen job (prompt set, seed and sampling settings). A new build carries its own evidence. For example, the public replay demo 1.0.1 is a new build identity compiled from the same v27 source, and LuxiEdge's own pages state that it "does not inherit the nine-GPU result"; it was tested separately on RTX A6000, RTX 5090 and A40 (full suite) and on three CPUs (32-token replay) on November 10, 2026 [2, 3, 17, 19]. On November 30, 2026 it also ran the full suite on ten GPU types (Section 5.5a). Release 1.0.2 (December 7, 2026) ships the same engine files and was tested separately, on one RTX 3090 (Section 5.5b). Results are therefore reported build by build and date by date, never merged across builds.

## 3.3 The LuxiQuant State Equivalence Contract

LuxiQuant's Risk State Engine (Risk Runtime v0.4.2) maintains a deterministic, authenticated risk state as a scenario-by-position matrix changes [21]. Its guarantee is written as a contract, quoted here from the public page:

> "The Luxi State Equivalence Contract requires incremental and fresh-rebuild paths to reach the same Luxi numerical state and authenticated result for the same final matrix." [21]

The same page states its limits: "The contract applies to Luxi's declared representations, operations, and execution rules. It does not promise bit identity with arbitrary customer or vendor rebuilds or universal permutation independence." Fresh rebuilds "remain authoritative comparators and reconciliation mechanisms" [21]. Customers keep their models, market data, pricing logic, scenario generation, trading logic and methodology; the handoff is a matrix, not the model [21].

Public evidence under the contract: on October 26, 2026, a replay of 73,288 public Deribit BTC and ETH option trades into a 482,000-position by 1,000-scenario matrix (3.86 GB) matched a fresh rebuild bit for bit at all 192 checkpoints (one x86-64 Linux cloud VM, CPU only, v0.4.2 code; trades real, account split and opening positions synthetic, not a customer portfolio) [21].

What the contract does not cover: pricing, scenario generation, trading-path latency or any customer result; the engine does not replace pricing or revaluation [21]. LuxiQuant's commercial face is quantitative-finance risk, with engineering frozen at v0.4 [21] (LuxiEdge internal record, available on request). It is not a live-market risk product.

## 3.4 What LuxiEdge does not guarantee

These limits travel with every result in this paper.

1. **Identical is not correct.** "Identical outputs show the computation was reproduced, not that an answer is correct" [17]. The reverse also holds: "Repeatable is not the same as correct"; stock float32 GPU sums repeat on the same input and are still wrong against the exact total [16]. On the November 25, 2026 32B test, LuxiEdge answered 46 of 64 correctly and vLLM 44 to 50 across runs, and the public page states that accuracy is not a claim [16].
2. **A hash is not a provenance record, and a signature is not a machine.** A hash identifies bytes. A signature binds a record to a key, "not proof of which physical machine ran a job"; replay is what shows reproducibility [15, 16].
3. **Not a universal fault-free guarantee.** One A40 process recorded 1,502 calls, 1,239 checks and zero mismatches, and LuxiEdge describes this as "a process-scoped check, not a universal fault-free guarantee" [16].
4. **No claim beyond the tested machines.** No AMD or Apple GPU claim for the inference engine, no instant live failover claim and no production serving SLA claim [16, 17, 19]. The LuxiEdge Inference Engine is not presented as a production replacement for vLLM.
5. **CPUs ran a short replay, not the full suite.** The seven CPU models matched two small Qwen checks and a signed replay capped at 32 tokens; they did not run the 136-answer workload [16, 19].
6. **Earlier results are not claims about the current engine.** "September quality, speed and other earlier results are not claims about v27" [16].
7. **Internal measurement, not independent validation.** Every LuxiEdge result in this paper is an internal measurement unless stated otherwise. Independent TestFort reports cover older, different builds and do not validate the November results [16, 25].
8. **Per-product limits.** Haplotastic output is byte-identical run to run; identity across GPU models was measured on an earlier build (November 4, 2026) and has not been re-measured for the current build [19, 20]. Orbital SGP4 results are byte-identical across the named platforms, but the x86 result was emulated (qemu), the H100 build is near-earth only, and no orbital accuracy, flight validation or collision-avoidance claim is made [7, 22]. The Oasis results concern reproducibility of the public PiWind model; ordinary PiWind values were not exact-reference checked [8, 23].
9. **Capabilities in development carry no guarantee.** LuxiPhase is a hypothesis with initial evidence from one synthetic test, not a proven result (Section 7) [12]. LuxiSite, load-shaping and phase control for smoother AI power draw and lower peaks for data-center power providers, and MumbleLang, semantic and structured prompt compression, are capabilities LuxiEdge is developing; no results are reported for either (Section 8). LuxiEdge does not present itself as a data-center power or grid authority.

## 3.5 Why the boundaries are stated this way

A reproducibility claim is only useful if a reader can tell exactly what was reproduced. That is why every number in this paper carries its workload, hardware, date and main limit, and why the evidence for the inference results is published as signed records and a downloadable replay that anyone can run and check (Section 11) [1, 17].

---

# Section 4. Methods (the disclosure line is drawn here)

This section describes how the results in Sections 5 and 6 were produced and how anyone can check them. Sections 4.1 and 4.2 describe the test design and the verification method in full. Section 4.3 describes the engine at the level of its public patent summary and stops there. Section 4.6 says what is withheld and why.

## 4.1 Test design

### 4.1.1 What is held fixed

Every inference result names the same set of fixed inputs, so that a reader can tell exactly what was reproduced [2, 3, 5]:

| Item | Value |
|---|---|
| Engine | LuxiEdge Inference Engine, frozen engine v27, engine source SHA-256 `795c71736e22e2f66935e4acc91b8040120d40528b04d84ea9daedd5a5692f36` (identifier `795c71736e22e2f6`). The source is private [2, 18] |
| Model | `RedHatAI/DeepSeek-R1-Distill-Qwen-7B-quantized.w8a8`, revision `925259de674c80799e9455bfcd2bf50f999022cb`, the publisher's 8-bit (W8A8) file used unchanged, with every model file checked by SHA-256 [2, 3] |
| Sampling | Temperature 0.6, top-p 0.95, fixed seeds recorded in each job [2, 3] |
| Build identity | Each result is tied to one build. On November 9, 2026 each machine compiled the same frozen source for its own GPU ("per-machine builds"). The public replay package (releases 1.0.0, 1.0.1 and 1.0.2, which ship the same engine files) is one prebuilt binary with its own build SHA-256 (`9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694`), and its results are reported separately [2, 3, 4] |

Results from different builds or dates are never merged into one table row, and every row says whether it is a 32-token replay or the full suite.

### 4.1.2 Workloads

**The 136-answer suite (the "full suite").** 17 problems, 13 from MATH-500 and 4 from AIME 2024, chosen as every eighth job of an earlier 130-job evaluation, with 8 sampled answers each: 136 sampled answers, not 136 distinct questions. Up to 16,384 new tokens per answer; 546,114 generated tokens in total per machine. One differing token anywhere would show as a mismatch [2, 3, 16].

**The 32-token replay.** Job `tiny-math500-090`: a 63-token prompt, 32 sampled tokens, temperature 0.6, top-p 0.95, seed 2026. It is short enough to run on a CPU and on small GPUs, and it is the workload of the November 29 driver and CUDA matrix and of every CPU result [2, 3, 5]. It is a short test, and every result that rests on it says so.

**The Qwen gate.** A separate check of 92 recorded outputs of `RedHatAI/Qwen2-7B-Instruct-quantized.w8a8`, 128 tokens each, under six run conditions (alone, in batches of 16 and 64, and other load conditions), run on each of the nine November 9 GPUs [2].

**Answers in flight.** The full suite runs with 32 answers in flight. On November 9 it was also run with 64 or 128 in flight where the card had memory for it, and as one-job checks (`b1`, `b1w`) with a single answer alone [2].

**Long-running process.** On one A40, a single process served 1,502 calls with 1,239 checks, repeating the call pattern of a long-running-process fault LuxiEdge published on September 26, 2026 [2, 16]. This is a process-scoped check, not a fault-free guarantee.

**GPU-count runs.** 7B: the full suite on 1, 2 and 4 A100 GPUs and 1 and 2 H100 GPUs (November 24, 2026). 32B: `DeepSeek-R1-Distill-Qwen-32B` w8a8, 64 answers (8 math problems by 8 samples), temperature 0.6, up to 4,096 new tokens, on 1, 2 and 4 A100 SXM4 80GB GPUs with NVLink (November 25, 2026) [17, 19].

### 4.1.3 Running on rented hardware

All GPU results in this paper were run on rented machines from one cloud provider, RunPod [2, 5, 18]. For each run:

- **Machine information is logged with the result:** `nvidia-smi` output (GPU, driver, driver maximum CUDA version), `lscpu` (host CPU), glibc and kernel versions, and the PyTorch build, kept beside the records [2, 5].
- **Drivers are what the provider supplies.** A renter cannot choose the host driver on RunPod; the driver axis is therefore whatever pods were available on the day, logged per run [5].
- **The CUDA axis is the PyTorch build the package loads, not the system CUDA toolkit.** In the November 29 matrix, the pinned build is PyTorch 2.13.0+cu129; cu126 and cu130 were swapped in on purpose as unsupported variants; cu128 was attempted and not run because no matching PyTorch wheel was available, and the failed install is kept [5].
- **The package is installed from its public tarball and checked before use:** the tarball checksum, then every shipped file against the package `SHA256SUMS`, then every model file by SHA-256 [2, 3].
- **Pods are created for the test and terminated afterwards;** failed or stuck pods are recorded, not hidden. On November 29 two attempts to run the full suite on a second community RTX 3090 never opened an ssh port and were terminated; the full suite on 580.65.06 was obtained in a later run [5, 6].

### 4.1.4 What "match" means

Two runs match only if:

1. every generated **token id** is identical, and
2. every recorded **per-step logit fingerprint** is identical [2, 18].

For the 32-token replay, the record also carries a **step Merkle root** over the run; the November 29 matrix compares it with the root in the signed November 9 H100 NVL record, `158ee5ae768cb633afeb89d288642651d0bedada58c0603a57abfd1620a66e6d` [5]. The matrix also lists, per run, **SHA-256 digests** of the token ids, of the per-step fingerprints, of the build and of the engine source, so that 17 runs can be compared at a glance [2, 5].

The reference for every inference identity result is a set of **signed H100 NVL records** made on November 9, 2026: 17 full-suite records and one 32-token record [2]. Only the build label and build SHA-256 are expected to differ when a different build reproduces them [5, 6].

### 4.1.5 Comparator setup

Each engine is run at its best working mode, and the setup is stated as a plain fact.

- **November 9:** vLLM 0.32 in normal mode with the same prompts and sampling settings. Its sequence matches are reported against its own H100 run, not against LuxiEdge. The tested vLLM int8 configuration did not run on compute capability 12.0 (RTX PRO 6000, RTX 5090) [2].
- **November 24 to 25:** vLLM 0.34.0 with the same 8-bit file, in normal mode and in batch-invariant mode, on the same machines as LuxiEdge [17, 19].

### 4.1.6 Run counts and repeat rules

| Result | Runs | Source |
|---|---|---|
| November 9 full suite, nine GPU types | One run per GPU at 32 in flight; a second run at 64 or 128 in flight on six GPUs (not run on H200 or RTX PRO 6000; RTX A6000 ran out of memory at 128); one-job checks on every GPU. 282 signed records in total | [2] |
| November 10 package tests | RTX A6000 (1.0.1) and RTX 5090 and A40 (1.0.0): one full suite each; 32-token replay twice on the RTX A6000 and twice on a sandbox CPU | [2, 3, 4] |
| November 30 ten-GPU package full suites | One full suite per GPU type (ten GPU types, plus a second RTX 3090 host); vLLM one run per setting | [5] |
| December 7 package 1.0.2 tests | One full suite and one 32-token replay on one RTX 3090; temperature-0 prompts run twice | [2, 3] |
| November 29 driver and CUDA matrix | 17 runs of the 32-token replay on 9 pods, one run per setting | [5] |
| November 29 full suites | Two: RTX 3090 on driver 595.112.07 and RTX 3090 on driver 580.65.06, on different hosts | [5, 6] |
| November 25 32B speed comparison | Medians of 3 runs on 4 and 2 GPUs; average of 2 runs on 1 GPU; vLLM batch-invariant one run each | [17, 19] |

**Repeat rules.**

- **Identity results.** An identity result is one comparison of a complete run against a signed reference. A single differing token or fingerprint is a failure; there is no tolerance and no averaging [2, 3].
- **Performance results.** A performance difference is reported only if it holds across three repeats and lies outside run-to-run noise. A result that fails this rule is not reported (a rule set by the author, November 29, 2026). Speed figures are labelled as single runs, medians or averages exactly as measured [17, 19].
- **Timings in identity tests are not benchmarks.** Wall times printed by the replay package are single runs, with model load reported separately; they are not speed results [2, 3, 6].

For the November 25 32B speed test the rule was written down before the runs: report every run and the medians; call LuxiEdge faster on a machine only if every LuxiEdge run beats every vLLM normal-mode run on that machine, slower only if every run is below, and otherwise about equal, within run-to-run spread (LuxiEdge internal record, available on request). The 1-GPU arm of that test is an average of 2 runs, and Section 5.8 states this next to the figure.

## 4.2 Verification: how a third party checks the receipts

Every result above is published as **signed records** in the public LuxiDemo repository, with a **standalone offline verifier**. Checking them needs Python 3.9 or newer and PyNaCl; no GPU, no model and no LuxiEdge software [1, 2].

**Records and keys.** Each record is signed with Ed25519. The November 9 records are signed with the benchmark key, whose public half is published: `42bb6bccd2bc7d0570b44d5e068971707a704a26e8cb0294b9df12f23fdfe418`. The private key is not published. Records made by the public replay package are signed with a key created by each installation, and the public key travels in the record [2, 3, 5].

**The checks a third party runs, in order** [2, 3]:

1. **Integrity:** `sha256sum -c SHA256SUMS` in the evidence folder, and again inside each extracted record archive.
2. **Signature:** `luxi_verify.py verify <record> --trusted-key <key>`. Exit 0 if the record verifies against the trusted key; exit 1 otherwise.
3. **Identity, full suite:** `luxi_verify.py compare-dirs reference <records>` reports jobs, answers and tokens on each side and lists every mismatch.
4. **Identity, 32-token replay:** `luxi_verify.py compare <record A> <record B>`.
5. **Tamper test:** `luxi_verify.py tamper-test <record> --trusted-key <key>` edits a copy of the record and confirms the verifier rejects each edit.

**What the tamper test covers.** Re-run on November 29, 2026 on the November 9 reference record `bundle_a4-math500-090.json`: changing one generated token id, one per-step fingerprint, one prompt token, the seed inside the signed record, the seed in the job only, or the temperature in the job only; dropping the last generated token; a forgery that changes a token, recomputes every hash and re-signs with a new key; and checking an untouched record against a wrong trusted key were all rejected, while the untouched record checked against the right key was accepted [2]. The public replay package runs the same tests on every machine where it is installed [2, 3, 17]. On the sandbox CPU, one fingerprint in the shipped November 9 reference was also changed on purpose; the replay failed with "NO MATCH" at step 5, and passed again once the file was restored [2, 3].

**What we re-checked for this paper (November 29, 2026)** [2, 3, 5, 6]:

| Check | Result |
|---|---|
| `sha256sum -c` in the November 9 folder | 163 of 164 OK; README.md fails because it was edited on November 20 after the sums were written (fixed December 8, 2026: now 164 of 164) [2, 18] |
| `sha256sum -c` in the November 29 matrix folder | 189 of 189 OK |
| `sha256sum -c` in the November 29 driver-580 full-suite folder | 28 of 28 OK |
| `sha256sum -c` in the November 10 package 1.0.1 folder | 107 of 107 OK |
| Signature of `bundle_a4-math500-090.json` with the benchmark key | verified (exit 0); wrong key rejected (exit 1) |
| `compare-dirs` of the RTX 3090 November 9 records against the H100 NVL reference | 17 of 17 jobs, 136 of 136 answers, 546,114 of 546,114 tokens identical, no mismatches |

An earlier read-only audit on the same day reported 27 of 27 reference and 32-token records verifying, and `compare-dirs` at 136/136 on 15 of 15 run directories [2].

**Re-run on December 8, 2026** against the LuxiDemo main branch at commit 6544038 (the November 9, November 10, November 29 and SGP4 evidence folders are unchanged from commit 9e49faf; the Dorado folder, the November 30 folder and the December 7 folder were added after it): every `sha256sum -c` count above was the same except the November 9 folder (the November 9 folder 164 of 164 (it was 163 of 164 until its README hash line was refreshed in commit 6544038 on December 8), the matrix folder 189 of 189, the driver-580 folder 28 of 28, the package 1.0.1 folder 107 of 107, the package 1.0.0 folder 114 of 114, the SGP4 folder 16 of 16), and the November 30 folder passed 160 of 160 and the December 7 folder 62 of 62; 172 of the November 9 folder's records (the 17-job full-suite records and the 32-token records for each GPU type) all verified with the benchmark key; the tamper test on a November 9 reference record rejected all nine edits and accepted the untouched record; the output tokens of all nine November 9 GPU types hash to the same value (136 answers, 546,114 tokens); the 17 matrix runs on 9 pods, 8 GPU models and 3 drivers all match the signed November 9 H100 NVL short record; the replay demo 1.0.1 and 1.0.2 tarballs re-hashed to `c2114aa7...c5c8b3` and `e5659869...8401a` through their pinned links, and all 60 shipped files of 1.0.2 passed its `SHA256SUMS`; and the GPU-sum `verify.sh` passed on the public release data (result hash `b952a970e4ad4440`) [1].

**What verification does and does not show.** A signature shows which key signed a record, not which machine ran it; device names in records are what each machine reported. Reproduction is the separate check: identical token ids and fingerprints from an independent run. Identical answers say nothing about whether an answer is correct [2, 16, 17].

**Reproduce it yourself.** The public replay package 1.0.1 (tarball SHA-256 `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3`) lets anyone run the 32-token replay on an NVIDIA GPU or a CPU, and the full suite on a GPU with at least 22 GB of memory, and compare against the signed November 9 records (Section 11) [2, 3, 19]. A methods note on the November 9 test is public at Zenodo, DOI 10.5281/zenodo.24405251 [2].

## 4.3 The engine, at the level of the public patent summary

The LuxiEdge Inference Engine is built on the method of U.S. Patent No. 12,824,439 (issued December 8, 2026): the computation is converted to an exact instruction set before execution, and each run executes statelessly [26; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439]. Nothing more about the engine is described in this paper.

## 4.4 Methods for the other workloads, in brief

Each of these is reported in Section 6 with its own scope. The methods are given here at the level already public.

- **Haplotastic (genomics):** errors counted as missed plus false calls with hap.py vcfeval against GIAB v4.2.1, whole genome, PASS calls. HG002 was held out and scored once against a bar committed in advance; each HG003 and HG004 chromosome was scored by a model that never saw it. Timed from start to final VCF on one RunPod pod type; GATK 4.6.2.0 timed on the same pod type [20].
- **LuxiQuant Risk State Engine:** incremental state is compared with a fresh rebuild of the same final matrix at fixed checkpoints (192 in the Deribit replay); GPU tile authentication is timed against CPU hashing of the same state and the roots are compared [21].
- **Orbital (SGP4):** output hashes compared across platforms on published grids (jax100, starlink-382a419) and on a 15,940-object catalog; the x86 platform was emulated (qemu) [7, 22].
- **Catastrophe (Oasis):** the public PiWind model run repeatedly, counting distinct output hashes; an extreme-TIV stress test compared with an exact reference [8, 23, 35].
- **Edge (exact sum):** a sum of 10 million synthetic float32 values compared with the correctly rounded exact total, and the output hash compared across platforms [9, 24].
- **LuxiPhase:** a synthetic 8-GPU test measuring summed GPU-board power and throughput, described with its limits in Section 7. It is a hypothesis with initial evidence; how the load was shaped is not described [12].
- **LuxiSite and MumbleLang:** capabilities in development; no results and no methods are reported.

## 4.5 Known limits of the method

- Internal measurements on one cloud provider. No third party has run these tests yet [2].
- One run per setting in the driver and CUDA matrix. The same card on two drivers was seen for one card, the RTX 3090, on two different hosts [5, 6].
- Driver 550.144.03 (L40S, one 32-token run) is below the package's stated 570 minimum and is not supported [5].
- Drivers are not recorded in the public November 9 files [2, 5, 6].
- The 7B and 32B GPU-count records are LuxiEdge internal records, not yet in the public evidence repository, and the 32B run has no signed reference [1, 17, 19] (LuxiEdge internal record, available on request).
- The November 9 folder's `SHA256SUMS` fails on README.md until it is regenerated [2, 18].

## 4.6 What we do not disclose, and why

**Withheld**:

- **Engine internals:** kernel designs, fusion, tiling and geometry, reduction and combine order, numeric formats and precision splits, pad rules, planner thresholds, and library choices beyond the "cuBLAS" label the public package prints.
- **Receipt construction:** what is hashed, in what order, with what domain tags; the record schema; how a per-step fingerprint or step Merkle root is formed. Records are published for verification; their construction is not explained.
- **Engine lineage and component names** that map to the method, and private repository names, branches and paths.
- **Signing keys** (private halves), source code, private harnesses and build flags beyond what the public READMEs already print.
- **LuxiPhase** load-shaping parameters, sharding or placement schemes and scheduling or coordination logic.
- **LuxiSite and MumbleLang** architecture, implementation parameters, formats and control logic, and any numbers beyond what is already public.
- **Patent strategy:** claim counts, claim charts, continuation and related filings.

**Why.** The paper's purpose is to show what the technology does and why it matters, and to let anyone check the results. Neither needs the mechanism. The results can be checked end to end without it: the records, the verifier, the reference and the replay binary are public, and a mismatch would show regardless of how the engine works. The mechanism is the company's core intellectual property; the patented method is described by its public summary, and the implementation details that make it practical are trade secrets. Withholding the how does not weaken the evidence, because none of the checks in 4.2 depends on trusting LuxiEdge's account of its internals.

**What this costs the reader.** Without the mechanism, a reader cannot judge why the results hold, only that they held on the machines tested. That is why every result carries its scope, and why untested machines, models and settings are never claimed (Section 3).

---

# Section 5. Results I: inference across GPUs, CPUs, drivers, CUDA builds and GPU counts

This section reports what the LuxiEdge Inference Engine reproduced, on which machines, and where each result stops. Section 4 describes how the tests were run and how to check them. Every table is labelled with its build and date, results from different builds or dates are never merged, and every row says whether it is the full 136-answer suite or the 32-token replay. All results are internal measurements on rented machines from one cloud provider, RunPod, unless a row says otherwise, and no third party has run them yet [2]. Identical output shows that a computation was reproduced, not that an answer is correct [17].

Model in every table: `RedHatAI/DeepSeek-R1-Distill-Qwen-7B-quantized.w8a8` (revision `925259de674c80799e9455bfcd2bf50f999022cb`), except the 32B rows in Table 4 [2].

## 5.1 Table 1. November 9, 2026: nine GPU types, per-machine builds, full suite

Frozen engine v27 (source SHA-256 `795c7173…`), compiled on each machine for its own GPU. Workload: the full suite, 17 problems by 8 sampled answers (136 answers, not 136 distinct questions), temperature 0.6, top-p 0.95, up to 16,384 new tokens, 32 answers in flight. Reference: the 17 signed H100 NVL records [2, 18].

| GPU | Full suite vs signed H100 NVL reference | Qwen gate (92 outputs) | Host CPU, 32-token replay |
|---|---|---|---|
| H100 NVL (reference machine) | 136/136 answers, 546,114 tokens | 92/92 | AMD EPYC 9654: identical |
| H200 | 136/136, 546,114 | 92/92 | Intel Xeon Platinum 8568Y+: identical |
| A100 SXM 80GB | 136/136, 546,114 | 92/92 | AMD EPYC 7742: identical |
| RTX PRO 6000 Blackwell Server Edition | 136/136, 546,114 | 92/92 | AMD EPYC 9355: identical |
| RTX A6000 | 136/136, 546,114 | 92/92 | Intel Xeon Gold 6342: identical |
| A40 | 136/136, 546,114 | 92/92 | Intel Xeon Gold 6342: identical |
| RTX 5090 | 136/136, 546,114 | 92/92 | AMD EPYC 9654: identical |
| RTX 4090 | 136/136, 546,114 | 92/92 | AMD EPYC 7352: identical |
| RTX 3090 | 136/136, 546,114 | 92/92 | AMD EPYC 7452: identical |

"Identical" means every generated token id and every recorded per-step logit fingerprint matched [2]. All 282 signed records from this test verified with the benchmark key on November 10, 2026 [2, 3]. On November 29, 2026 we re-ran the public verifier on the RTX 3090 records: 17/17 jobs, 136/136 answers and 546,114/546,114 tokens identical, no mismatches [2].

**Limits next to this result.** One cloud; single runs; per-machine builds, so a new binary does not inherit this result [2]. The NVIDIA drivers used on November 9 are not recorded in the public files [2, 5, 6]. The folder's `SHA256SUMS` fails on README.md, which was edited on November 20 after the sums were written; every other file checks [2, 18]. The records were recovered on November 10 from the working storage of the session that ran the test and added unchanged [2, 3].

## 5.2 Answers in flight, single answers and load

The same November 9 test also varied how many answers ran together [2, 3]:

| GPU | 64 or 128 answers in flight vs reference | One-job checks (`b1`, `b1w`) |
|---|---|---|
| H100 NVL | 128 in flight: 136/136, 546,114 | identical |
| A100 SXM 80GB | 128: 136/136, 546,114 | identical |
| RTX 5090 | 64: 136/136, 546,114 | identical |
| A40 | 64: 136/136, 546,114 | identical |
| RTX 4090 | 64: 136/136, 546,114 | identical |
| RTX 3090 | 64: 136/136, 546,114 | identical |
| RTX A6000 | none: ran out of memory at 128 | identical |
| H200 | not run | identical |
| RTX PRO 6000 Blackwell Server Edition | not run | identical |

- On the RTX 4090 and RTX 3090 the engine paused and resumed answers under memory pressure (61 times at 32 in flight, 259 to 264 times at 64) and still matched [2].
- The Qwen gate ran its 92 outputs under six conditions, including alone and in batches of 16 and 64, and all nine gate files carry identical token ids and per-step fingerprints [2].
- **Together versus individually, November 13, 2026.** 17 requests processed simultaneously (all 17 in flight at once) gave byte-identical outputs to the same 17 requests processed one at a time, on each of four GPU models: H100 SXM 80GB, RTX PRO 6000 Blackwell Server Edition, A100 SXM 80GB and RTX 4090. The outputs were also identical across the four GPUs. Workload: Llama-3-8B-Instruct w8a8, 17 problems (4 from AIME 2024 and 13 from MATH-500), temperature 0.6, top-p 0.95, up to 4,096 new tokens, 5,001 generated tokens per run. Scope: one run per GPU model, plus two repeats of both arms on the RTX PRO 6000 that also matched; internal measurement on one cloud (LuxiEdge internal record, available on request).
- On one A40, a single process served 1,502 calls with 1,239 checks and zero mismatches. This is a process-scoped check, not a fault-free guarantee [2, 16].

**For comparison, from the same day.** vLLM 0.32 in normal mode, run with the same prompts and sampling settings, was compared with its own H100 NVL run, not with LuxiEdge. On the same H100 NVL, capping vLLM at 32 answers in flight changed 77 of its 136 answers. Measured against vLLM's own H100 run, the per-GPU column in the public README reads 135/136 for the H100 NVL and H200 rows and 0/136 for the A100 SXM, RTX A6000, A40, RTX 4090 and RTX 3090 rows. The tested vLLM int8 configuration did not run on the RTX PRO 6000 or RTX 5090 (compute capability 12.0). Different sequences do not establish accuracy errors [2].

**Limits next to this result.** One run per in-flight setting; three GPU types have no larger-batch result. These are answers-in-flight results for this workload on this build; no claim is made for other batch shapes, models or builds.

## 5.3 Table 2. November 10, 2026: the public replay package (one prebuilt binary)

Releases 1.0.0 and 1.0.1 of the public replay package ship the same engine files (build SHA-256 `9f7931d9…6694`) compiled from the same v27 source. This is a different build identity from Table 1 and does not inherit its result [2, 3, 4].

| Machine | Release | Driver | Full suite vs signed H100 NVL records | 32-token replay |
|---|---|---|---|---|
| RTX 5090 | 1.0.0 | 595.91.07 | 136/136, 546,114 tokens | twice, identical |
| A40 | 1.0.0 | 595.91.07 | 136/136, 546,114 | twice, identical |
| AMD EPYC 7543 (host of the RTX 5090 pod) | 1.0.0 | n/a | not run | identical |
| Intel Xeon Gold 6342 (host of the A40 pod) | 1.0.0 | n/a | not run | identical |
| Sandbox VM, x86_64, not RunPod (CPU model not exposed) | 1.0.0 and 1.0.1 | n/a | refused by design (CPU path is replay only) | twice per release, identical |
| RTX A6000 | 1.0.1 | 595.91.07 | 136/136, 546,114; also identical job by job to its own November 9 records | twice, identical |
| Intel Xeon Gold 6342 (host of the RTX A6000 pod) | 1.0.1 | n/a | not run | identical |

The RTX 5090 and A40 full suites are also identical to each other, job by job, and all ten pairs among the five release 1.0.0 short-replay records are identical [3, 4]. The release 1.0.1 short-replay records are identical to the 1.0.0 records and to the nine November 9 host-CPU records [2, 3].

**Limits next to this result.** One run per machine for the full suite. Release 1.0.0 could check the 32-token replay only against the first 16 hex digits of the November 9 step Merkle root, because the full November 9 short record had not yet been recovered; release 1.0.1 checks the whole signed record [2, 3, 4]. Records made by the package are signed by a key created on each installation, not the benchmark key [2, 3].

## 5.4 Table 3. November 29, 2026: driver and CUDA-build matrix, 32-token replay

The public replay package 1.0.1, unchanged, ran the 32-token replay 17 times on 9 rented pods covering 8 GPU models, 3 NVIDIA driver versions and 3 PyTorch CUDA builds [5].

| Pod | GPU | Driver | PyTorch build(s) run | Matches signed Nov 9 H100 NVL record |
|---|---|---|---|---|
| 3090 | RTX 3090 | 595.112.07 | cu126, cu129, cu130 | yes, 3 of 3 |
| 3090c | RTX 3090 | 580.65.06 | cu129 | yes |
| 4090 | RTX 4090 | 595.112.07 | cu126, cu129, cu130 | yes, 3 of 3 |
| 5090 | RTX 5090 | 595.112.07 | cu129 | yes |
| a40 | A40 | 595.112.07 | cu126, cu129, cu130 | yes, 3 of 3 |
| a6000 | RTX A6000 | 595.112.07 | cu129 | yes |
| a100pcie | A100 80GB PCIe | 595.112.07 | cu126, cu129, cu130 | yes, 3 of 3 |
| l4 | L4 | 595.112.07 | cu129 | yes |
| l40sc | L40S | 550.144.03 | cu129 | yes |

All 17 runs produced the same 32 token ids, the same per-step logit fingerprints and the same step Merkle root, `158ee5ae768cb633afeb89d288642651d0bedada58c0603a57abfd1620a66e6d`, which equals the root in the signed November 9 H100 NVL record. Every record's signature verified, and the token-id SHA-256 and per-step-fingerprint SHA-256 each have a single value across all 17 rows. The 17 runs used 8 different host CPU models [5]. The folder's `SHA256SUMS` checks 189 of 189 [5].

**Limits next to this result.**
- 32 tokens is a short test: one prompt per run and one run per setting. This is not the full suite [5].
- Same card on two drivers: the RTX 3090 only, on two different hosts. Every other card was seen on one driver [5, 6].
- Driver 550.144.03 (L40S, one run) is below the package's stated 570 minimum. It matched, but it is not recommended or supported [5].
- The CUDA axis is the PyTorch 2.13.0 build the package loads (with its cuBLAS and cuDNN), not the system CUDA toolkit. cu129 is the pinned build; cu126 and cu130 are unsupported variants swapped in on purpose and ran on four of the eight GPU models; cu128 was not run because no matching wheel was available [5].
- Not obtained in this matrix: driver 570.x, H100, A100 SXM, or any driver older than 550; the renter cannot choose the host driver [5]. The November 30 full-suite test (Section 5.5a) later covered H100 SXM, H100 NVL and A100 SXM on driver 595.112.07, and an RTX 3090 on driver 580.126.09.

## 5.5 The RTX 3090 on two drivers: full suite

To extend the driver axis beyond the 32-token replay, the full suite was run with package 1.0.1 on two RTX 3090 pods on November 29, 2026 [2, 3, 5, 6]:

| | Run 1 | Run 2 |
|---|---|---|
| Driver | 595.112.07 | 580.65.06 |
| PyTorch build | 2.13.0+cu129 (pinned) | 2.13.0+cu129 (pinned) |
| Host CPU | AMD EPYC 7763 | AMD Ryzen Threadripper PRO 5995WX |
| Full suite vs signed Nov 9 H100 NVL records | 136/136 answers, 546,114 tokens, 17/17 jobs | 136/136 answers, 546,114 tokens, 17/17 jobs |
| Own records verify | yes | yes |

Because both runs match the same reference, they match each other. The second folder's `SHA256SUMS` checks 28 of 28 [6].

**Limits next to this result.** One card model, on two different hosts, so the host changed as well as the driver. Pinned cu129 only. Driver 580.65.06 is not the 580.159.x of an earlier published run on a different build. No H100 and no 570.x driver [6].

## 5.5a Table 3a. November 30, 2026: the public package, full suite, ten GPU types

The public replay package 1.0.1, unchanged and installed fresh on each pod from the public download, ran the full suite (`full-suite --device gpu`, 32 answers in flight, PyTorch 2.13.0+cu129) on one GPU per pod, one run per GPU type, RunPod. Each run was compared with the 17 signed November 9 H100 NVL records [47].

| GPU | Compute capability | Driver | Full suite vs signed Nov 9 H100 NVL records |
|---|---|---|---|
| A40 | 8.6 | 595.112.07 | 136/136 answers, 546,114 tokens |
| RTX 3090 | 8.6 | 580.126.09 | 136/136, 546,114 |
| RTX 3090 (second host) | 8.6 | 580.65.06 | 136/136, 546,114 |
| A100 SXM4 80GB | 8.0 | 595.112.07 | 136/136, 546,114 |
| L4 | 8.9 | 595.112.07 | 136/136, 546,114 |
| L40S | 8.9 | 595.112.07 | 136/136, 546,114 |
| RTX 4090 | 8.9 | 595.112.07 | 136/136, 546,114 |
| H100 80GB HBM3 (SXM) | 9.0 | 595.112.07 | 136/136, 546,114 |
| H100 NVL | 9.0 | 595.112.07 | 136/136, 546,114 |
| RTX 5090 | 12.0 | 595.112.07 | 136/136, 546,114 |
| RTX PRO 6000 Blackwell Server Edition | 12.0 | 595.112.07 | 136/136, 546,114 |

Because every run matched the same reference, all 45 pairs among the ten GPU types are identical. Before this test the package full suite had run on the RTX A6000, RTX 5090, A40 and RTX 3090 (Table 2 and Section 5.5); this test adds the L4, L40S, RTX 4090, A100 SXM, H100 SXM, H100 NVL and RTX PRO 6000. Records made by the package are signed by a key created on each pod, not the benchmark key.

**vLLM in the same test.** vLLM 0.34.0 in batch-invariant mode (`VLLM_BATCH_INVARIANT=1`), on the same 8-bit model file and the same 17 problems by 8 answers, ran on five of the ten GPU types. Its answers matched within the Ampere cards (A40, RTX 3090, A100) and within the Hopper cards (H100 SXM, H100 NVL), and 0 of 136 matched between the two families; the first differing token had a median position of 56. It did not start on the Ada cards (L4, L40S, RTX 4090) or the Blackwell cards (RTX 5090, RTX PRO 6000) with this model. The two engines use different random seeds per answer, so the comparison is each engine against itself across GPUs, not LuxiEdge against vLLM [47].

**Limits next to this result.** One run per GPU type, one model, one cloud, single-GPU pods only. Drivers were whatever the hosts had: 595.112.07 on nine pods, 580.126.09 and 580.65.06 on the two RTX 3090 hosts. The vLLM results are for vLLM 0.34.0 with this 8-bit model only; another model format could behave differently on Ada and Blackwell. The throughput figures in the folder README are not a like-for-like speed test (32 answers in flight for LuxiEdge, all 136 at once for vLLM) and are not reported here.

The records are on the main branch of the public LuxiDemo repository (merged December 7, 2026, pull request #18; pinned here to main commit 6544038). On December 8, 2026 the folder's SHA256SUMS passed on all 160 listed files, the 187 signed records (17 per run, 11 runs) verified with each run's own key, the 136 answers of every run hashed to the same value as the signed November 9 H100 NVL records, and the vLLM table above was recomputed from the published token files (5 runs, 505,928 tokens on each Ampere card and 518,939 on each Hopper card).

## 5.5b Table 3b. December 7, 2026: replay package 1.0.2, one RTX 3090

Release 1.0.2 of the public replay package, installed clean from the tarball (SHA-256 `e565986948504bbab456e794e17b30748cac0d5141dacdebe37640e47ec8401a`, pinned link https://github.com/RegularJoe-CEO/LuxiDemo/raw/ab2ed96ae655991ba69ff080e5ffad0db5d6400a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.2-linux-x86_64.tar.gz), ships the same engine files as 1.0.1 (56 of 60 shipped files byte-identical; the build SHA-256 `9f7931d9…6694` is unchanged). The four files that differ are the build information file, the license text, the README and the command-line front end. The test machine was one RunPod RTX 3090 pod, driver 595.112.07 [48].

| Test | Result |
|---|---|
| `demo --device gpu` (32-token replay) | Same token ids and per-step fingerprints as the signed November 9 H100 NVL record |
| `full-suite --device gpu` | 136/136 answers and 546,114 tokens identical to the signed November 9 H100 NVL records; own records verify |
| Eight public prompts at temperature 0, run twice | All 8 jobs ended at an end-of-sequence token (172 to 611 tokens each, 2,722 in all); both runs identical in every token id and fingerprint |
| The same eight prompts written as top-1 jobs | Identical to the temperature-0 runs: temperature 0 is run as greedy (top-1) decoding |

On December 8, 2026 the 24 signed records in the folder (8 jobs in each of the three runs) verified with the key the folder publishes, and the token outputs of the three runs were identical. **Limits next to this result.** One GPU type, one pod, one day. The full suite ran on the first build of 1.0.2, 11 minutes before the final package, which differs from it only in documentation text and two comment or help strings, so the full-suite result is for that first build. The folder publishes the full-suite result file and log but not its 136 signed records, and its `SHA256SUMS` (62 files) passes. A separate test on 32 third-party prompts is not published and is not reported here. Identical output says nothing about whether an answer is correct: at temperature 0 the model answered "Sydney" to "Name the capital of Australia", the same on every run.

## 5.6 Table 4. GPU count: one model split across several GPUs

| Date | Model | Setups | LuxiEdge result | vLLM 0.34.0, same 8-bit file | Record status |
|---|---|---|---|---|---|
| Nov 24, 2026 | R1-Distill-Qwen-7B w8a8, full suite | 1, 2 and 4 A100; 1 and 2 H100 | 136/136 identical on every setup (546,114 tokens, every step's fingerprint), equal to the signed Nov 9 H100 NVL record | 0/136 the same across those setups, in normal and in batch-invariant mode (batch-invariant repeated itself on one fixed setup) | LuxiEdge internal record, one run per setup; not yet in the public evidence repository |
| Nov 25, 2026 | R1-Distill-Qwen-32B w8a8, 64 answers (8 problems by 8 samples), temperature 0.6, up to 4,096 new tokens | 1, 2 and 4 A100 SXM4 80GB with NVLink | 64/64 byte-identical across 1, 2 and 4 GPUs (tokens and per-step fingerprints) | 0/64 identical between any two GPU counts, normal and batch-invariant | LuxiEdge internal record; 8 LuxiEdge runs across the three GPU counts, all identical to a LuxiEdge 4-GPU reference run; no signed reference for this model |

Sources: [16, 17, 19] (LuxiEdge internal record, available on request).

Both rows were checked against the raw run files on December 8, 2026. For the 7B row, the outputs of all five setups match the signed November 9 H100 NVL record: 136 of 136 answers, 546,114 tokens and every step's fingerprint; the 1-GPU setups are reruns after a first attempt ran out of memory. The 32B row is an identity result between GPU counts on one cloud, not a receipt-backed result against a signed reference (LuxiEdge internal record, available on request).

## 5.7 CPUs: 32-token replay only

Seven CPU models, the host CPUs of the November 9 GPU pods, each ran two small Qwen checks and the 32-token replay with the November 9 per-machine builds [2, 19]:

| CPU model | Small Qwen checks | 32-token replay vs H100 NVL record |
|---|---|---|
| AMD EPYC 9654 | 2/2 | identical |
| AMD EPYC 7742 | 2/2 | identical |
| AMD EPYC 9355 | 2/2 | identical |
| AMD EPYC 7352 | 2/2 | identical |
| AMD EPYC 7452 | 2/2 | identical |
| Intel Xeon Platinum 8568Y+ | 2/2 | identical |
| Intel Xeon Gold 6342 | 2/2 | identical |

With the public package (Table 2), the 32-token replay was also identical on an AMD EPYC 7543, an Intel Xeon Gold 6342 and a sandbox VM whose CPU model is not exposed [2, 3, 4].

**Limits next to this result.** The CPUs did not run the full 136-answer suite; never read this as "136 answers on CPU" [17, 19]. Two pairs of November 9 pods shared a CPU model, which is why nine pods give seven models [2, 3].

## 5.8 Speed, with its scope

Speed is reported only for the tests below. The results above are about identity; this subsection is about throughput. Output tokens per second, internal measurements on one cloud (RunPod), timers exclude model loading and warm-up [16].

**32B, November 25, 2026.** DeepSeek-R1-Distill-Qwen-32B w8a8, 64 answers, 1, 2 and 4 A100 SXM4 80GB, same machines for both engines, vLLM 0.34.0 [16, 17, 19]:

| GPUs | LuxiEdge | vLLM normal mode | LuxiEdge vs vLLM normal | vLLM batch-invariant mode (one run each) | LuxiEdge vs batch-invariant |
|---|---|---|---|---|---|
| 4 | 2,556 (median of 3 runs) | 2,479 (median of 3) | 3.1% faster | 2,111 | 21% faster |
| 2 | 1,795 (median of 3) | 1,783 (median of 3) | 0.7% faster | 1,669 to 1,673 | 7.7 to 8.2% faster |
| 1 | 1,066 (**average of 2 runs**) | 1,045 (**average of 2 runs**) | 2.0% faster (**two-run average; an exception to the three-repeat rule**) | 1,039 to 1,042 | 2.4 to 2.5% faster |

- In normal mode, LuxiEdge's slowest run was faster than vLLM's fastest run at every GPU count (4 GPUs: 2,555.6 vs 2,491.5 tokens per second) [16].
- Equal-length check, 2 GPUs, every answer run to the full 4,096 tokens so both engines write the same number of tokens: LuxiEdge 2,035, vLLM normal 1,897, vLLM batch-invariant 1,835 tokens per second (one run each, same machine) [16] (LuxiEdge internal record, available on request).
- The engines write different numbers of tokens because their sampled answers differ (LuxiEdge wrote 187,526 in every run). On 1 GPU, one vLLM normal run finished sooner (173.2 s vs 175.9 s) while writing fewer tokens [16].
- Accuracy is not a claim: LuxiEdge answered 46 of 64 correctly and vLLM 44 to 50 across runs, which is run-to-run noise at this size [16].

**What this does and does not show.** On the 32B test, LuxiEdge was a little faster than vLLM normal mode and clearly faster than its batch-invariant mode, while giving the same answers at every GPU count. The result is not generalized to other models, GPUs or settings, and the LuxiEdge Inference Engine is not presented as a production replacement for vLLM.

**Run counts.** The 4- and 2-GPU figures are medians of 3 runs per engine. The 1-GPU arm is an average of 2 runs per engine; LuxiEdge's slower run (1,066.0) was still above vLLM's faster one (1,057.2). Each vLLM batch-invariant figure is one run, paired with a LuxiEdge run on the same machine (2 GPUs: 1,801.3 vs 1,672.5 and 1,806.6 vs 1,669.1; 1 GPU: 1,067.9 vs 1,042.4 and 1,064.5 vs 1,038.9; 4 GPUs: 2,111 in the same round as the LuxiEdge runs). The equal-length check is one run per engine. The reporting rule was written down before the runs: report every run and the medians, and call LuxiEdge faster only if every LuxiEdge run beats every vLLM normal-mode run on that machine (Section 4.1.6) (LuxiEdge internal record, available on request).

## 5.9 Results reported elsewhere in this paper

Following the outline, these results have their own sections and are not repeated here:

- **Section 6 (Results II):** Haplotastic against GATK (about 6x faster than GATK best practice on one pod type, with its scope); the LuxiQuant Risk State Engine, including about 11.1x faster GPU tile authentication than CPU hashing (the authentication step only, not end-to-end); Orbital SGP4 across Mac, ARM Linux, x86 and an H100 (x86 emulated with qemu; H100 build near-earth only); Catastrophe (Oasis) and Edge results.
- **Section 7:** LuxiPhase, a hypothesis with initial evidence, not a proven result.
- **Section 9:** the open-source footprint, with every merged and under-review pull request and its URL.

---

# Section 6. Results II: scientific and financial workloads

Section 5 reported the inference results. This section reports the same engine on genomics, financial risk state, orbit propagation, catastrophe loss modelling and edge arithmetic, plus two research studies. Each result is stated with its workload, hardware, date, run count and main limit. All are internal measurements unless a row says otherwise; none has been independently validated [16]. Identical output shows a computation was reproduced, not that an answer is correct [17].

## 6.1 Haplotastic: GPU variant calling for genomics

**Workload and setup.** 30x Illumina whole genomes, GIAB samples HG002, HG003 and HG004, one dataset each. One RunPod pod type: NVIDIA RTX PRO 4500 Blackwell GPU, 13.6-CPU limit, $0.72 per hour. Internal measurement, November 23 to 24, 2026 [20].

**Speed and rented cost (one timed run per pipeline, as published).**

| Pipeline | Sample timed | Wall time | Rented pod cost per genome |
|---|---|---|---|
| Haplotastic, start to final VCF (November 24, 2026) | HG002 | 0.667 h (40 min 2 s) | $0.48 |
| GATK 4.6.2.0 best practice | HG003 | 3.86 h | about $2.80 |
| GATK 4.6.2.0 best practice with its CNN filter | HG003 | 6.74 h | about $4.90 |

That is **about 6x faster than GATK best practice** (measured 5.8x) and **about 10x faster than GATK with its CNN filter** (measured 10.1x), on the same machine type [20].

**Errors** (missed plus false calls, hap.py vcfeval against GIAB v4.2.1, whole genome, PASS calls; lower is better) [20]:

| Errors | HG002 | HG003 | HG004 |
|---|---:|---:|---:|
| SNP, Haplotastic | 34,745 | 35,244 | 35,338 |
| SNP, GATK with CNN filter | 38,828 | 39,556 | 38,927 |
| Indel, Haplotastic | 9,760 | 10,134 | 8,766 |
| Indel, GATK with CNN filter | 14,855 | 17,011 | 14,225 |

HG002 F1: SNP 0.9948, indel 0.9908. HG002 was held out and scored once against a bar committed in advance; HG003 and HG004 helped train the models, so each of their chromosomes was scored by a model that never saw that chromosome [20].

**Reproducibility.** Output is byte-identical run to run. Identical output across GPU models (RTX PRO 6000, H200, RTX PRO 4500) was measured on an earlier build on November 4, 2026 and has not been re-measured for this build [20].

**Limits next to these numbers.**
- Speed was timed on two samples of the same type: Haplotastic on HG002, GATK on HG003. In earlier runs with the previous CNN step, Haplotastic took about the same time on both (0.65 h on HG002, 0.66 h on HG003) [20].
- GATK was timed on the same pod type with the same 13.6-CPU limit and may run faster on larger CPU machines [20].
- Three related GIAB samples, one 30x dataset each. Costs are rented pod time only and exclude storage, data transfer and licensing [20].
- GATK is the comparator used; no other variant caller is compared here [20].

**Run counts.** One timed run per pipeline. The about 6x figure is 13,898 seconds for GATK best practice on HG003 against 2,401.6 seconds for Haplotastic on HG002 (5.8x); the about 10x figure is 24,265 seconds for GATK with its CNN filter (10.1x). Haplotastic's 2,401.6 seconds is 0.667 hours, $0.48 of pod time. These are single-run timings [20] (LuxiEdge internal record, available on request).

## 6.2 LuxiQuant Risk State Engine (Risk Runtime v0.4.2)

LuxiQuant maintains a deterministic, authenticated risk state as a scenario-by-position matrix changes. Its guarantee is the State Equivalence Contract (Section 3.3): incremental updates must reach the same numerical state and authenticated result as a fresh rebuild of the same final matrix [21]. Customers keep their models, market data, pricing and methodology; the handoff is a matrix, not the model [21].

**State maintenance** (internal, October 26, 2026, one x86-64 Linux cloud VM, 17 vCPUs, CPU only, v0.4.2 code) [21]:

| Test | Result | Scope |
|---|---|---|
| Single-column update, 1,000 scenarios | Median 1.18 ms at 0.4 GB, 1.27 ms at 4 GB, 1.42 ms at 40 GB | Synthetic matrices; each final state checked against a fresh build |
| Replay of 73,288 public Deribit BTC and ETH option trades (November 5 to 6, 2024) into a 482,000-position by 1,000-scenario matrix (3.86 GB) | Median 1.20 ms per trade; **192 of 192 checkpoints matched a fresh rebuild bit for bit** | Trades are real; the account split and opening positions are synthetic, not a customer portfolio |
| Smaller 1.45 GB replay on an Apple M1 Pro laptop | 192 of 192 checkpoints matched | Same replay design, smaller matrix |
| CPU Rust tests on the v0.4.2 evaluation package | 66 of 66 pass | macOS arm64 and Linux x86-64 |

**GPU authentication, about 11.1x faster than CPU hashing.** On a 1 GB resident risk state, authenticating a 10% scattered update was about 11.1x faster on an NVIDIA H100 NVL than CPU hashing, with matching roots [21]. The internal benchmark record behind the public figure (August 30, 2026, H100 NVL, driver 580.159.03) gives 117 ms on the CPU against 10.6 ms on the H100 with the state already resident on the GPU, roots equal (LuxiEdge internal record, available on request).

**Limits next to this number.**
- **The ratio is for the authentication step only,** not for the Risk State Engine end to end, not for pricing, scenario generation or VaR [21].
- **It is the large-update case.** In the same record, smaller scattered updates gave a much smaller ratio, and for a single tile or a single column the CPU was faster than the GPU (LuxiEdge internal record, available on request).
- **One GPU model.** H100 NVL only; H200 and B200 are unmeasured. The GPU only hashes the state; the CPU computes the totals and tail metrics. The default evaluation binary has CUDA off [21] (LuxiEdge internal record, available on request).

**Run count.** The benchmark code times each workload in one pass and checks that the CPU and GPU roots are equal before it reports, so 117 ms and 10.6 ms are single timed passes. The benchmark record table is the saved output for the 1 GB rows; its rounded timings give 11.0x and the table reports 11.1x (LuxiEdge internal record, available on request).

**Context.** LuxiQuant's commercial face is quantitative-finance risk, with engineering frozen at v0.4. It is not a live-market risk product and does not replace pricing or revaluation [21] (LuxiEdge internal record, available on request). The free LuxiBook option-pricer demo is a separate program and is not evidence for the Risk State Engine [29].

## 6.3 Orbital and Space: SGP4 orbit propagation

**Cross-platform identity.** LuxiEdge's float64 SGP4 produced byte-identical output on macOS arm64, Linux arm64, Linux x86_64 under qemu emulation, and an NVIDIA H100, on two published grids [7, 22]:

| Grid | Output SHA-256 | Platforms |
|---|---|---|
| jax100 | `26eafb2b244fc1d4e24a7f561378774cf934f3976364fd7cc402853975d7175e` | macOS arm64, Linux arm64, qemu Linux x86_64, H100 |
| starlink-382a419 | `42d0ca2ca598dae1553ecfae12ca8204b3dae5ceb67e9afa76e36dcb40a75c09` | same four |

A relaunch on the H100 on October 11, 2026 matched those hashes [7, 22].

**Catalog scale.** On the CelesTrak active catalog, 15,940 objects over 24 hours (1,441 epochs), LuxiEdge's hash `a14f625475a05892277a1a198aacc79aaf18b0192c97326bbe50fcafd31f8fa3` was the same on an Apple M1 Pro (macOS), native Linux arm64 and qemu Linux x86_64 (October 11, 2026). Stock python-sgp4 repeated within each platform, but its hashes differed between platforms; its largest position gap was about 4.2e-8 km [7, 22].

**Comparators.** Stock jaxsgp4 (commit `382a419`), running the same code on the H100 and on a CPU, was not bit-identical: in float64 on 100 satellites at 29 times, 2,701 of 2,900 states differed, with a maximum position difference of about 1.6e-9 km [7, 22]. A separate black-box comparison with SAAL separates run-to-run repeatability from agreement between platforms; SAAL's cross-platform differences were micrometres and are not evidence of inaccuracy [7, 22].

**Limits next to these results.**
- **The x86 result was emulated (qemu Linux x86_64), not run on native x86 hardware** [7, 22].
- The H100 build is near-earth only, and the 15,940-object catalog was not run on it [7, 22].
- No orbital accuracy, flight validation or collision-avoidance claim is made, and no speed claim [7, 22].
- Run counts: the grids were matched on each platform plus one H100 relaunch; the public record does not state further repeats [7, 22].

## 6.4 Insurance and Catastrophe Modelling (Oasis LMF)

**Run-to-run drift.** On the open-source Oasis LMF loss engine (oasislmf 2.5.8) with the public OasisPiWind model, 10 runs across 2 machines (5 runs each on Linux x86-64 and on an Apple M1 Pro running Docker linux/arm64, at 1, 1, 2, 4 and 4 workers): stock Oasis with default settings gave **10 distinct output hashes in 10 runs; LuxiEdge gave 1** (October 12, 2026) [8, 23, 24, 35].

**Extreme-TIV stress test.** On a portfolio 8 times larger with extreme total insured values, every portfolio loss total was checked against an exact, correctly rounded reference: stock totals differed on **5,851 of 6,006**, and LuxiEdge's had no differences [8, 23, 35].

**Size of the drift.** Between stock runs, the largest difference in average annual loss was $12 on $11.19 million, and the largest in a 100- or 250-year exceedance figure was $1,152 on $1.74 billion: about one part in a million, too small to change a pricing or capital decision, but enough to break bit-for-bit audit trails and regression tests [8, 35].

**Upstream fix.** Oasis LMF merged two fixes into main (November 2026) for the reproducibility issue LuxiEdge found and reported; the fixes were written by Oasis maintainers (Section 9) [35, 36, 37].

**Version note.** The 10-versus-1 result was measured on oasislmf 2.5.8. Oasis LMF 2.5.10, released November 26, 2026, includes the maintainer fixes #2243 and #2244; stock 2.5.10 has not been re-tested [38].

**Limits.** Ordinary PiWind values were not checked against an exact reference. No speed claim. This does not validate the Risk State Engine or any customer portfolio [8, 23].

## 6.5 Edge and Robotics

**Exact sum.** A sum of 10 million synthetic float32 dollar values (exact total $499,894,306,221.96): stock GPU sums on an NVIDIA L4 (cuBLAS, CuPy and TensorFlow) each returned the same answer every run, $14,930.04 off. LuxiEdge's result was exact ($0.00), with the same hash on the L4, an x86 CPU and Apple silicon (October 13, 2026) [9, 24].

**Limits.** Synthetic data, one GPU model. This is an illustration of "exact", not a lead result: free libraries also match it [9, 24]. The Edge page also lists verifiable receipts for control math (inverse kinematics, Kalman filtering, tire slip, motor torque, path curvature, lidar distance) as a capability; no measured results for those are reported in this paper [24].

## 6.6 Research studies (not products)

These studies show breadth. They are not commercial products and do not validate the products above [25].

- **Kessler microphysics (atmospheric science).** With identical public float64 inputs from NSF NCAR's LAFT work (Linck, Dennis, Schreck, Stengel and Gagne), LuxiEdge produced bit-identical output hashes across Intel Xeon, Apple M1 Pro and an NVIDIA A100 at nine sizes from 50 to 100,000 columns. Separately, on the same A100 pod, LuxiEdge was 1.9x to 11.5x faster than the published Gemini JAX translation across the GPU timing sizes; that timing is not a cross-platform identity result. The JAX outputs stayed within rounding of the Fortran reference, so this is a reproducibility result, not an accuracy criticism. No affiliation with or endorsement by NCAR or the authors is implied, and the evidence page gives no explicit run date [10, 24, 25].
- **Deterministic-PairHMM (genomics, June 17, 2026).** Stable aggregate PairHMM scores across CPU thread counts and GPU block sizes on GIAB HG002 MHC reads, CPU and NVIDIA H200. DOI 10.5281/zenodo.22152053. It did not test GATK likelihood equivalence [1, 14, 25].

## 6.7 Pointers

LuxiPhase, the power-shape part of LuxiEnergy, is a hypothesis with initial evidence and is reported in Section 7, not here. The open-source pull requests are listed with their URLs in Section 9.

---

# Section 7. LuxiPhase: a hypothesis under development, with initial evidence

## 7.1 Status in one paragraph

LuxiPhase, developed by LuxiEdge, is not a proven result. It is a hypothesis under development. One synthetic test on eight GPUs, run July 20-21, 2026, gave initial evidence that coordinating when GPUs draw power can make their combined draw steadier. That test did not run real inference, did not use the LuxiEdge Inference Engine, and measured GPU board power only. Verification on real inference workloads is planned and has not been done (LuxiEdge internal record, available on request).

## 7.2 The question

Large GPU jobs do not draw power evenly. When many GPUs start and stop heavy work at the same moment, their combined power rises and falls together, and the site has to absorb those swings. LuxiPhase asks whether the same work can be arranged so that the combined draw swings less, at a small cost in throughput, without changing the results the work produces (LuxiEdge internal record, available on request).

LuxiPhase sits in the "shape" layer of LuxiEnergy, the four-layer stack that also includes the LuxiEdge engine (execute), LuxiPak (schedule) and two coordination layers on the roadmap (LuxiEdge internal record, available on request). It is meant to complement the equipment sites already use to absorb swings, such as UPS systems, batteries and power caps. It is not a replacement for them [19] (LuxiEdge internal record, available on request).

## 7.3 Initial evidence: the July 20-21 synthetic 8-GPU test

**Setup.** Eight NVIDIA RTX PRO 6000 Blackwell Server Edition GPUs on one rented pod. Two arms ran the same synthetic GPU workload, a repeating cycle of heavy matrix multiplication and idle time, chosen to stress power draw. Board power on each GPU was read with `nvidia-smi` at 20 samples per second and summed across the eight GPUs, for 72 seconds per arm. In the baseline arm, all eight GPUs ran their busy periods in step. In the LuxiPhase arm, the same work was coordinated across the GPUs. Average summed board power was matched between arms to within 0.9% [12].

**Results.**

| Measure | Baseline (in step) | LuxiPhase arm | Change |
|---|---:|---:|---|
| Standard deviation of summed board power | 694 W | 229 W | about 3x lower |
| Variance of summed board power | | | **9.21x lower** |
| Coefficient of variation (std / mean) | 0.151 | 0.049 | **about 3x lower** |
| Throughput (separate timing run, same eight GPUs) | | | **4.69% lower** |

Sources: variance ratio 9.2065, standard deviations 693.6 W and 228.6 W, coefficients of variation 0.1511 and 0.0494 (ratio 3.06), all from the power run in LuxiEdge's July 2026 test records. Throughput change -4.69% (1,150.5 vs 1,096.6 work units per second) from the timing run in the same records, logged July 20, 2026, 11:33 PM CDT [12].

**How to read it.** The 9.21x figure is a ratio of variances. Variance is the square of the standard deviation, so a 9x drop in variance is about a 3x drop in the size of the swing. The plain measure of swing relative to the average, the coefficient of variation, improved about 3x. Both numbers are correct; the 3x one is the one that describes how much steadier the power looked.

**Limits that travel with every use of these numbers.**

1. **Synthetic workload, not real inference.** The test ran a fixed synthetic matrix-multiplication cycle. No model was served and no inference requests ran [12].
2. **Board power only.** The numbers are summed GPU board power reported by `nvidia-smi`. They are not wall-plug, PDU, rack, feeder or site measurements [12].
3. **Throughput cost was measured in a separate run.** The 4.69% figure comes from a timing run with different settings from the power run (a 90-second window at 10 samples per second, against 72 seconds at 20 samples per second), on the same eight GPUs. In that timing run the in-step baseline sat at the GPUs' power limit, so it is not a power-shape result [12].
4. **One pod, one GPU model, one run per arm, internal.** No repeat runs, no other GPU types, no third-party check.
5. **The LuxiEdge Inference Engine was not part of this test.** It shows that coordinated timing can steady the combined draw of a synthetic load. It does not test the hypothesis in 7.4.

**Other runs in the same records.** An earlier, gentler run on the same pod (lighter duty cycle) logged a larger variance reduction, 120.16x, and a coefficient-of-variation reduction of 10.98x (LuxiEdge internal record, available on request). This paper uses only the harsher run. The same records also contain 16 of 16 ideal-model software gates; those are not GPU runs and are not cited here as GPU evidence (LuxiEdge internal record, available on request).

## 7.4 The hypothesis: exact answers make sharding simpler

Today, a large batch of inference work is often sent to one GPU, or one fixed group of GPUs, partly because moving the same work to different hardware changes the answers. Results computed on a mix of GPUs do not match results computed on one, so mixing them means a reconciliation or re-validation step afterwards.

LuxiEdge's inference results suggest a different approach. On every machine we have tested, the engine has produced the same bytes: 136 of 136 sampled answers on nine GPU types against one signed reference, and identical answers across 1, 2 and 4 GPUs [2, 17, 18, 19]. If that holds for the work in question, a batch could be split across several GPUs instead of being sent to one, and the pieces could be put back together without a reconciliation pass, because each piece is the same as it would have been anywhere else. Splitting the work across GPUs could also give a scheduler more freedom over when each GPU draws power, which is where LuxiPhase's coordination would apply.

That is the hypothesis. It has two parts, and neither has been tested together:

- **Part A (no reconciliation needed):** that sharded results match an unsharded run bit for bit on the workloads in question. The cross-GPU and GPU-count results support the premise for the tested model and settings. They were not sharding experiments of this kind.
- **Part B (steadier power):** that coordinating sharded inference across GPUs steadies the combined board power at a small throughput cost, as the synthetic test did. This has not been tried with inference.

This section states what the approach would do and why exact answers make it possible. How the work would be split, timed or coordinated is not disclosed.

## 7.5 What has not been done

Verification on real inference workloads is planned and has not been done. Specifically, none of the following has been run:

- LuxiPhase coordination on a real inference workload, with any model.
- Sharding a batch across multiple GPUs with the LuxiEdge Inference Engine and checking the result against an unsharded reference.
- Any measurement above GPU board level (PDU, rack, wall or site).
- Repeat runs, other GPU models or third-party measurement of the July synthetic test.

Until those are done, the only supported statement is the one in 7.1: a hypothesis under development with initial synthetic evidence.

---

# Section 8. Capabilities in development: LuxiSite and MumbleLang

LuxiEdge is working on two capabilities beyond the engine results in Sections 5 and 6: **LuxiSite**, load-shaping and phase control for AI power draw, and **MumbleLang**, semantic and structured prompt compression. This section says what problem each addresses, why it matters, where each stands, and what verification would have to show. It describes the capability, not the internals. **No results are reported for either one,** and nothing in this section should be read as a measured claim.

## 8.1 LuxiSite: smoother AI power draw and lower peaks

**The problem it addresses.** Section 2.3.1 set out why AI power draw swings. Synchronized GPU work makes a cluster's total power rise and fall together, so a site's load can "mirror and amplify the power pattern of a single node" instead of averaging out [71]. Researchers warn that swings at the wrong frequencies "can cause physical damage to the power grid infrastructure" [70], and grid bodies have documented large, sudden data-center load changes [72, 73].

**Why it matters.** Data-center power providers have to absorb those swings. Generation can take one minute to 90 minutes to respond to a sudden ramp, repeating transients can stress equipment, and a sudden drop can leave other customers with voltage spikes or sags [71]. Sites handle this today with generation headroom, UPS systems, batteries, power caps and hardware features such as rack-level power smoothing [71]. A steadier load with lower peaks is easier and cheaper to plan for, connect and serve.

**The capability.** LuxiSite is LuxiEdge's load-shaping and phase-control capability. It aims to make AI power draw smoother over time and its peaks lower, and its intended users are data-center power providers and the sites they serve. LuxiSite is about the shape of the power draw over time, not the total amount used.

**How it relates to LuxiPhase.** LuxiPhase (Section 7) addresses the same power-swing problem and is reported there as a hypothesis with initial evidence from a synthetic test. That evidence is about LuxiPhase. It is not evidence for LuxiSite, and this paper does not describe how the two relate internally.

**Status.** In development. No results are reported for LuxiSite in this paper, and none are public.

**What verification would look like.** A credible LuxiSite result would need to show, at minimum:
- **Real AI workloads,** not synthetic load, run with and without LuxiSite on the same hardware, with the workload, model, hardware and dates named.
- **Power measured where the provider sees it:** at the rack, facility or utility meter, not only GPU board power, sampled finely enough to capture fast ramps.
- **The shape metrics a provider cares about,** each reported with and without LuxiSite: peak power, ramp rates, standard deviation and coefficient of variation of power, and behaviour at the frequencies grid sources flag [70, 72].
- **The cost stated next to the benefit:** throughput and latency with and without LuxiSite.
- **Unchanged results:** for workloads run on the LuxiEdge engine, output hashes identical with and without load shaping, checked the same way as Sections 4 and 5.
- **Repeats and records:** at least three repeats per arm, raw logs and checksums published, and ideally a check by a power provider or another independent party.

No LuxiSite measurement is reported in this paper, by design: LuxiSite is described at capability level only. Section 2.3.1 cites public measurements of synchronized training swings and of inference power variation at the GPU level [77].

## 8.2 MumbleLang: semantic and structured prompt compression

**The problem it addresses.** Section 2.3.2 set out why long, loosely structured prompts are costly. People write to AI systems the way they talk, with repetition, hedging, background and implied constraints, and prompts are growing on purpose through techniques such as chain-of-thought and in-context examples, which slows inference and raises cost [76]. Models also use long inputs unevenly: performance often drops when the relevant information sits in the middle [74], and reasoning degrades at input lengths far below a model's technical maximum [75].

**Why it matters.** A prompt that spends context on words that carry little meaning costs compute and time, and makes it easier for the constraints that matter to be missed. Compression is an active research area, and the hard part is keeping the meaning intact; LLMLingua, for example, works to "maintain semantic integrity under high compression ratios" [76].

**The capability.** MumbleLang is LuxiEdge's semantic and structured prompt-compression capability. It turns human requests into a compact structured form that keeps their meaning.

**Status.** In development. No results are reported for MumbleLang in this paper, and none are public.

**What verification would look like.** A credible MumbleLang result would need to show, at minimum:
- **Named inputs:** a public or published set of prompts covering different kinds of request, so others can rerun it.
- **Size, measured with a named tokenizer:** tokens before and after compression.
- **Meaning kept, measured by outcome:** task results with the original prompt and with the compressed prompt, on named models, so any loss shows up as a change in results.
- **Constraints and exact phrases kept:** a check that each stated constraint, and any wording that must survive exactly, is still present after compression.
- **Failures reported:** the cases where compression lost meaning, not only the cases where it worked.
- **A public baseline:** the same tests run against a published prompt-compression method such as LLMLingua [76].
- **Repeats and records:** repeated runs, raw outputs published, and the model versions and settings named.

No MumbleLang measurement is reported in this paper, by design: MumbleLang is described at capability level only.

## 8.3 What this section does not say

It gives no architecture, formats, tag sets, control logic, timing, scheduling or other implementation parameters for either capability, and no numbers, because none are public. It makes no claim that either capability has been tested, deployed or adopted by anyone. When results exist, they will be reported to the same standard as Sections 5 and 6: workload, hardware, dates, run counts and limits next to every number.

---

# Section 9. Open-source footprint

LuxiEdge's work on reproducibility shows up outside its own products in three ways: fixes merged into other people's open-source projects, changes still under review, and public reports of run-to-run or cross-platform differences in widely used scientific software. Each entry below says what the contribution was and why it matters. Upstream projects are described as they describe themselves. Nothing here means any of these projects uses, adopts or endorses LuxiEdge.

## 9.1 Merged upstream

| Project | Pull request | Status (checked Dec 8, 2026) | What it contributed | Why it matters |
|---|---|---|---|---|
| guided AlphaFold | [#4](https://github.com/sai-advaith/guided_alphafold/pull/4) "Fix missing sequence_types argument in NMR structure output" | Merged July 27, 2026, 4:15 AM CT | A bug fix so NMR structure output receives the argument it needs | Protein-structure researchers get output that writes correctly |
| guided AlphaFold | [#5](https://github.com/sai-advaith/guided_alphafold/pull/5) "Add opt-in SHA-256 run receipts for reproducibility verification" | Merged July 27, 2026, 4:15 AM CT | Optional SHA-256 run receipts that record the settings and outputs of a run | Two runs can be checked against each other by machine, not by eye |
| Rust-Bio | [#688](https://github.com/rust-bio/rust-bio/pull/688) "fix: initialize PairHMM origin edit distance for global banding" | Merged September 16, 2026, 5:40 AM CT, maintainer approved | A correctness fix: banded global PairHMM alignment skipped its starting cell | A widely used bioinformatics library returns the expected score in that case |
| Rust-Bio | [#690](https://github.com/rust-bio/rust-bio/pull/690) "fix(poa): preserve alignment across graph insertion" | Merged September 16, 2026, 5:59 AM CT, maintainer approved; fixes Rust-Bio issue #641 | A correctness fix: partial-order alignment could reconstruct an alignment from a graph that had already changed | Sequence-graph alignment results stay consistent after new sequences are added |
| Oasis LMF | [#2243](https://github.com/OasisLMF/OasisLMF/pull/2243) "Write multiprocessed lookup keys in chunk order" | Merged November 11, 2026, 7:29 AM CT; closes issue #2211 | Lookup keys written in a fixed order (Oasis maintainer code) | Fixes the root of the run-to-run difference LuxiEdge reported |
| Oasis LMF | [#2244](https://github.com/OasisLMF/OasisLMF/pull/2244) "Assign GUL item ids in a canonical order" | Merged November 25, 2026, 5:23 AM CT; refs #2211, follow-up to #2243 | Canonical item numbering (Oasis maintainer code) | Makes the item numbering that drives loss summing independent of row order |

All four guided AlphaFold and Rust-Bio pull requests were authored by LuxiEdge (GitHub account RegularJoe-CEO) [30, 31, 32, 33].

**The Oasis LMF fixes, worded precisely.** LuxiEdge reported [issue #2211](https://github.com/OasisLMF/OasisLMF/issues/2211), "oasislmf 2.5.8: model outputs differ on every run with default (multiprocessed) keys lookup", on October 13, 2026. Oasis LMF maintainers fixed it: the maintainer-written #2243 closed the issue on November 11, 2026 (closed as completed), and #2244 followed on November 25, 2026. The fixes are Oasis code written by Oasis maintainers, not LuxiEdge code [35, 36, 37, 58]. **Why it matters:** Oasis LMF is an open-source catastrophe loss engine used for insurance modelling. Before the fix, identical runs with default settings gave different outputs, which breaks hash-based audit trails and regression tests (Section 6.4).

## 9.2 Under review

| Project | Pull request | Status (checked Dec 8, 2026) | What it contributes | Why it matters |
|---|---|---|---|---|
| Rust-Bio | [#689](https://github.com/rust-bio/rust-bio/pull/689) "fix: correct backward HMM transition indices" | Open, not merged. On September 16, 2026 a maintainer asked the original code author to review; that reviewer approved the pull request on December 8, 2026, 7:20 AM CT | A correctness fix for the backward pass of the hidden Markov model, which could use the wrong transition probabilities in position-dependent models | Probabilities from position-dependent HMMs would be computed from the intended transitions |
| ESA dSGP4 | [#40](https://github.com/esa/dSGP4/pull/40) "Batched deep-space (SDP4) propagation" | Open. A maintainer asked on November 21, 2026 whether it was ready for review; LuxiEdge replied the same day that it was | Batched propagation for deep-space orbits in ESA's differentiable SGP4 library, addressing the third item of dSGP4 issue #35 | Deep-space objects could be propagated in batches like near-earth ones |
| Skyfield | [#1147](https://github.com/skyfielders/python-skyfield/pull/1147) "Tests: allow last-ulp libm differences in test_velocity_in_ITRF_to_GCRS2 (arm64)" | Open. The maintainer replied on October 22, 2026 that he would look into whether Apple M1 could be added to the official test platforms | A test tolerance for a last-digit math-library difference on arm64 | The astronomy library's test suite would pass on Apple silicon without hiding real errors |

[34, 39, 40]

## 9.3 Open reproducibility reports

These are public reports in which LuxiEdge documented, with steps to reproduce, where a project's output differs between runs, settings or platforms. They are reports, not fixes, and none implies a problem with the project beyond what the report measured.

| Project | Report | Status (checked Dec 8, 2026) | What it reports | Why it matters |
|---|---|---|---|---|
| jaxsgp4 | [#23](https://github.com/cmpriestley/jaxsgp4/issues/23) "jaxsgp4 float64 on H100 vs CPU: measured bit differences on the paper grid" | Open, no replies | Bit-level differences between GPU and CPU runs of the same code | Satellite propagation results depend on where they run (Section 6.3) |
| jaxsgp4 | [#26](https://github.com/cmpriestley/jaxsgp4/issues/26) "Independent GPU reproduction of your published CPU hashes (jax100, starlink @ 382a419)" | Open, no replies | An independent GPU check against the project's published CPU hashes | Gives the authors an outside reproduction record |
| Citra keplemon | [#21](https://github.com/citra-space/keplemon/issues/21) "GPU vs CPU propagation differs at the bit level", commit 67d6497 | Open, no replies | Bit-level GPU versus CPU differences on a public catalog | Same as above, for a second orbital library |
| Dorado (Oxford Nanopore) | [#1639](https://github.com/nanoporetech/dorado/issues/1639) "Basecall output differs run to run and with batch size on GPU (Dorado 2.1.2, v5.0.0 models, A100)" | Open, awaiting the maintainer. A maintainer replied on October 27, 2026 that the same batch size on the same GPU is expected to give the same reads, that different GPU models are not guaranteed to match, and that FASTQ read order is not guaranteed, and asked for the input file and a report file referenced in the write-up. LuxiEdge replied on November 29, 2026, 11:07 PM CT, with the public source of the 40 input reads and their read IDs, a results file and a corrected write-up [45]; no further reply as of December 8, 2026. Re-sorting LuxiEdge's existing output files, with no new runs, confirmed the maintainer's read-order point: sorted by read ID, all 12 A100 fast-model runs cited in the report are identical, and same-GPU, same-batch-size repeats match on both the A100 and the H100. The run-to-run wording in the issue title is not supported once reads are sorted [46] | Batch-size differences in DNA basecalling, on the A100 only, with stock Dorado 2.1.2 on driver 595.91.07. Fast model, batch 64 versus automatic batch size: 26,052 edits across 561,279 bases (4.64%). Hac model, automatic versus fixed batch sizes: 16,398 edits across 356,818 bases (4.60%). On the H100, every batch size tested matched once reads were sorted [46] | Basecalling feeds every downstream genomics result |
| FPBench | [#150](https://github.com/FPBench/FPBench/issues/150) "New Benchmark: LuxiEdge v0.1.2 (M1 Max/Rust) - 59 Expressions" | Open. A maintainer asked on January 27, 2026 whether the proposal is to add the 59 expressions and noted some may duplicate existing ones | A proposed set of 59 floating-point benchmark expressions | Adds test cases to a community floating-point accuracy benchmark |
| OrbVeil | [#1](https://github.com/ncdrone/orbveil/issues/1) "screen() reports 6,054 0.0 km events for ISS docked modules (duplicate TCA merge window)" | Open, no maintainer reply | A screening result that counts docked ISS modules as conjunction events | Conjunction screening output is easier to trust when known false events are removed |

[41, 42, 43, 44, 50, 51]

## 9.4 LuxiEdge's own public evidence

- **LuxiDemo** ([github.com/RegularJoe-CEO/LuxiDemo](https://github.com/RegularJoe-CEO/LuxiDemo)), public; main branch last changed December 8, 2026, 11:11 AM CT (commit 6544038, a README and documentation update that states the issued patent, six products and release 1.0.2 as current, and adds checksums; before it, commit 8048fb1 on December 7, 5:02 PM CT merged pull request #18 with the ten-GPU records in Section 5.5a; pull request #17, merged the same day, added replay demo 1.0.2 and its test records in Section 5.5b; the Dorado results file arrived in commit 7f81a91 on November 29). What it contributes: the public checkers, raw records, signed references and checksums behind Sections 4 to 6, so anyone can re-run the verification without trusting LuxiEdge's word [1]. Why it matters: a reproducibility claim is only as good as the records a reader can check.
- **Methods note on Zenodo:** "Reproducible inference across rented NVIDIA GPUs: a methods note on the November 9, 2026 GPU Swap Test", technical note, published November 20, 2026, author Eric Waller, DOI [10.5281/zenodo.24405251](https://doi.org/10.5281/zenodo.24405251). What it contributes: a citable, versioned description of how the November 9 test was run and checked. Why it matters: a DOI gives reviewers a fixed reference that does not change when a web page does [1, 13].
- **Deterministic-PairHMM** (DOI [10.5281/zenodo.22152053](https://doi.org/10.5281/zenodo.22152053), Section 6.6) is the other public research record [1, 14].

**Status of the earlier LuxiDemo fixes (checked December 8, 2026, main at commit 6544038).** The README now states U.S. Patent No. 12,824,439 (issued December 8, 2026), with the USPTO link, and lists six products. The November 9 folder's `SHA256SUMS` now passes 164 of 164, and the December 7 folder has a `SHA256SUMS` that passes 62 of 62. The 303-file list in `records/SHA256SUMS` is not a gap: the 282 per-answer files are inside the nine `nov09_*_records.tar.gz` archives in the same folder, the folder README tells readers to extract them first, and after extraction all 303 files verify (the November 29 note that 282 files were missing was wrong).

## 9.5 What this section does not say

It does not say that any upstream project uses, adopts, endorses or partners with LuxiEdge, that LuxiEdge code is in any upstream project, or that open items will be merged. Closed or withdrawn items are not listed as contributions. No private repository is linked.

---

# Section 10. Limits, threats to validity and what would change our minds

Sections 3 to 9 state each limit next to its number. This section collects them in one place, says which ones could change a conclusion, and names the results that would make LuxiEdge withdraw or narrow a claim. It adds no new results.

## 10.1 Who measured, and where

- **Every LuxiEdge result in this paper is an internal measurement.** No unaffiliated party has yet re-run the inference tests and published the result [2, 18]. Independent TestFort reports exist for older, different builds and do not validate the November results (Section 3.4) [16, 25].
- **All GPU inference results ran on rented machines from one cloud provider, RunPod.** A renter cannot choose the host driver there, so the driver axis is whatever pods were available on the day [5; see Section 4.1.3].
- **Comparators were run by LuxiEdge,** with the versions and settings named in Section 4.1.5 and Section 5. The comparator projects did not configure or review those runs.

## 10.2 Threats to validity

### 10.2.1 Run counts

| Result | Runs behind it | Why it matters |
|---|---|---|
| November 29 driver and CUDA matrix | One 32-token run per setting [5] | One run shows a setting can match; it does not show how often it does |
| November 9 nine-GPU swap | One full suite per GPU, plus a second load run on six GPUs [2] | Same as above, per GPU type |
| November 13 together versus individually | One run per GPU model on four GPU models, plus two repeats of both arms on the RTX PRO 6000, all identical (LuxiEdge internal record, available on request) | Identity held on every run, but the run count is small |
| November 25 32B speed comparison | Medians of 3 runs on 4 and 2 GPUs; average of 2 runs on 1 GPU; vLLM batch-invariant arms one run each [16, 17, 19] (LuxiEdge internal record, available on request) | The 1-GPU arm and the batch-invariant arms do not meet the three-repeat rule |
| Haplotastic versus GATK | One timed run per pipeline, as published [20] | The about 6x and about 10x figures are single timings |
| LuxiQuant 11.1x authentication | One timed pass per workload, roots checked equal (LuxiEdge internal record, available on request) | A single timing on one GPU model |
| November 30 ten-GPU package full suite | One full suite per GPU type; records on the public LuxiDemo main branch since December 7, 2026 (Section 5.5a) | Same as above, per GPU type |
| December 7 package 1.0.2 tests | One full suite and one 32-token replay on one RTX 3090; temperature-0 prompts run twice (Section 5.5b) | One GPU type; the full suite ran on the first build of 1.0.2 |
| LuxiPhase | One synthetic test, July 20-21, 2026, with the throughput cost from a separate timing run (Section 7) [12] | A hypothesis, not a result |

For the 32B test the rule was written down before the runs: report every run and the medians, and call LuxiEdge faster only if every LuxiEdge run beats every vLLM normal-mode run on that machine (LuxiEdge internal record, available on request). This paper reports no confidence intervals for the speed differences, which are 0.7% to 3.1% on the 32B test. Section 4.1.6 says results that fail the rule are not reported; the exceptions above are reported with their run counts labelled instead.

### 10.2.2 What "identical" does and does not show

- **Identical is not correct.** On the November 25 32B test LuxiEdge answered 46 of 64 correctly; that is not an accuracy claim [16].
- **A hash identifies bytes, and a signature binds a record to a key.** Neither proves which physical machine ran a job [15, 16].
- **A 32-token replay is not the full suite.** The driver and CUDA matrix and the seven CPUs ran the 32-token replay; the 136-answer suite ran on the November 9 GPUs, the November 10 package tests and the RTX 3090 on two drivers [5, 6, 19].
- **A process-scoped check is not a fault-free guarantee** (one A40 process, 1,502 calls, zero mismatches) [16].

### 10.2.3 How far the results generalize

- **GPUs:** NVIDIA only. No AMD or Apple GPU claim for the inference engine [16].
- **Drivers:** three exact versions (550.144.03, 580.65.06, 595.112.07), not a range. 550.144.03 is below the package's stated 570 minimum and unsupported. The same card on two drivers was seen for one card, the RTX 3090, on two hosts [5, 6]. Drivers are not recorded in the public November 9 files [2]. The November 30 full suite (Section 5.5a, not yet merged) adds driver 580.126.09 on one RTX 3090.
- **CUDA builds:** three PyTorch builds (cu126, cu129, cu130); the axis is the PyTorch build, not the system toolkit; cu128 was attempted and not run [5].
- **Models:** the GPU-count results cover a 7B and a 32B model; the 32B run has no signed reference [17, 19].
- **SGP4:** the x86 result was emulated (qemu), and the H100 build is near-earth only [7, 22].
- **Genomics:** three related GIAB samples, one 30x dataset each; Haplotastic timed on HG002 and GATK on HG003; GATK may run faster on larger CPU machines; cross-GPU identity of the current Haplotastic build is not re-measured [20].
- **LuxiQuant:** synthetic matrices and synthetic positions around real Deribit trades; the 11.1x ratio is the authentication step on one GPU model, and smaller updates do not show it [21] (LuxiEdge internal record, available on request).
- **Catastrophe:** the public PiWind model on oasislmf 2.5.8. Oasis LMF 2.5.10 (released November 26, 2026) lists both maintainer fixes (#2243, #2244) in its release notes; stock 2.5.10 has not been re-tested here, so the 10-versus-1 comparison describes 2.5.8 [8, 35, 36, 37].
- **Edge:** synthetic float32 data on one GPU model, and free libraries match the exact sum [9, 24].
- **Rented, short-lived machines:** no production serving, no live failover and no service-level claim [16].

### 10.2.4 Record-keeping

- The November 9 folder's `SHA256SUMS` fails on README.md (Section 9.4). Its `records/SHA256SUMS` lists 303 files; 282 of them are inside the per-GPU archives and verify after extraction [1, 2, 18].
- The records for the five 7B GPU-count setups are LuxiEdge internal records, not yet archived publicly with checksums [1, 19] (LuxiEdge internal record, available on request).
- The 32B run files, the Haplotastic timing files and the 11.1x benchmark record are LuxiEdge internal records, not yet public [17, 19, 20] (LuxiEdge internal record, available on request).
- The November 13 run files are LuxiEdge internal records, not yet public (LuxiEdge internal record, available on request).
- The Dorado #1639 figures in Section 9.3 are public since November 29, 2026 (LuxiDemo commit 7f81a91, `proofs/dorado-drift/dorado-results.md`), and the public write-up now describes the read-order effect and driver 595.91.07. What remains is A100-only batch-size drift [46].
- The December 7 folder for package 1.0.2 does not publish the 136 signed records of its full suite (Section 5.5b).
- The patent number and issue date rest on the USPTO notice as reported on LuxiEdge's own page; no independent USPTO listing was found before issue [26].

## 10.3 What would change our minds

LuxiEdge would withdraw or narrow a claim on any of these results, published with its records:

1. **Identity.** Any verified token or fingerprint difference between a named LuxiEdge build and its signed reference, on the named job and a tested GPU, driver and CUDA build. One difference is a failure; there is no tolerance (Section 4.1.6).
2. **Verification.** The offline verifier accepting a tampered record, or rejecting an untouched one.
3. **Batch size.** A difference between requests run together and individually, or between answers-in-flight levels, on a tested setup.
4. **Independent reproduction.** An unaffiliated operator running the public package on non-RunPod hardware and failing to reproduce the 136-answer suite or the 32-token replay.
5. **Speed.** Repeated runs in which vLLM matches or beats LuxiEdge on the 32B setups, or the 0.7% to 3.1% differences fall inside run-to-run noise.
6. **Haplotastic.** Repeated timings, or GATK on a larger CPU machine, closing the about 6x and about 10x gaps; or error counts on further samples that do not beat GATK with its CNN filter.
7. **LuxiQuant.** Raw 1 GB runs that do not reproduce the 11.1x authentication ratio, or a checkpoint that fails to match a fresh rebuild.
8. **LuxiPhase.** Real inference workloads showing no meaningful reduction in power variance, or a throughput cost too high to use (Section 7).
9. **Orbital.** A differing SGP4 hash on native x86 hardware.

## 10.4 What would close the gaps

These are the checks that would remove the main limits above. They are described as what would be needed, not as dates or commitments.

- An unaffiliated operator on non-RunPod hardware publishes a package full suite at 136 of 136 and an offline-verified 32-token replay, with verifier output and environment logs.
- Signed records for the 7B GPU-count setups archived with checksums, each checked against the H100 NVL reference [1].
- Full suites on two supported driver branches for each of two GPU generations (so far the RTX 3090, an Ampere card, is the one GPU whose package full suite has run on more than one driver), and full suites on cu126 and cu130 on one fixed GPU and driver.
- Speed results re-run to three repeats on every arm, including the 1-GPU and batch-invariant arms.
- The November 13, 7B and 32B GPU-count, Haplotastic and 11.1x records published.
- Native x86 SGP4, re-measured cross-GPU identity for the current Haplotastic build, and a re-test of stock Oasis LMF 2.5.10.
- The two LuxiDemo checksum items and the README patent wording fixed (Section 9.4).

---

# Section 11. Reproduce it yourself

A reproducibility claim is worth what a reader can check. This section lists what anyone can check today without asking LuxiEdge for anything, what needs the public replay package and a machine, and what is not publicly reproducible. Everything here is a public download or a public file; the engine source is not public and is not needed for any of these checks [1, 2, 3]. Paths below are in the public LuxiDemo repository, https://github.com/RegularJoe-CEO/LuxiDemo, checked at commit `9e49faf` on November 29, 2026 and re-checked at commit `7f81a91` on December 6, 2026 (they differ in the Dorado folder alone).

## 11.1 Check the records, with no GPU and no LuxiEdge software

The signed records behind Sections 4 and 5 are in the public evidence folders below, each with a `SHA256SUMS` file and a standalone offline verifier (`verify/luxi_verify.py`). The verifier needs Python 3.9 or newer and PyNaCl; no GPU, no model and no LuxiEdge binary [2; see Section 4.2].

| Folder (under `evidence/`) | What it holds | `sha256sum -c`, re-checked Dec 8, 2026 |
|---|---|---|
| `r1-distill-7b-gpu-swap-2026-11-09/` | The November 9 nine-GPU swap: signed H100 NVL reference, per-GPU records, verifier | 164 of 164 (README hash line refreshed December 8, 2026) |
| `r1-replay-package-1.0.1-2026-11-10/` | November 10 package tests, release 1.0.1 | 107 of 107 |
| `r1-replay-package-2026-11-10/` | November 10 package tests, release 1.0.0 | 114 of 114 |
| `r1-replay-driver-cuda-matrix-2026-11-29/` | November 29 driver and CUDA matrix, 17 runs | 189 of 189 |
| `r1-replay-full-suite-driver-580-2026-11-29/` | November 29 RTX 3090 full suite on driver 580.65.06 | 28 of 28 |
| `luxi-vs-vllm-cross-gpu-2026-11-30/` | November 30 full suites on ten GPU types, with the vLLM comparison | 160 of 160 |
| `r1-replay-package-1.0.2-2026-12-07/` | December 7 tests of release 1.0.2 (one RTX 3090) | 62 of 62 |

**The checks, in order** (commands as in Section 4.2):

1. **Integrity:** `sha256sum -c SHA256SUMS` in the folder.
2. **Key:** confirm the benchmark public key is `42bb6bccd2bc7d0570b44d5e068971707a704a26e8cb0294b9df12f23fdfe418`.
3. **Signature:** `luxi_verify.py verify <record> --trusted-key <key>`; exit 0 means the record verifies, exit 1 means it does not.
4. **Identity:** `luxi_verify.py compare-dirs` for a full suite, or `compare` for two 32-token records; every token id and per-step fingerprint must match.
5. **Tamper test:** `luxi_verify.py tamper-test` edits a copy of a record and confirms each edit is rejected.

**What we got when we ran them** (November 29, 2026, on a CPU-only machine): the November 9 reference record verified with the benchmark key and a wrong key was rejected; `compare-dirs` of the RTX 3090 records against the H100 NVL reference reported 17 of 17 jobs, 136 of 136 answers and 546,114 of 546,114 tokens identical; all nine tamper edits were rejected [2]. The same checks re-run on December 8, 2026 gave the same results, and `compare-dirs` also passed at 136 of 136 for all nine November 9 GPUs (Section 4.2).

**What this shows and does not.** It shows the published records are intact, signed by the published key and identical to each other where the paper says they are. It does not show which machine produced a record; a signature binds a record to a key, not to a machine. Running the computation yourself (11.2) is the separate check [16; see Section 3.4].

## 11.2 Run the replay yourself: Luxi replay demo 1.0.2 (1.0.1 and 1.0.0 remain available)

**What it is.** A closed-binary build of the LuxiEdge Inference Engine (frozen v27 source) running the public DeepSeek-R1-Distill-Qwen-7B INT8 (w8a8) model. It replays a frozen job on your machine, checks your run against the signed November 9 H100 NVL record, verifies records offline and compares records between machines. It is a reproducibility demo, not a chat app, an API server or a speed benchmark [2, 3, 4].

**Download and identity.** Release 1.0.2 (December 7, 2026) is the current download and ships the same engine files as 1.0.1; the tests in Section 5 other than 5.5b ran on 1.0.1 or 1.0.0. The table gives 1.0.1, the tested release (checked November 29, 2026; re-downloaded and re-hashed through its pinned link December 8, 2026). Release 1.0.2 is 25,587,543 bytes, SHA-256 `e565986948504bbab456e794e17b30748cac0d5141dacdebe37640e47ec8401a` (re-hashed through its pinned link December 8, 2026), pinned link https://github.com/RegularJoe-CEO/LuxiDemo/raw/ab2ed96ae655991ba69ff080e5ffad0db5d6400a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.2-linux-x86_64.tar.gz; all 60 of its shipped files pass its `SHA256SUMS`. It adds commands to run your own prompts on a GPU and accepts temperature 0 as greedy decoding.

| Item | Value |
|---|---|
| File | `downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz`, 25,476,758 bytes |
| SHA-256 | `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3` (re-computed for this paper, matches) |
| Pinned link | https://github.com/RegularJoe-CEO/LuxiDemo/raw/88ebbe60311070f292cb81ba07a7132242ca694a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz |
| Shipped files | 60 files, all 60 pass the package `SHA256SUMS` after extraction (checked for this paper) |
| Build identity signed into every record | `9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694` |
| Model | `RedHatAI/DeepSeek-R1-Distill-Qwen-7B-quantized.w8a8`, MIT license, downloaded separately (8.7 GB) and checked file by file |
| License | Proprietary closed binary, free to download and use for evaluation |

**Requirements** [2, 3]:
- Linux x86_64 with glibc 2.34 or newer. Not macOS, Windows or ARM.
- GPU path: NVIDIA GPU of compute capability 8.0, 8.6, 8.9, 9.0 or 12.0, driver 570 or newer, 16 GB of GPU memory for the 32-token replay and 22 GB for the full suite.
- CPU path: Linux x86_64, 32 GB RAM recommended, 32-token replay only.
- About 13 GB of disk (GPU) or 10 GB (CPU), and internet for the install and the model download.

**Steps** (the package README gives the exact commands) [2, 3]:
1. Download the tarball and check its SHA-256; extract it and check every shipped file against `SHA256SUMS`.
2. Install for GPU or CPU, then fetch the model; every model file is checked by SHA-256.
3. `inspect`: prints the build identity, model checksums and device.
4. `demo`: runs the 32-token replay (63-token prompt, seed 2026) and compares every token id and per-step fingerprint with the signed November 9 H100 NVL record. Success ends with "SAME OUTPUTS" and the step Merkle root beginning `158ee5ae768cb633`; any difference prints "NO MATCH" with the first differing step.
5. `verify` and `tamper-test`: check records offline; a wrong key and every tested edit are rejected.
6. `compare`: compare two records, for example your GPU run against your CPU run, or your machine against a colleague's.
7. `full-suite` (GPU only): reruns all 136 answers against the signed November 9 H100 NVL records; 5 to 14 minutes on the GPUs tested.

Exit codes: 0 pass; 1 outputs differ or a record is rejected; 2 usage or input error; 3 the requested device cannot run (there is no silent CPU fallback); 4 model files missing or wrong [2, 3].

**What this build has been tested on** (November 10, 2026, internal) [2, 3, 4]: clean installs on RunPod RTX A6000 (1.0.1), RTX 5090 and A40 (1.0.0, the same engine files), each matching the 136-answer suite against the signed records, and the 32-token replay on those GPUs and on three CPUs. On November 29 the 32-token replay of this package also ran in the 17-run driver and CUDA matrix, and the full suite on an RTX 3090 under two drivers (Section 5) [5, 6]. On November 30 it ran the full suite on ten GPU types, including L4, L40S, RTX 4090, A100 SXM, H100 SXM, H100 NVL and RTX PRO 6000, each at 136 of 136 (Section 5.5a, records on the LuxiDemo main branch). Release 1.0.2 was tested on one RTX 3090 on December 7, 2026 (Section 5.5b).

**Limits of the demo.**
- It is a new build identity compiled from the same v27 source as the November 9 test. It does not inherit the November 9 nine-GPU result; its own tested machines are the ones above and in Section 5. Other GPUs listed under Requirements are compiled for but were not run with this build [2, 3].
- The CPU path covers the 32-token replay, not the full suite [2, 3].
- Timings it prints are single runs and are not speed results (Section 4.1.6).
- One model and one workload. Your own model or workload needs the private evaluation (11.4).

**Known issue in 1.0.1, fixed in 1.0.2.** In 1.0.1, `inspect` prints an out-of-date note, carried over from 1.0.0, saying the full November 9 short-replay record was not recovered. It was recovered on November 10 and ships in the package, and the demo checks your run against all of it. No check reads the note, and 1.0.1 was left unchanged so its published SHA-256 still holds. The December 7 test records for 1.0.2 show the note is gone [2, 3].

## 11.3 Other public checks

| Study | What you can rerun | What you cannot |
|---|---|---|
| Orbital SGP4 (`proofs/luxi-sgp4/`) | `SHA256SUMS` over every file (16 of 16 OK, re-checked November 29, 2026; the jax100 and starlink-382a419 state files hash to the published values); scripts that compare the published state files with python-sgp4 2.25 and bit for bit with each other; the published output hashes (Section 6.3) [7, 22] | The LuxiEdge SGP4 engine itself is not public |
| Oasis LMF drift (`proofs/oasis-drift/OASIS_DRIFT.md`) | The stock run-to-run drift on oasislmf 2.5.8, from public inputs (OasisPiWind and the public sample exposure) [8, 35] | The LuxiEdge side of the 10-versus-1 result is not a public download |
| Exact GPU sum (`proofs/gpu-sum/`) | Download `data_f32.bin` from the public release `gpu-sum-2026-10-13` and run `verify.sh` (Python and NumPy): it checks the input hash, the exact total and the published result hash [9] | The stock-library errors need an NVIDIA GPU and the named libraries |
| Kessler microphysics (`proofs/kessler-laft/`) | Rerun NCAR's public LAFT JAX translations on the public inputs and compare with the published hashes [25] | The LuxiEdge Kessler port is not public |
| Deterministic-PairHMM | The published study and data, DOI 10.5281/zenodo.22152053 [1, 14] | |
| LuxiBook (free demo, `downloads/luxibook/`) | Price the public 10-row example book with the closed binaries and compare the published output hash `3d92aba6…0d9b` (v0.3.0, December 9, 2026; the v0.2.1 binaries, kept for older receipts, give `4a21b1e7…8c97a`) [27, 29] | LuxiBook is a separate free pricer and is not evidence for the LuxiQuant Risk State Engine (Section 6.2) |

A methods note on the November 9 test is published as a citable technical note, DOI 10.5281/zenodo.24405251 (Section 9.4) [1, 13].

## 11.4 What is not publicly reproducible, and the route for it

- **The engine source** is private and is not needed for any check above [2, 3].
- **Haplotastic and the LuxiQuant Risk State Engine** have no public download (Section 6) [20, 21].
- **GPU-count results** (7B and 32B), the **November 13** together-versus-individually result, the **11.1x** authentication record and the **Haplotastic** raw runs are not in the public repository (Section 10.2.4).
- **LuxiPhase** has no public download; its evidence is reported in Section 7.
- **LuxiSite and MumbleLang** have no results to reproduce (Section 8).

**Private evaluation.** To run the engine on your own model and workload, LuxiEdge offers a GPU-swap evaluation: a supported model and workload are agreed, the configuration is frozen, it runs on two GPU types, outputs and receipts are compared, then throughput and rental cost are measured. Request it at https://luxiedge.com/contact#gpu-swap-evaluation. LuxiQuant is available on request via https://luxiedge.com/contact (the former /pilot address now redirects there) [2, 3, 27, 29].

## 11.5 Reporting what you find

The strongest outside check is the one named in Section 10.4: an unaffiliated operator, on hardware outside RunPod, running the full suite and the 32-token replay and publishing the verifier output and environment logs. A mismatch is as useful as a match; Section 10.3 lists the results that would make LuxiEdge narrow or withdraw a claim. Results can be sent to eric@luxiedge.com, the public contact address [27, 29].

## 11.6 Status of the LuxiDemo fixes

Checked December 8, 2026 on LuxiDemo main at commit 6544038: the README states the patent as issued; the November 9 folder's `SHA256SUMS` passes 164 of 164, so a reader following 11.1 step 1 sees no failure; the December 7 folder's `SHA256SUMS` passes 62 of 62; and the 303-file list in the November 9 `records/SHA256SUMS` verifies after the per-GPU archives are extracted with `tar xzf` (the step the folder README gives). The December 7 folder does not publish the 136 signed records of its full suite (Section 5.5b).

On December 8, 2026 the SGP4 comparison script was run on a CPU against the python-sgp4 2.25 reference propagator, and all three published grids passed: maximum position differences of 3.9e-9 km on the 100-satellite Starlink grid, 2.2e-8 km on the full Starlink catalog (270,810 finite states) and 1.2e-10 km on the 9-satellite KepLemon set [7, 22]. The release 1.0.0 folder (114 of 114) and the SGP4 `SHA256SUMS` (16 of 16) verified the same day, and the GPU-sum `verify.sh` passed on the public release data (result hash `b952a970e4ad4440`). The replay demo itself was not re-run on a GPU for this paper.

The evidence links above are pinned to LuxiDemo main commit 6544038, which was still the latest commit on main on December 9, 2026.

---

# Section 12. Patent and availability

## 12.1 The patent

**U.S. Patent No. 12,824,439 (issued December 8, 2026),** "Systems and Methods for Deterministic Computation and Stateless Execution." The U.S. Patent and Trademark Office record shows Patent No. US 12,824,439 B1, Date of Patent December 8, 2026 [26; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439].

**What it describes, in the company's public plain-English summary.** A computation is turned into an exact set of instructions before any processor runs it, and each run stands on its own, with nothing left over from the last job to change the answer [26; see Section 1.2; see Section 4.3]. The results in this paper are claimed for the machines tested, as stated in Sections 3 to 6, not for every processor.

**Areas the public summary lists alongside that core.** Math functions such as trigonometry; motion control and electromechanical devices; a fingerprint of the program with a cryptographic receipt on every answer, so anyone can verify it; and sums that come out identical on CPUs and GPUs [26].

**Why it matters for this paper.** The results in Sections 5 and 6 are checked by re-running and comparing receipts, not by reading the method (Section 4.2 and Section 11). The patent is where the method is published in its legal form; this paper does not restate or interpret it.

**What this section does not say.** No claim count, claim charts, claim interpretation, continuation or related filings, provisional numbers, licensing terms or legal matters. Whether the patent covers any particular result in this paper, or any feature such as a specific workload, is not addressed [see Section 4.6].

The public LuxiDemo README now carries the same wording (checked on main at commit 6544038, December 8, 2026).

## 12.2 Availability

| Product or item | Public today | How to get more |
|---|---|---|
| **LuxiEdge Inference Engine** | Free replay demo, release 1.0.2 (closed binary, evaluation license, Linux x86_64; 1.0.1 and 1.0.0 remain available) and the public evidence records (Section 11) | Private GPU-swap evaluation on your own model and workload: https://luxiedge.com/contact#gpu-swap-evaluation [2, 3, 27, 29] |
| **Haplotastic** (GPU variant calling) | Published results and limits on luxiedge.com/haplotastic; no public download | Request access via https://luxiedge.com/contact [20] |
| **LuxiQuant Risk State Engine** (Risk Runtime v0.4.2) | Published results; no public runtime download and no public prices | Available on request via https://luxiedge.com/contact (the former /pilot address now redirects there). Customer pricing, market data, scenarios and methodology stay under the customer's control [21] |
| **Orbital and Space**, **Insurance and Catastrophe Modeling**, **Edge and Robotics** | Proof studies and their files in LuxiDemo; no product binary | Request access via https://luxiedge.com/contact [2, 3, 22, 23, 24] |
| **LuxiEnergy** | No download; its LuxiPhase part is a hypothesis with initial evidence (Section 7) | https://luxiedge.com/contact |
| **LuxiSite** and **MumbleLang** | In development; not available; no results reported (Section 8) | |
| **LuxiBook** (free demo, not the Risk State Engine) | Closed binaries for macOS Apple Silicon and Linux, example book and signed receipts at https://luxiedge.com/demo | |

**Pricing.** No public prices. The site says pricing depends on deployment and volume and is scoped with each customer [27, 29].

**Licensing of public binaries.** The replay demo is a proprietary closed binary, free to download and use for evaluation, with no open-source license on the engine; terms ship in its `LICENSE.txt` [2, 3]. The engine source is not public.

**Contact.** eric@luxiedge.com, or the form at https://luxiedge.com/contact [27, 29].

**Product count note.** luxiedge.com (re-read December 8, 2026) describes "one core engine" and "six commercial products" and does not list LuxiEnergy; this paper keeps LuxiEnergy in the lineup (Section 1).

---

# Appendix A. References and public evidence register

Numbers in square brackets in the text refer to the entries below. Every entry is public. "Cited in" gives the sections that use it. GitHub items were checked live on November 29, 2026 and re-checked on December 8 and 9, 2026. Claims that rest on LuxiEdge records not yet published are marked in the text "(LuxiEdge internal record, available on request)"; those records are not listed here.

## A.1 Numbered references

1. LuxiEdge, LuxiDemo public evidence repository (evidence checked at commit 6544038, main as of December 9, 2026), https://github.com/RegularJoe-CEO/LuxiDemo (cited in: 1, 3, 4, 6, 9, 10, 11)
2. LuxiEdge, November 9, 2026 GPU swap test records (nine GPU types), pinned tree, https://github.com/RegularJoe-CEO/LuxiDemo/tree/ebcc3f7777549a10ef69a9319733362a36880641/evidence/r1-distill-7b-gpu-swap-2026-11-09 (cited in: , 1, 2, 3, 4, 5, 7, 10, 11, 12)
3. LuxiEdge, replay package 1.0.1 test records, November 10, 2026, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/evidence/r1-replay-package-1.0.1-2026-11-10 (cited in: 1, 2, 3, 4, 5, 10, 11, 12)
4. LuxiEdge, replay package 1.0.0 test records, November 10, 2026, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/evidence/r1-replay-package-2026-11-10 (cited in: 1, 4, 5, 11)
5. LuxiEdge, driver and CUDA-build matrix records, November 29, 2026, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/evidence/r1-replay-driver-cuda-matrix-2026-11-29 (cited in: , 1, 2, 3, 4, 5, 10, 11)
6. LuxiEdge, RTX 3090 full suite on driver 580.65.06, November 29, 2026, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/evidence/r1-replay-full-suite-driver-580-2026-11-29 (cited in: , 1, 2, 4, 5, 10, 11)
7. LuxiEdge, SGP4 proof files, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/proofs/luxi-sgp4 (cited in: , 1, 3, 4, 6, 10, 11)
8. LuxiEdge, Oasis LMF drift write-up, https://github.com/RegularJoe-CEO/LuxiDemo/blob/main/proofs/oasis-drift/OASIS_DRIFT.md (cited in: , 1, 3, 4, 6, 10, 11)
9. LuxiEdge, exact GPU sum proof and data release (October 13, 2026), https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/proofs/gpu-sum and https://github.com/RegularJoe-CEO/LuxiDemo/releases/tag/gpu-sum-2026-10-13 (cited in: , 1, 3, 4, 6, 10, 11)
10. LuxiEdge, Kessler microphysics proof, https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/proofs/kessler-laft (cited in: 6)
11. LuxiEdge, replay demo 1.0.1 download, pinned commit 88ebbe6 (SHA-256 c2114aa7...c5c8b3), https://github.com/RegularJoe-CEO/LuxiDemo/raw/88ebbe60311070f292cb81ba07a7132242ca694a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz (cited in: linked directly in the text)
12. LuxiEdge, LuxiPhase initial test records, July 20-21, 2026 (three run files, a power-trace plot, a recompute script and SHA256SUMS), https://github.com/RegularJoe-CEO/LuxiDemo/tree/main/evidence/luxiphase-initial-test-2026-07-20 (cited in: 3, 4, 7, 10)
13. Waller, E., "Reproducible inference across rented NVIDIA GPUs: a methods note on the November 9, 2026 GPU Swap Test," Zenodo, November 20, 2026, https://doi.org/10.5281/zenodo.24405251 (cited in: 9, 11)
14. LuxiEdge, "Configuration-Stable PairHMM Score Reduction" (Deterministic-PairHMM), Zenodo, https://doi.org/10.5281/zenodo.22152053 and https://github.com/RegularJoe-CEO/Deterministic-PairHMM (cited in: 6, 9, 11)
15. LuxiEdge home page, https://luxiedge.com/ (cited in: 1, 3, 10)
16. LuxiEdge, "Proof" page, https://luxiedge.com/proof (cited in: 1, 3, 4, 5, 10, 11)
17. LuxiEdge, Inference Engine page, https://luxiedge.com/inference (cited in: , 1, 2, 3, 4, 5, 7, 10)
18. LuxiEdge, GPU swap benchmark summary, November 9, 2026, https://luxiedge.com/benchmarks/gpu-swap-2026-11-09.md (cited in: , 1, 2, 3, 4, 5, 7, 10)
19. LuxiEdge, machine-readable site summary (llms.txt), https://luxiedge.com/llms.txt (cited in: , 1, 2, 3, 4, 5, 7, 10)
20. LuxiEdge, Haplotastic page, https://luxiedge.com/haplotastic (cited in: , 1, 3, 4, 6, 10, 11, 12)
21. LuxiEdge, LuxiQuant page, https://luxiedge.com/luxiquant (cited in: , 1, 3, 4, 6, 10, 11, 12)
22. LuxiEdge, Orbital page, https://luxiedge.com/orbital (cited in: , 1, 3, 4, 6, 10, 11, 12)
23. LuxiEdge, Catastrophe page, https://luxiedge.com/catastrophe (cited in: , 1, 3, 4, 6, 12)
24. LuxiEdge, Edge page, https://luxiedge.com/edge (cited in: , 1, 3, 4, 6, 10, 12)
25. LuxiEdge, Research page, https://luxiedge.com/research (cited in: 3, 6, 10, 11)
26. LuxiEdge, patent news page, U.S. Patent No. 12,824,439, https://luxiedge.com/news/patent-12824439 (cited in: , 1, 3, 4, 10, 12)
27. LuxiEdge, Contact page, https://luxiedge.com/contact (cited in: 11, 12)
28. LuxiEdge, Pilot page (now redirects to the Contact page), https://luxiedge.com/pilot (cited in: not cited in the body)
29. LuxiEdge, Demo downloads page, https://luxiedge.com/demo (cited in: 6, 11, 12)
30. guided AlphaFold pull request #4 (merged July 27, 2026), https://github.com/sai-advaith/guided_alphafold/pull/4 (cited in: 1, 9)
31. guided AlphaFold pull request #5 (merged July 27, 2026), https://github.com/sai-advaith/guided_alphafold/pull/5 (cited in: 1, 9)
32. Rust-Bio pull request #688 (merged September 16, 2026), https://github.com/rust-bio/rust-bio/pull/688 (cited in: 1, 9)
33. Rust-Bio pull request #690 (merged September 16, 2026), https://github.com/rust-bio/rust-bio/pull/690 (cited in: 1, 9)
34. Rust-Bio pull request #689 (open, approved by the requested reviewer December 8, 2026, not merged), https://github.com/rust-bio/rust-bio/pull/689 (cited in: 1, 9)
35. Oasis LMF issue #2211 (reported by LuxiEdge, closed November 11, 2026), https://github.com/OasisLMF/OasisLMF/issues/2211 (cited in: 1, 2, 4, 6, 9, 10, 11)
36. Oasis LMF pull request #2243 (maintainer fix, merged November 11, 2026), https://github.com/OasisLMF/OasisLMF/pull/2243 (cited in: 1, 2, 6, 9, 10)
37. Oasis LMF pull request #2244 (maintainer fix, merged November 25, 2026), https://github.com/OasisLMF/OasisLMF/pull/2244 (cited in: 1, 2, 6, 9, 10)
38. Oasis LMF release 2.5.10 (November 26, 2026), https://github.com/OasisLMF/OasisLMF/releases/tag/2.5.10 (cited in: 6)
39. ESA dSGP4 pull request #40 (open, under review), https://github.com/esa/dSGP4/pull/40 (cited in: 1, 9)
40. Skyfield pull request #1147 (open, under review), https://github.com/skyfielders/python-skyfield/pull/1147 (cited in: 1, 9)
41. jaxsgp4 issue #23 (open), https://github.com/cmpriestley/jaxsgp4/issues/23 (cited in: 1, 9)
42. jaxsgp4 issue #26 (open), https://github.com/cmpriestley/jaxsgp4/issues/26 (cited in: 1, 9)
43. Citra keplemon issue #21 (open), https://github.com/citra-space/keplemon/issues/21 (cited in: 1, 9)
44. Dorado issue #1639 (open, awaiting the maintainer after LuxiEdge's November 29, 2026 reply; the maintainer's read-order point was confirmed, A100 batch-size differences remain), https://github.com/nanoporetech/dorado/issues/1639 (cited in: 1, 9)
45. LuxiEdge reply on Dorado issue #1639 (November 29, 2026), https://github.com/nanoporetech/dorado/issues/1639#issuecomment-7269381319 (cited in: 9)
46. LuxiEdge, Dorado drift results file and 40 read IDs (LuxiDemo commit 7f81a91, November 29, 2026), https://github.com/RegularJoe-CEO/LuxiDemo/blob/main/proofs/dorado-drift/dorado-results.md (cited in: 9, 10)
47. LuxiEdge, public replay package full suite on ten GPU types with a vLLM 0.34.0 batch-invariant comparison, November 30, 2026 (LuxiDemo main since December 7, 2026, pull request #18; pinned to commit 6544038), https://github.com/RegularJoe-CEO/LuxiDemo/tree/65440384c2e993108270089d6fd3b23280367a8a/evidence/luxi-vs-vllm-cross-gpu-2026-11-30 (cited in: 1, 5)
48. LuxiEdge, replay package 1.0.2 test records, December 7, 2026 (LuxiDemo main since December 7, 2026, pull request #17; pinned to commit 6544038), https://github.com/RegularJoe-CEO/LuxiDemo/tree/65440384c2e993108270089d6fd3b23280367a8a/evidence/r1-replay-package-1.0.2-2026-12-07 (cited in: 1, 5)
49. LuxiEdge, replay demo 1.0.2 download, pinned commit ab2ed96 (SHA-256 e5659869...8401a), https://github.com/RegularJoe-CEO/LuxiDemo/raw/ab2ed96ae655991ba69ff080e5ffad0db5d6400a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.2-linux-x86_64.tar.gz (cited in: linked directly in the text)
50. FPBench issue #150 (open), https://github.com/FPBench/FPBench/issues/150 (cited in: 1, 9)
51. OrbVeil issue #1 (open), https://github.com/ncdrone/orbveil/issues/1 (cited in: 1, 9)
52. Python 3 check: (0.1+0.2)+0.3 returns 0.6000000000000001 and 0.1+(0.2+0.3) returns 0.6 (reproducible in any Python 3 interpreter) (cited in: 2)
53. Yuan et al., "Understanding and Mitigating Numerical Sources of Nondeterminism in LLM Inference," arXiv 2506.09501v2, https://arxiv.org/abs/2506.09501 (cited in: 1, 2)
54. H. He and Thinking Machines Lab, "Defeating Nondeterminism in LLM Inference," Sep 10, 2025, https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/ (cited in: 2)
55. NVIDIA cuBLAS documentation, section 2.1.4 "Results Reproducibility," https://docs.nvidia.com/cuda/cublas/index.html (cited in: 2)
56. PyTorch documentation, "Reproducibility," https://pytorch.org/docs/2.15/notes/randomness.html (cited in: 2)
57. Cooper, Jeong, Jeon et al., "Accelerating the Mitigation of LLM Inference Nondeterminism Across GPU Architectures," arXiv 2609.25624, https://arxiv.org/abs/2609.25624 (cited in: 2)
58. OasisLMF issue #2211, "oasislmf 2.5.8: model outputs differ on every run with default (multiprocessed) keys lookup," https://github.com/OasisLMF/OasisLMF/issues/2211 (cited in: 2, 9)
59. vLLM documentation, "Batch Invariance," https://docs.vllm.ai/en/stable/features/batch_invariance/ (cited in: 2)
60. vLLM documentation, "Reproducibility," https://docs.vllm.ai/en/stable/usage/reproducibility/ (cited in: 2)
61. SGLang Team, "Towards Deterministic Inference in SGLang and Reproducible RL Training," Sep 22, 2025, https://lmsys.org/blog/2025-09-22-sglang-deterministic/ (cited in: 2)
62. NVIDIA, "Controlling Floating-Point Determinism in NVIDIA CCCL," https://developer.nvidia.com/blog/controlling-floating-point-determinism-in-nvidia-cccl/ and cub::DeviceReduce docs, https://nvidia.github.io/cccl/unstable/cub/api/structcub_1_1DeviceReduce.html (cited in: 2)
63. Intel oneMKL, "Conditional Numerical Reproducibility Control" and "Reproducibility Conditions," https://www.intel.com/content/www/us/en/docs/onemkl/developer-reference-c/2025-2/reproducibility-conditions.html (cited in: 2)
64. Gensyn, "Reproducible Execution Environment (REE)," https://docs.gensyn.ai/tech and "Receipts," https://docs.gensyn.ai/tech/ree/receipts (cited in: 1, 2)
65. Arun et al., "Verde: Verification via Refereed Delegation for Machine Learning Programs," arXiv 2502.19405, https://arxiv.org/abs/2502.19405 (cited in: 2)
66. det-infer, Hugging Face kernel, https://huggingface.co/kernels/phanerozoic/det-infer (cited in: 2)
67. Alves et al., "EigenAI: Deterministic Inference, Verifiable Results," arXiv 2602.00182, https://arxiv.org/abs/2602.00182 (cited in: 2)
68. Cankaya, "Bit-Exact AI Inference Verification Without Performance Tradeoffs," arXiv 2606.00279, https://arxiv.org/abs/2606.00279 (cited in: 2)
69. Karim, "Deterministic, Reproducible Inference in Exact Integer Arithmetic, and Verifiable Distributed Inference as Its Consequence," arXiv 2611.13730, https://arxiv.org/abs/2611.13730 (cited in: 2)
70. Choukse et al., "Power Stabilization for AI Training Datacenters," arXiv 2508.14318, https://arxiv.org/abs/2508.14318 (cited in: 2, 8)
71. NVIDIA Technical Blog, "How New GB300 NVL72 Features Provide Steady Power for AI," Jul 28, 2025, https://developer.nvidia.com/blog/how-new-gb300-nvl72-features-provide-steady-power-for-ai/ (cited in: 2, 8)
72. Energy Systems Integration Group, "Large Load Disturbance Events," March 2026, https://www.esig.energy/wp-content/uploads/2026/03/ESIG-Large-Loads-Disturbance-Events-report-2026.pdf (cited in: 2, 8)
73. NERC comments to FERC, Docket EL25-49, 2025 (incident review, July 10, 2024, about 1,500 MW load loss), https://www.nerc.com/globalassets/who-we-are/legal--regulatory/filings--orders/nerc-filings-to-ferc/2025/comments-re-large-loads-el25-49_signed.pdf (cited in: 2, 8)
74. Liu et al., "Lost in the Middle: How Language Models Use Long Contexts," arXiv 2307.03172, https://arxiv.org/abs/2307.03172 (cited in: 2, 8)
75. Levy, Jacoby, Goldberg, "Same Task, More Tokens: the Impact of Input Length on the Reasoning Performance of Large Language Models," arXiv 2402.14848, https://arxiv.org/abs/2402.14848 (cited in: 2, 8)
76. Jiang et al., "LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models," arXiv 2310.05736, https://arxiv.org/abs/2310.05736 (cited in: 2, 8)
77. Xie, Kim, Zhang, Ruan, Joskow, "Large-Scale Data Center Integration in Power Systems: Uncertainty and Multi-Scale Variation," arXiv 2610.14264, October 9, 2026, https://arxiv.org/abs/2610.14264 (cited in: 2, 8)
78. mojolearn, "Bitwise-Identical Machine Learning Across GPU and CPU Vendors," GitHub README (commit f68e565, December 4, 2026), https://github.com/mojolearn/mojolearn (cited in: 2)
79. ReproBLAS (reproducible BLAS), source repository and README, version 2.1.0, https://github.com/willow-ahrens/ReproBLAS (read December 8, 2026; the project page bebop.cs.berkeley.edu/reproblas did not respond to direct requests that day) (cited in: 2)

## A.2 Replay package and record identities

| Item | Value | Cited in |
|---|---|---|
| Replay demo 1.0.1 tarball SHA-256 | `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3` | 1, 4, 11 |
| Replay demo 1.0.2 tarball SHA-256 (25,587,543 bytes) | `e565986948504bbab456e794e17b30748cac0d5141dacdebe37640e47ec8401a` | 1, 5, 11 |
| Replay demo 1.0.2 pinned download (commit `ab2ed96`) | https://github.com/RegularJoe-CEO/LuxiDemo/raw/ab2ed96ae655991ba69ff080e5ffad0db5d6400a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.2-linux-x86_64.tar.gz | 5, 11 |
| Replay demo 1.0.1 pinned download (commit `88ebbe6`) | https://github.com/RegularJoe-CEO/LuxiDemo/raw/88ebbe60311070f292cb81ba07a7132242ca694a/downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz | 11 |
| Shipped build identity (`build_sha256`), package 1.0.0, 1.0.1 and 1.0.2 | `9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694` | 4, 5, 11 |
| Engine source identity, v27 final (`engine_source_sha256`, source not shipped) | `795c71736e22e2f66935e4acc91b8040120d40528b04d84ea9daedd5a5692f36` | 1, 4, 5 |
| Model: RedHatAI/DeepSeek-R1-Distill-Qwen-7B-quantized.w8a8, revision | `925259de674c80799e9455bfcd2bf50f999022cb` | 4, 5 |
| Benchmark Ed25519 public key (November 2026 records) | `42bb6bccd2bc7d0570b44d5e068971707a704a26e8cb0294b9df12f23fdfe418` | 4, 11 |
| Step Merkle root, 32-token replay (signed November 9 H100 NVL record) | `158ee5ae768cb633afeb89d288642651d0bedada58c0603a57abfd1620a66e6d` | 1, 4, 5, 11 |

## A.3 Other published output hashes

| Item | Value | Cited in |
|---|---|---|
| SGP4, jax100 grid | `26eafb2b244fc1d4e24a7f561378774cf934f3976364fd7cc402853975d7175e` | 6 |
| SGP4, starlink-382a419 grid | `42d0ca2ca598dae1553ecfae12ca8204b3dae5ceb67e9afa76e36dcb40a75c09` | 6 |
| SGP4, 15,940-object catalog over 1,441 epochs | `a14f625475a05892277a1a198aacc79aaf18b0192c97326bbe50fcafd31f8fa3` | 6 |
| LuxiBook public 10-row example book output, v0.3.0 | `3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b` | 11 |
| LuxiBook public 10-row example book output, v0.2.1 (old math) | `4a21b1e708fa5c694bf48237df5e5bd3b94599e6273d07986283c6c6b8e3c97a` | 11 |

All links in this paper were fetched on December 9, 2026 and resolved; the two Zenodo DOI links redirect to their Zenodo records and the Intel oneMKL page loads in a browser-style fetch. The LuxiDemo evidence links are pinned to main commit 6544038. USPTO record: U.S. Patent No. 12,824,439 B1, Date of Patent Dec. 8, 2026, https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12824439.

---

# Appendix B. Glossary

Plain-word definitions of the terms used in this paper, at the level of Section 4. They describe what is measured and checked, not how the engine works.

## Tests and workloads

- **Answer and question.** A question is one problem given to the model. An answer is one sampled response to it. The full suite asks 17 questions and samples 8 answers to each, so it has 136 answers, not 136 distinct questions.
- **Full suite (136-answer suite).** The main inference test: 17 problems (4 from AIME 2024 and 13 from MATH-500), 8 sampled answers each, 546,114 generated tokens in total, compared token for token with signed reference records.
- **32-token replay.** A short test: one fixed 63-token prompt, seed 2026, 32 sampled tokens, compared with the signed November 9 H100 NVL record of the same replay. It is quick and cheap, and it is not the full suite.
- **Sampled answer, temperature, seed.** The model picks each next token with some randomness. Temperature sets how much; the seed fixes the random choices, so the same seed should give the same answer if the computation is the same.
- **Token and token id.** A token is a piece of text the model reads or writes. A token id is the number that stands for it. Matching token ids means matching text.
- **Answers in flight.** How many answers the engine works on at the same time. Section 5 reports results at 32, 64 and 128 in flight.
- **Together versus individually.** Running several requests at the same time, compared with running each one on its own. Identical output both ways is what "batch-size invariance" means in this paper.
- **GPU count.** One model split across 1, 2 or 4 GPUs. The question is whether the answers change with the split.
- **Frozen build (v27).** A fixed version of the engine whose source does not change during a test. Results are claimed for a named build and a named job, not for every version.
- **w8a8.** A model stored and run with 8-bit weights and activations, as published by its maker. Used for the 7B and 32B models.
- **Internal measurement.** A test LuxiEdge ran itself. No outside party has yet reproduced the November inference results (Section 10).

## Receipts and verification

- **Byte-identical (bit-identical).** Two outputs are the same in every byte. There is no tolerance: one differing byte is a failure.
- **SHA-256 digest (hash).** A 64-character fingerprint of a file or of data. Any change to the data changes the digest.
- **`SHA256SUMS`.** A list of files and their digests. `sha256sum -c SHA256SUMS` checks every listed file.
- **Per-step logit fingerprint.** A recorded fingerprint of the model's output scores (logits) at each generated token. Matching fingerprints show the model reached the same numbers at every step, not merely the same words.
- **Step Merkle root.** One digest that summarizes all the per-step fingerprints of a run. If any step differs, the root differs.
- **Signed record (bundle).** A file holding a run's tokens, fingerprints, settings and build identity, signed so it cannot be changed without detection.
- **Ed25519 signature and public key.** A standard digital signature. Anyone with the public key can check a signed record; the private key that made it is not published. The November 9 records use the published benchmark key; records made by the public replay package use a key created by each installation.
- **Reference record.** The signed November 9 H100 NVL record that other runs are compared with.
- **Offline verifier.** A small public Python program that checks signatures and compares records. It needs no GPU, no model and no LuxiEdge software.
- **Tamper test.** The verifier edits a copy of a record in specific ways and confirms each edit is rejected.
- **Build identity (`build_sha256`) and engine source identity (`engine_source_sha256`).** Digests of the shipped engine files and of the source they were compiled from, signed into every record so a reader can tell which build produced it.
- **A signature is not a machine.** A signature shows which key signed a record, not which physical machine ran the job. Re-running the job is the separate check.
- **Identical is not correct.** Matching outputs show a computation was reproduced. They do not show an answer is right.

## Hardware and software terms

- **Driver.** The NVIDIA software that lets the operating system use the GPU. On the rented machines in this paper, the provider chooses it.
- **CUDA build (cu126, cu129, cu130).** The version of NVIDIA's GPU libraries bundled with the PyTorch build the package loads, not the system-wide CUDA toolkit.
- **Emulated x86 (qemu).** Running x86 software on a non-x86 machine through an emulator. The SGP4 x86 result was obtained this way, not on native x86 hardware.
- **vLLM normal and batch-invariant modes.** vLLM is a widely used open-source inference server. Its batch-invariant mode aims to give the same output regardless of batch size; normal mode does not.
- **Three-repeat rule.** A speed or performance difference is reported as a result only when it holds across three repeats and lies outside run-to-run noise. Exceptions are labelled next to the figure.

## Workload-specific terms

- **State Equivalence Contract (LuxiQuant).** The promise that updating a risk state step by step reaches the same numbers, and the same authenticated result, as rebuilding it from scratch.
- **Scenario-by-position matrix.** The table LuxiQuant keeps up to date: one row per position, one column per scenario.
- **Authentication step and root.** Computing a digest over the risk state so its integrity can be checked. Matching roots mean two computations of the digest agree. The 11.1x figure is for this step only.
- **Checkpoint.** A point in a replay where the running state is compared with a fresh rebuild.
- **SGP4.** The standard model used to predict satellite orbits from published orbital elements.
- **GIAB, HG002, HG003, HG004.** Genome in a Bottle reference samples with well-studied true variants, used to score variant callers.
- **GATK and its CNN filter.** A widely used open-source variant-calling toolkit, and its optional neural-network filtering step.
- **F1.** A single score that combines missed calls and false calls; 1.0 is perfect.
- **Oasis LMF, PiWind, TIV.** Oasis LMF is an open-source catastrophe loss engine; PiWind is its public example model; TIV is total insured value.
- **Floating point and order of operations.** Computers round each arithmetic step. Adding the same numbers in a different order can give a different last digit, which is why outputs can drift between machines (Section 2).
- **Board power and coefficient of variation (LuxiPhase).** Board power is what the GPU boards report drawing, not wall or rack power. The coefficient of variation is the size of the power swing relative to the average.
- **Evidence gap.** A place where this paper states what is missing instead of filling it in.
