# Qwen4-35B-A3B on the Luxi engine: first run on a fresh machine, per GPU type (December 18, 2026)

**Question:** the Luxi engine compiles and tunes its GPU kernels the first time a machine runs them and keeps them in a cache on disk. If a compiled cache for each GPU type ships with the engine, does a fresh machine skip that first-run cost, and are the answers the same bytes?

**Result: yes, on every GPU type tested.** With the shipped cache, the first job in a new process skipped most of the first-run compile time, and every generated token matched the reference and the run that compiled from scratch.

Internal measurements on RunPod, not independent validation. This folder is a summary; the per-run records, logs and the caches themselves are kept in LuxiEdge's private engine repository. The public page for this model is [luxiedge.com/proof, section 04](https://luxiedge.com/proof#qwen4-35b-a3b).

## First 250-problem GSM8K run in a new process

| GPU | Empty cache (compiles on first use) | With the shipped cache | Tokens the same as the reference |
|---|---|---|---|
| A40 | 427.2 s | 104.9 s | 250/250 |
| RTX A6000 (cache built on the A40, same architecture) | 387.3 s | 113.4 s | 250/250 |
| L40S | 461.0 s | 109.1 s | 250/250 |
| A100 SXM 80GB | 550.2 s | 37.6 s | 250/250 |
| RTX PRO 6000 Blackwell Server | 444.4 s | 30.7 s | 250/250 |
| H100 SXM | 341.1 s | 29.5 s | 250/250 |
| B200 | 182.7 s | 21.2 s | 250/250 |

Time is the generation work in the process, after the model is loaded (loading took 69 to 123 s and is the same with or without the cache). GSM8K ran at batch 96 on the 80 GB and larger GPUs and at batch 32 on the 48 GB GPUs, so times are not comparable between those two groups.

## The 4K test as the first job

16 prompts of 4,000 tokens at batch 1 and 16, run as the first job on a machine. The RTX A6000 used the cache built on the A40.

| GPU | Empty cache | With the shipped cache | Answers the same |
|---|---|---|---|
| RTX A6000 | 108.5 s | 26.1 s | 16/16 |
| L40S | 131.9 s | 24.1 s | 16/16 |
| A100 SXM 80GB | 115.2 s | 16.6 s | 16/16 |
| RTX PRO 6000 Blackwell Server | 94.9 s | 13.6 s | 16/16 |
| H100 SXM | 53.9 s | 9.5 s | 16/16 |
| B200 | 39.3 s | 8.3 s | 16/16 |

## How it was measured

- One RunPod pod per GPU type, one at a time, same container image and the same Luxi engine files on each; Qwen/Qwen4-35B-A3B in an 8-bit W8A8 file.
- Each job ran in a fresh process: first with an empty cache, then with a copy of the compiled cache unpacked by a small helper that checks the compiler version and the file hash before using it.
- Every job was compared token by token with the December 14 H100 GSM8K reference and the B200 4,000 and 32,000-token references, and the cached runs with the runs that compiled from scratch.
- The caches are compiled GPU kernels for one compiler version, container and GPU architecture. A different compiler version or GPU architecture compiles on first use, as before.
- The bytes cannot change with the cache: the tuned kernels are exact integer matrix multiplies, so every tile choice gives the same sums, and the comparisons above confirm it.

## Limits

- Internal measurements on rented machines, one run per condition and GPU type; times vary with the host.
- Identical is not the same as correct: on these 250 GSM8K problems Luxi answered 239 correctly.
- Not covered: the AMD Instinct MI350X and CPU-only runs.
- No binary for this model is public. To test the engine on your own model, workload or GPUs: https://luxiedge.com/contact#gpu-swap-evaluation
