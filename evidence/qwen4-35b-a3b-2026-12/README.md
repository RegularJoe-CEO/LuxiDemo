# Qwen4-35B-A3B on the Luxi engine: same bytes on every tested machine (December 12-18, 2026)

**Question:** does a current open-weight model, Qwen/Qwen4-35B-A3B (Apache-2.0, released December 2026, mixture of experts, 262,144-token context), give the same answers byte for byte on the Luxi engine across GPU models, GPU counts, CPUs, clouds and its full context length?

**Result: yes, on every setup tested.** Every generated token and every step's logit fingerprint matched the H100 reference. vLLM's answers did not repeat. Luxi is slower than vLLM normal mode on typical serving loads.

Internal measurements, not independent validation. This folder is a summary. The per-run records, logs and scripts are kept in LuxiEdge's private engine repository; the public page for this result is [luxiedge.com/proof, section 04](https://luxiedge.com/proof#qwen4-35b-a3b).

## Setup

| Item | Value |
|---|---|
| Model | `Qwen/Qwen4-35B-A3B` in an 8-bit W8A8 file, on the Luxi engine |
| Workload | 128 prompts (64 short, 32 of 4,000 tokens, 24 of 16,000, 8 of 32,000), each run to its end or 2,048 new tokens, greedy and with seeded sampling |
| Long prompt | One 262,144-token prompt made from the SQLite 3.47.2 source code (public domain), with questions about text at 5%, 35%, 66% and 95% depth |
| Layer check | 362 per-layer hashes compared with a CPU definition of the same computation |
| Comparator | vLLM in normal mode and in exact (batch-invariant) mode, with the FP8 checkpoint of the same model. Stock vLLM refuses exact mode on this model; Inferact's fork was used |
| Hardware | NVIDIA GPUs rented on RunPod and Amazon Web Services, CPUs with no GPU, one AMD GPU on RunPod |

## Same answers on every setup

| Setup | Luxi answers identical to the H100 reference |
|---|---|
| 1 GPU: H100, B200, RTX PRO 6000, A100, L40S, A40, RTX A6000 | 896/896 greedy, 896/896 sampled |
| Model split across 2 or 4 GPUs (pipeline and expert splits on A100s and RTX 4090s) | 864/864 greedy, 192/192 sampled |
| Model split across two data centers (A40 + RTX 4090 over the internet), prompts to 32K | 28/28 greedy, 8/8 sampled |
| Answer started on an H100, continued on 2 RTX 4090s, finished on a CPU | 14/14 greedy, 14/14 sampled |
| CPU only, 8 Intel and AMD host CPU models | 44/44 greedy |
| 262K prompt: 10 H100 pods in 4 countries, a B200, an A100 | 5/5 outputs and last-position logits on every one |
| 262K prompt: AMD CPU, no GPU | 1/1 (one of the 5 prompts) |
| 262K prompt, answer started on an H100, continued on an A100, finished on a CPU | 2/2 (262K and 49K prompts), every token |
| AMD GPU: one Instinct MI350X (ROCm 7.2.4, December 18), not yet tuned for speed | 362/362 layer checks, 4K 16/16 and 32K 8/8 answers, 262K 5/5, all equal to the NVIDIA results |
| Amazon Web Services, 1 GPU: RTX PRO 6000 Blackwell Server (December 18) | 362/362 layer checks, 4K 16/16 and 32K 8/8 answers, 262K 5/5 outputs and last-position logits, all equal to the RunPod results |
| Amazon Web Services, 1 GPU: L40S (December 18) | 362/362 layer checks, 4K 16/16 and 32K 4/4 answers, equal to the RunPod results (no 262K run: 48 GB card) |

The matches hold across six NVIDIA architectures, drivers 595.112.07, 595.112.13 and 620.70.10 (AWS), the CPU, and one AMD GPU.

**vLLM:** in normal mode 13 runs gave 13 different answer sets, and at 262K none of 5 answers repeated on the same GPU. vLLM exact mode repeats itself on one GPU but gave 0 identical answers between an H100 and a B200 on every test.

## Amazon Web Services (December 18, 2026)

The same checks on AWS, one machine at a time in us-east-1, with the AWS Deep Learning AMI (NVIDIA driver 620.70.10, newer than any RunPod driver tested) and the same container image and engine files as on RunPod:

