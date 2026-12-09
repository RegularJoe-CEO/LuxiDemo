# LuxiBook v0.3.0 - CPU evidence (December 9, 2026)

**CPU only. The v0.3.0 GPU mode has not been run on a GPU yet**, so this folder has no GPU receipt and no CPU to GPU comparison. Two CPUs, two books.

**Do not merge this table with the older folders.** `evidence/v0.2.1-phi-fix-matrix/` and `evidence/v0.2.0-matrix/` were measured with the old pricing math and describe the downloads of their time. Their hashes are reproduced by the v0.2.1 binaries, not by v0.3.0.

## Download measured here

Engine **v0.3.0**, `git_sha` **`ee4aeec0c46f84dfbe0f2d31068c55624771d989`**, `git_dirty=false`.

| File | sha256 |
|------|--------|
| `luxi-book-macos-arm64` | `c308d61c645c0543151a5c5895d84cefea1dfc60372eef0e867485204b70e796` |
| `luxi-book-linux-x86_64` | `b80c2fde4351aed0d4cb7b005cda05637564bdaac28c315a7d0b60202552128a` |
| `luxi-book-linux-x86_64-cuda` | `7f8e39dc1ff6b61e012d0b88872314b45dc1a5145d7ad23c24f333ab66a98c3b` |

The CUDA binary embeds PTX (label `features=cuda; PTX sm_80; -fmad=false`). Here it was run in CPU mode only. The macOS binary needs macOS 11.0 or later; the Linux binaries need glibc 2.34 or later (same as v0.2.1).

## Constant hashes

| Book | `output_vector_sha256` | `book_price` | report CSV sha256 |
|------|------------------------|--------------|-------------------|
| `example_book.csv` (10 rows) | `3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b` | `151.70016507842197` | `bcce365f5c7d36d317f6f4adce19b192670ca3c0df52ed42375cb5f998788428` |
| `stress_book_a.csv` (237 rows) | `af17096b6031e2b81e822db13b0897a817afc1130e4163d5a67e9645b9c445b7` | `488338590.91882515` | `25af0b36ad7b1277d8df36cca137df752be339e91f079e23e59a4980ad9d3766` |

ATM_CALL price: `10.4505835721855647`. Both hashes and both report CSVs are **identical on both machines**. Every `verify` returned PASS.

## Machines

| Dir | Machine | OS | host_simd | Binary |
|-----|---------|----|-----------|--------|
| `amd-epyc-zen4-linux/` | AMD EPYC (Zen 4) Linux VM | Linux x86_64, glibc 2.35 | avx512 | `luxi-book-linux-x86_64`; `luxi-book-linux-x86_64-cuda` in CPU mode (results in `meta.json`, `cuda_binary_cpu_mode`) |
| `apple-m1-pro-macos/` | Apple M1 Pro (MacBook Pro) | macOS 26.6.2 | neon | `luxi-book-macos-arm64` |

`host_simd` is the host's capability, recorded for the record. Pricing is scalar and does not depend on it.

## Cross checks

- Each machine's binary verified the other machine's two receipts: PASS (Linux CPU and Linux CUDA binaries on the Mac receipts; macOS binary on the AMD receipts).
- `verify_receipt.py` (in `downloads/luxibook/`) checks the Ed25519 seal of all four receipts: PASS.
- Each install signs with its own key, so the `lxq2_...` seals differ between the machines while the output hashes are the same. That is intentional.
- On the AMD machine, which has no NVIDIA driver, `luxi-book-linux-x86_64-cuda price ... --mode gpu` stops with `error: no NVIDIA CUDA device / driver failed (NVIDIA driver library not found (libcuda.so)). --mode gpu does not fall back to CPU`, exit 1, and writes no report or receipt.

## Stress B (validation)

15 degenerate rows, one at a time. **13 refused** on both machines. Still accepted, as in v0.2.1: `BAD_SIGMA_SUBNORMAL`, `BAD_T_SUBNORMAL`. Per-row results: `stress_b_cpu.json`.

## Older receipts

`old_receipts_check.txt`: all 17 published CPU receipts in the older folders (7 in `v0.2.0-matrix`, 10 in `v0.2.1-phi-fix-matrix`, all labelled `engine_version=0.2.0`) checked on the Apple M1 Pro.

- v0.2.1 macOS download: 17 of 17 PASS.
- v0.3.0 macOS download: 17 of 17 `RESULT: FAIL (engine version)`, exit 1. The message says the seal and the input hash hold, names both engine versions, and points to the v0.2.1 download. A receipt only re-prices with the engine version that made it.

## Files

Per machine:

| File | What |
|------|------|
| `ex_cpu.csv`, `sa_cpu.csv` | report CSVs for `example_book.csv` and `stress_book_a.csv` |
| `ex_cpu.json`, `sa_cpu.json` | signed receipts |
| `ex_cpu.log`, `sa_cpu.log` | `price` output |
| `ex_cpu_verify.log`, `sa_cpu_verify.log` | `verify` output |
| `stress_b_cpu.json` | stress B, one row at a time |
| `meta.json` | binary sha256, engine version, `git_sha`, hashes, verify results |

`make_evidence.py` produced each machine folder:

```bash
# AMD EPYC Linux
python3 make_evidence.py luxi-book-linux-x86_64 <testdata> amd-epyc-zen4-linux amd-epyc-zen4-linux luxi-book-linux-x86_64-cuda
# Apple M1 Pro macOS
python3 make_evidence.py luxi-book-macos-arm64 <testdata> apple-m1-pro-macos apple-m1-pro-macos
```

It runs in a scratch folder with a fresh signing key (`LUXIQUANT_HOME`), never the machine's own install key. `SHA256SUMS` covers every file in this folder.

## Not measured here

- **GPU.** No v0.3.0 run on any NVIDIA GPU. A GPU run of `--mode gpu` reports `cpu_gpu_match` itself.
- Speed. The speed figures in the download README come from the engine's one-core benchmark on the same two machines, not from this folder.

## Non-claim

Measured for these two CSVs on these two CPUs. Not a universal claim for every book, every CPU, or any GPU.
