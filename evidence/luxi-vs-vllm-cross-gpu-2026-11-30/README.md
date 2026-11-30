# Luxi vs vLLM exact mode: same answers on 10 GPU types? (Nov 30 2026)

**Question:** run the same 136 math answers on 10 NVIDIA GPU types. Does each engine give the same answers on every GPU?

**Result:**

- **Luxi: yes.** All 136 answers (546,114 tokens) were byte-identical on all 10 GPU types, across 4 GPU generations
  and 2 driver branches. Every one of the 45 GPU pairs matched 136 of 136, and every run matched the signed Nov 9
  H100 NVL reference records.
- **vLLM 0.34.0 exact mode (`VLLM_BATCH_INVARIANT=1`): no.** It ran on 5 of the 10 GPU types. Inside one chip family
  its answers matched (A40, RTX 3090 and A100 agreed with each other; H100 SXM and H100 NVL agreed with each other).
  Between the two families, **0 of 136 answers matched**. Answers split at a median of token 56, some at the first token.
- **vLLM exact mode did not start on the other 5 GPU types** with this model:
  - Ada (L4, L40S, RTX 4090): crash at startup in `cutlass_scaled_mm_sm89_fp8_batch_invariant_epilogue`. vLLM normal
    mode started and finished on the L40S, so the failure is specific to exact mode.
  - Blackwell (RTX 5090, RTX PRO 6000): `Int8 not supported on SM120. Use FP8 quantization instead`.
- **Speed: not a like-for-like test** (see below). vLLM exact mode was faster on 4 of the 5 GPUs where it ran; Luxi was
  faster on the RTX 3090.

One run per setting. Raw outputs, logs and the exact scripts are in this folder.

## Setup

| Item | Value |
|---|---|
| Model (both engines, same files) | `RedHatAI/DeepSeek-R1-Distill-Qwen-7B-quantized.w8a8` @ `925259de674c80799e9455bfcd2bf50f999022cb` (8-bit weights and activations) |
| Workload (both engines) | 17 problems (4 AIME 2024, 13 MATH-500) x 8 samples = 136 answers, temperature 0.6, top-p 0.95, up to 16,384 new tokens each. Same prompt token ids, taken from the signed Nov 9 records. |
| Luxi | Public replay demo 1.0.1 (`luxi-replay-demo-1.0.1-linux-x86_64.tar.gz`, sha256 `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3`), installed fresh on each pod from the public download. Build `9f7931d9d5457e2f...`, engine `795c71736e22e2f6...`. Command: `./luxi full-suite --device gpu` (32 slots). torch 2.13.0+cu129. |
| vLLM | vLLM 0.34.0, torch 2.14.0+cu132, Python 3.12, `VLLM_BATCH_INVARIANT=1`, prefix caching off, `max_model_len 16823`, `gpu_memory_utilization 0.85`, all 136 requests submitted at once, fixed per-request seeds. Script: `code/vllm_p17.py`. |
| Hardware | RunPod, one GPU per pod, image `runpod/pytorch:2.8.0-py3.11-cuda12.8.1-cudnn-devel-ubuntu22.04`. Drivers are whatever the host had. |

The two engines use different random seeds per answer, so Luxi's answers are not expected to equal vLLM's. The test is
whether each engine agrees **with itself** across GPUs.

## Per GPU

