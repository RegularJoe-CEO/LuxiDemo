# LuxiEdge vs vLLM 0.25.1 - Throughput on H100 (historical, September 2026)

> **Energy columns are historical measurements only.** LuxiEdge makes no energy-per-token or energy-efficiency claim. Later tests (November 2026) showed no per-token energy advantage over vLLM, so energy is not part of the LuxiEdge story. The joule figures below are kept unchanged as part of the September 2026 record.

**Document type:** Shareable technical brief  
**Status:** Measured on one NVIDIA H100 SXM, Qwen2-7B-Instruct  
**Date:** 2026-09-25/26  

---

## Summary

Luxi runs Qwen2-7B on an H100 with bit-identical results across every batch size we tested (1, 16 and 64 when generating tokens; 1 against 16, 4 and 2 on 2k, 8k and 32k-token prompts), across repeated runs and separate processes. On long prompts (2k to 32k tokens) it was 3–7% faster than vLLM 0.25.1. When generating tokens it matched vLLM's speed. Against vLLM's own deterministic (batch-invariant) mode, Luxi was faster on every test, including 1.5–2.7× faster token generation.

---

## Prefill (long prompts)

Throughput in prompt tokens/s and energy in joules (J) per prompt token.

| Prompt length × batch | vLLM 0.25.1 default | vLLM batch-invariant mode | Luxi (FA3) | Luxi own attention kernel |
|---|---:|---:|---:|---:|
| 2048 × 16 | 44,680 tok/s, 0.01543 J | 43,190, 0.01601 | 46,180, 0.01515 | 44,270, 0.01579 |
| 8192 × 4 | 41,120, 0.01688 | 40,070, 0.01734 | 42,350, 0.01647 | 36,700, 0.01905 |
| 32767 × 1 | 29,980, 0.02269 | 29,240, 0.02325 | 32,190, 0.02162 | 21,820, 0.03158 |

## Decode (token generation)

1024-token prompt, 256 greedy generated tokens. Throughput in output tokens/s and energy in joules (J) per output token.

| Batch | vLLM default | vLLM batch-invariant mode | Luxi (FA3) | Luxi own attention kernel |
|---:|---:|---:|---:|---:|
| 1 | 165.8, 2.645 | 61.69, 5.626 | 165.5, 2.820 | 162.1, 2.784 |
| 16 | 2078, 0.2558 | 941, 0.4233 | 2111, 0.2672 | 1832, 0.2813 |
| 64 | 4875, 0.1313 | 3217, 0.1596 | 4898, 0.1338 | 3740, 0.1511 |

---

## Method (short)

- H100 SXM (RunPod), Qwen2-7B-Instruct, vLLM 0.25.1.
- Engines alternated in matched blocks on the same GPU, 6 runs per cell.
- Energy is from the GPU's NVML total-energy counter, with no idle subtraction.

Full method, determinism results, why generation uses more energy, and what is
borrowed vs Luxi's own: [BENCHMARKS.md](https://github.com/RegularJoe-CEO/LuxiDemo/blob/main/BENCHMARKS.md)

---

## Non-claims

- Not a full multi-tenant serving stack comparison (scheduling, continuous batching product surface, multi-GPU TP/PP).  
- Not wall-plug or PUE.  
- Not a claim of higher open-chat quality than the peer model implementation.

---

## Contact

**LuxiEdge** · e@ewaller.com · [luxiedge.com](https://luxiedge.com)
