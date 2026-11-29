# Second full 136-answer suite on a different driver (Nov 29 2026)

Addition to `evidence/r1-replay-driver-cuda-matrix-2026-11-29/` (that folder is unchanged). It closes the gap named there:
the full suite had run on one driver only.

**Setup.** Luxi replay demo release 1.0.1, unchanged (tarball sha256 `c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3`,
build_sha256 `9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694`), `luxi full-suite --device gpu`, RunPod community cloud.

| | Run 1 (earlier folder) | Run 2 (this folder) |
|---|---|---|
| GPU | RTX 3090 | RTX 3090 |
| Driver | 595.112.07 | **580.65.06** (driver max CUDA 13.0) |
| PyTorch CUDA build | 2.13.0+cu129 | 2.13.0+cu129 (the pinned build) |
| Host CPU | AMD EPYC 7763 | AMD Ryzen Threadripper PRO 5995WX |
| Answers identical to signed Nov 9 H100 NVL records | 136/136 | **136/136** |
| Tokens | 546,114 | **546,114** |
| Jobs identical | 17/17 | 17/17 |
| Own records verify | yes | yes |
| Wall time | 612.7 s | 759.1 s |

Both runs match the same Nov 9 reference, so run 1 and run 2 match each other. Only the build label and `build_sha256` differ from the Nov 9
records, as expected for a different build identity.

**Limits.** Same card model but a different host (the CPUs differ), not the identical machine. The CUDA build was the pinned cu129 only; the
cu126/cu130 variants were short-replay only (see the earlier folder). Driver 580.65.06 is not the 580.159.x of the Jul 11 published run. No H100,
no 570.x (community H100 and A100 SXM had no stock, and the other community pods that came up were 550.144.03, below the 570 minimum). Wall time is not a speed test.

Files: `fullsuite_3090_580.65.06/` (`full_suite_result.json`, `fullsuite.txt`, `records/`, `gpu.csv`, `nvidia_smi_head.txt`, `cpu.txt`, `torch.txt`, `run.log`), `fs_run.sh`, `SHA256SUMS`.
