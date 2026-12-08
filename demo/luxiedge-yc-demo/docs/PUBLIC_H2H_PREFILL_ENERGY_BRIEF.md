# LuxiEdge vs vLLM 0.25.1 - Throughput on H100 (historical, September 2026)

**Document type:** Shareable technical brief  
**Status:** Measured on one NVIDIA H100 SXM, Qwen2-7B-Instruct  
**Date:** 2026-09-25/26  

---

## Summary

Luxi runs Qwen2-7B on an H100 with bit-identical results across every batch size we tested (1, 16 and 64 when generating tokens; 1 against 16, 4 and 2 on 2k, 8k and 32k-token prompts), across repeated runs and separate processes. On long prompts (2k to 32k tokens) it was 3–7% faster than vLLM 0.25.1. When generating tokens it matched vLLM's speed. Against vLLM's own deterministic (batch-invariant) mode, Luxi was faster on every test, including 1.5–2.7× faster token generation.

---

## Prefill (long prompts)

Throughput in prompt tokens/s.

| Prompt length × batch | vLLM 0.25.1 default | vLLM batch-invariant mode | Luxi (FA3) | Luxi own attention kernel |
|---|---:|---:|---:|---:|
| 2048 × 16 | 44,680 tok/s | 43,190 | 46,180 | 44,270 |
| 8192 × 4 | 41,120 | 40,070 | 42,350 | 36,700 |
| 32767 × 1 | 29,980 | 29,240 | 32,190 | 21,820 |

## Decode (token generation)

1024-token prompt, 256 greedy generated tokens. Throughput in output tokens/s.

| Batch | vLLM default | vLLM batch-invariant mode | Luxi (FA3) | Luxi own attention kernel |
|---:|---:|---:|---:|---:|
| 1 | 165.8 | 61.69 | 165.5 | 162.1 |
| 16 | 2078 | 941 | 2111 | 1832 |
| 64 | 4875 | 3217 | 4898 | 3740 |

---

## Method (short)

- H100 SXM (RunPod), Qwen2-7B-Instruct, vLLM 0.25.1.
- Engines alternated in matched blocks on the same GPU, 6 runs per cell.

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