| GPU | Compute cap. | Driver | Luxi: 136 answers vs signed Nov 9 H100 NVL record | Luxi tok/s (32 slots) | vLLM exact mode | vLLM tok/s (136 at once) |
|---|---|---|---|---:|---|---:|
| A40 | 8.6 | 595.112.07 | identical 136/136 | 684.8 | ran | 970.8 |
| RTX 3090 | 8.6 | 580.126.09 | identical 136/136 | 933.0 | ran | 875.4 |
| A100 SXM4 80GB | 8.0 | 595.112.07 | identical 136/136 | 1,350.3 | ran | 1,769.8 |
| L4 | 8.9 | 595.112.07 | identical 136/136 | 287.4 | failed at startup | n/a |
| L40S | 8.9 | 595.112.07 | identical 136/136 | 881.0 | failed at startup (normal mode ran: 1,410.5 tok/s) | n/a |
| RTX 4090 | 8.9 | 595.112.07 | identical 136/136 | 1,028.3 | failed at startup | n/a |
| H100 80GB HBM3 (SXM) | 9.0 | 595.112.07 | identical 136/136 | 2,390.7 | ran | 4,474.9 |
| H100 NVL | 9.0 | 595.112.07 | identical 136/136 | 2,003.7 | ran | 3,773.2 |
| RTX 5090 | 12.0 | 595.112.07 | identical 136/136 | 1,870.9 | failed at startup | n/a |
| RTX PRO 6000 Blackwell Server Edition | 12.0 | 595.112.07 | identical 136/136 | 1,801.4 | failed at startup | n/a |

A second RTX 3090 host on driver 580.65.06 (`results/rtx3090_hostA/`) also gave Luxi 136/136 identical. Its vLLM install
hung for 45 minutes with no download progress, so that pod was replaced; its vLLM logs are kept in `try1_hung/`.

## Answers identical between GPUs (out of 136, every token)

**Luxi:** 45 of 45 pairs identical, 136/136 each (`compare_pairs.json`). Every GPU produced the same 546,114 tokens.

**vLLM exact mode**, the 5 GPUs where it ran:

| | A40 | RTX 3090 | A100 | H100 SXM | H100 NVL |
|---|---:|---:|---:|---:|---:|
| A40 | | 136 | 136 | 0 | 0 |
| RTX 3090 | 136 | | 136 | 0 | 0 |
| A100 | 136 | 136 | | 0 | 0 |
| H100 SXM | 0 | 0 | 0 | | 136 |
| H100 NVL | 0 | 0 | 0 | 136 | |

Ampere GPUs generated 505,928 tokens in total; Hopper GPUs generated 518,939. Between the two groups the first differing
token has median position 56 and minimum 0.

## What this shows and what it does not

- It shows Luxi reproduced the same output bytes on every GPU type tested, from a 24 GB consumer card to H100 and
  Blackwell, using the public download.
- It shows vLLM 0.34.0 exact mode gives one answer per chip family, not one answer across GPUs, and that with this 8-bit
  model it does not run on Ada or Blackwell. These are measurements of vLLM 0.34.0 with this model only. A different
  model format (for example the 16-bit or an FP8 version) could behave differently on Ada and Blackwell; that was not
  tested here.
- The speed numbers are not a fair race: Luxi ran 32 answers at a time (the demo default) and vLLM ran all 136 at once.
  In the Nov 24 multi-GPU test, with both engines on the same settings, Luxi was 0.52x to 0.73x the speed of vLLM
  normal mode on A100 and H100. Do not read this table as Luxi being faster or slower overall.
- Single GPU only, one run per setting, one model.

## Reproduce

```bash
# on a Linux x86_64 pod with one NVIDIA GPU (driver 570+), from this folder
LABEL=mygpu bash code/h2h_pod.sh      # installs Luxi and vLLM, runs both, writes run.log and DONE
python3 code/cmp_h2h.py results/ compare_pairs.json
```

Luxi records are signed by a key generated on each pod and can be checked offline:
`./luxi verify <record> --trusted-key <signer_public_key from luxi_full_suite_result.json>`.

## Files

- `code/`: pod script, vLLM runner, compare and table scripts, the RTX 3090 retry script.
- `results/<gpu>/`: `gpu.csv` and `nvidia-smi.txt` (GPU, driver, vbios), `cpu.txt`, `os.txt`, `run.log`, Luxi logs,
  `luxi_full_suite_result.json`, `luxi_records.tgz` (17 signed records, 136 answers), vLLM logs, `vllm_bi.json.gz`
  (every token of every answer), `vllm_pip_freeze.txt`.
- `compare_pairs.json`: every pairwise comparison. `per_gpu.json`: the per-GPU table above.
- `SHA256SUMS`: checksums of every file in this folder.
