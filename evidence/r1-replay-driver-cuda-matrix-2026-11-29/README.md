# Driver and CUDA matrix, short replay (Nov 29 2026)

**What this is.** The public Luxi replay demo 1.0.1 (R1-Distill-Qwen-7B W8A8, closed binary, tarball sha256
`c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3`) run unchanged on RunPod pods, logging the driver,
CUDA and GPU each time. Each run is the 32-token short replay (job `tiny-math500-090`, seed 2026). The package signs a
record and checks every token id and every per-step logit fingerprint against the signed Nov 9 H100 NVL record.

**What it is not.** One 32-token prompt per run, one run per setting. Not the 136-answer suite (see "Full suite" below for
what was and was not run). Not a speed test. Not a test of other models.

## Result

17 runs on 9 pods, 8 GPU models, 3 driver versions, 3 CUDA runtime builds of PyTorch. All 17: same 32 token ids, same per-step
logit fingerprints, same step Merkle root `158ee5ae768cb633afeb89d288642651d0bedada58c0603a57abfd1620a66e6d`
(= the signed Nov 9 H100 NVL record), record signature verifies, same `build_sha256` `9f7931d9...694`.
Token-id hash and per-step-fingerprint hash are the same across all 17 (see `matrix.csv`).

| Pod | GPU | Driver | Driver max CUDA | PyTorch wheels run | Matches Nov 9 |
|---|---|---|---|---|---|
| 3090 | RTX 3090 (secure) | 595.112.07 | 13.2 | cu126, cu129, cu130 | yes x3 |
| 3090c | RTX 3090 (community) | 580.65.06 | 13.0 | cu129 | yes |
| 4090 | RTX 4090 | 595.112.07 | 13.2 | cu126, cu129, cu130 | yes x3 |
| 5090 | RTX 5090 | 595.112.07 | 13.2 | cu129 | yes |
| a40 | A40 | 595.112.07 | 13.2 | cu126, cu129, cu130 | yes x3 |
| a6000 | RTX A6000 | 595.112.07 | 13.2 | cu129 | yes |
| a100pcie | A100 80GB PCIe | 595.112.07 | 13.2 | cu126, cu129, cu130 | yes x3 |
| l4 | L4 | 595.112.07 | 13.2 | cu129 | yes |
| l40sc | L40S (community) | 550.144.03 | 12.4 | cu129 | yes |

## Gaps (read these)

- **Same card on different drivers: one card only.** RTX 3090 on 595.112.07 (pod 3090) and on 580.65.06 (pod 3090c). They
  ran on different hosts (different CPUs: AMD EPYC 7763 vs AMD Ryzen Threadripper PRO), so this is a different host as well as a different driver.
  Every other card was seen on one driver only. RunPod does not let a renter pick the driver; secure-cloud pods all showed 595.112.07 today.
- **The CUDA axis is the PyTorch wheel, not the system toolkit.** The engine's own kernels are compiled (nvcc 12.8.93, static cudart 12.8.90) and
  do not change. What changed between cu126, cu129 and cu130 is the PyTorch 2.13.0 build (and its cuBLAS/cuDNN) the package loads.
  The package pins cu129; cu126 and cu130 are unsupported variants we swapped in on purpose. We tried cu128 and RunPod's PyTorch index has no torch 2.13.0 for it,
  so cu128 was not run (the failed install is kept as `alt_install_cu128_FAILED_no_such_wheel.txt`).
- **The L40S ran on driver 550.144.03, below the package's stated 570 minimum.** It worked and matched. We do not recommend or support it; one run.
- **Not obtained:** driver 570.x or 580.159.x (the Sep 26 and Jul 11 published single-H100 runs used 570.195.03 and 580.159.03 on a different engine build), H100, A100 SXM, and any driver older than 550.
  Community H100 and A100 SXM stock was empty when tried.
- 32 tokens is a short test. The full 136-answer suite was run on one card only (below).
- This build (1.0.1, build_sha256 `9f7931d9...694`, `gpu-gemm=cublas`) is a different build identity from the Nov 9 per-machine builds, as its README says.

## Files

- `matrix.csv`, `matrix.json`: one row per run (GPU, compute capability, driver, driver max CUDA, PyTorch build, token-id hash, per-step fingerprint hash, step Merkle root, match, verify, build hash, host CPU).
- `raw/out_<pod>/`: `gpu.csv` (nvidia-smi), `nvidia_smi_head.txt`, `cpu.txt`, `glibc.txt`, `kernel.txt`, `torch_*.txt`, `demo_*.txt` (full demo output), `records_*/` (signed bundle + summary per run), `run.log`.
- `SHA256SUMS`: sha256 of every file in this folder.

Scripts: `pod_run.sh`, `alt_run.sh` (CUDA wheel swap), `fs_run.sh` (full suite).

## Full suite (136 answers), one card

RTX 3090, secure cloud, driver 595.112.07, PyTorch 2.13.0+cu129 (the pinned build), same package 1.0.1. `luxi full-suite --device gpu`:
**136/136 answers and 546,114 tokens identical to the signed Nov 9 H100 NVL records** (17/17 jobs, no mismatches, own records verify), wall 612.7 s.
Files: `fullsuite_3090_595.112.07/` (`full_suite_result.json`, `fullsuite.txt`, `records/`, `gpu.csv`, `torch.txt`, `run.log`).
Only the build label and `build_sha256` differ from the Nov 9 records, as expected for a different build identity.
**Not done:** the full suite on any other driver. Two attempts at a community RTX 3090 (the 580.65.06 host) never opened an ssh port and were terminated, so
the full suite on a second driver is a gap. Only the 32-token replay covers 580.65.06 and 550.144.03.

## Cost

RunPod balance $8.43 before (billing page) to $7.53 after (API 7.5258 at last read). About $0.90 for all pods, including the
stuck community pods that were terminated. All pods created for this test were terminated; no pre-existing pod was touched.