| AWS machine | GPU | Host CPU | Result |
|---|---|---|---|
| g7e.4xlarge | RTX PRO 6000 Blackwell Server | Intel Xeon Platinum 8559C | 362/362 layer checks; 4K 16/16 and 32K 8/8 answers the same in every run and batch size and equal to the RunPod results; 262K prompt: 5/5 outputs and last-position logits equal to the RunPod H100 |
| g6e.4xlarge | L40S | AMD EPYC 7R13 | 362/362 layer checks; 4K 16/16 and 32K 4/4 answers the same in every run and batch size and equal to the RunPod results |
| p5.4xlarge | H100 | | not run: AWS had no H100 capacity in any us-east-1 zone, on-demand or spot, on December 18. The H100 is covered by the RunPod runs above. |
On AWS, one startup step needed a small helper outside the engine: AWS's driver does not offer read-only host memory registration, the engine falls back to plain registration, and the fallback left a stale CUDA status code that the next check read as an error. The helper clears it after the fallback. The engine files are unchanged and the outputs are the same bytes. These AWS runs were correctness checks; speed was not compared with vLLM on AWS.

## First run on a fresh machine (December 18, 2026)

The engine compiles and tunes its GPU kernels the first time a machine runs them, and keeps them in a cache on disk. On one RunPod H100 SXM, 250 GSM8K problems at batch 96 (61,387 generated tokens):

| Run | Time | Tokens the same as the December 14 H100 reference |
|---|---|---|
| First run, empty cache | 341.4 s | 250/250 |
| Second run, same cache | 29.6 s | 250/250 |
| New process with a copy of the compiled cache (as when the cache ships with the engine) | 29.3 s | 250/250 |

Shipping the compiled cache with the engine for each GPU type removes this first-run cost. The bytes cannot change: the tuned kernels are exact integer matrix multiplies, so every tile choice gives the same sums. The speed numbers below were all measured after warm-up.

## Speed

Measured on the same pod for every engine. Luxi is slower than vLLM normal mode on typical serving loads and reads prompts more slowly at every length measured.

| Test, one GPU per engine | Luxi vs vLLM normal | Luxi vs vLLM exact |
|---|---|---|
| Dec 15: 26 cells (4K, 32K and short prompts, batch 1 to 128), H100 SXM and B200 | faster in 5 of 26 cells, all at batch 1; otherwise 0.39-0.98x | faster in 25 of 26 cells (H100 SXM 1.30-3.99x) |
| Dec 17: H100 SXM, 253,952-token prompt, batch 1, time to first token | 9.87 s vs 5.94 s (slower) | 9.87 s vs 11.32 s |
| Same test, whole 8,192-token answer | 41.2 s vs 42.7 s | 41.2 s vs 146.1 s |
| Dec 17: H100 SXM, 65,536-token prompt, whole 8,192-token answer | 33.1 s vs 37.8 s | 33.1 s vs 123.4 s |
| Dec 17: B200, 9 cells (4K, 32K and short prompts, batch 1 to 128), vLLM in Inferact's B200 recipe settings (4-bit KV cache, speculative decoding) | 0.43-0.59x (slower on every cell) | 0.55-0.81x (slower on every cell) |

Luxi finishes a long answer first only when the answer is long enough to make up for its slower prompt read: beyond about 1,290 tokens on a 65,536-token prompt and about 5,930 tokens on a 253,952-token prompt. vLLM normal gave a different 8,192-token answer on a second run of the same prompt on all 3 prompts tested.

## Limits

- Internal measurements on rented machines, not independent validation.
- Identical is not the same as correct: on 250 GSM8K problems Luxi answered 239 correctly and the Hugging Face BF16 model 235.
- The 262K prompt is public source code that is probably in the model's training data.
- Luxi runs an 8-bit W8A8 file and vLLM the FP8 or BF16 checkpoint, so their answers are compared only with themselves.
- The AMD Instinct MI350X used an AMD build of the same Luxi kernels. It is not yet tuned for speed: it read the 262K prompt in 75.2 s (H100 10.1 s) and took 16.7 ms per answer token (H100 about 3.8 ms). vLLM was not run on AMD.
- No Apple GPU was tested.
- No binary for this model is public. To test the engine on your own model, workload or GPUs: https://luxiedge.com/contact#gpu-swap-evaluation
