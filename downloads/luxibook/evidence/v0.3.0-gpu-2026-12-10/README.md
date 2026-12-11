# LuxiBook v0.3.0 - GPU evidence (December 10, 2026)

**What this measures: bit identity, not speed.** GPU mode is not a speed claim, and no timings are published here. Eight NVIDIA GPUs, three books, one kernel check. Not a claim for every GPU, driver, or book.

Run on December 10, 2026 between 11:48 PM and 11:55 PM US Central (December 11, 05:48 to 05:55 UTC), on eight one-GPU RunPod pods. Each pod downloaded the published v0.3.0 Linux binaries from the pinned LuxiDemo commit `cb7e348` and checked their sha256 before running (`download_check.txt` in each folder).

**Do not merge this table with the older folders.** `evidence/v0.2.1-phi-fix-matrix/` and `evidence/v0.2.0-matrix/` used the old pricing math. The CPU-only v0.3.0 results from December 9 are in `evidence/v0.3.0-cpu-2026-12-09/` and are unchanged.

## Result

On all eight GPUs:

- `--mode gpu` gave the same `output_vector_sha256` as the CPU path, and the same as the published value, on `example_book.csv`, `stress_book_a.csv` and Book A (11,317 trades). Each GPU log prints `cpu_gpu_match: YES (measured)`.
- The GPU report CSVs are identical to the CPU report CSVs except for the `mode` column (`gpu` instead of `cpu`). The CPU report CSVs are byte-identical to the December 9 CPU folder.
- `verify` passed for every CPU receipt (CPU mode) and every GPU receipt (`--mode gpu`).
- The tamper check failed as it should: one implied volatility in one Book A row, changed in its 15th significant digit (9 ulp), gave a different output hash, and `verify` of the original receipt against the changed book returned `RESULT: FAIL` (input and output hash mismatch), exit 1.
- Stress B: 13 of 15 degenerate rows refused in CPU mode and in GPU mode. The same two are accepted as on the CPU (`BAD_SIGMA_SUBNORMAL`, `BAD_T_SUBNORMAL`).
- Kernel check: the GPU ran the LuxiBook pricing kernel's math (`exp`, `ln`, `sqrt`, normal CDF and density, Black-Scholes and Black-76 prices and five Greeks) on 3,201,037 test lines. Output sha256 `204cbd21...0ad24` on every GPU, the same as the CPU reference.
- Cross verify: each GPU re-priced and verified the next GPU's three GPU receipts in `--mode gpu`. 24 of 24 PASS (`cross_verify/`).
- `verify_receipt.py` (in `downloads/luxibook/`) checked the Ed25519 seal of all 56 receipts in this folder: 56 of 56 PASS (`verify_receipt_check.txt`).

## Constant hashes

| Book | Rows | `output_vector_sha256` (CPU and GPU) | `book_price` |
|------|------|--------------------------------------|--------------|
| `example_book.csv` | 10 | `3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b` | `151.70016507842197` |
| `stress_book_a.csv` | 237 | `af17096b6031e2b81e822db13b0897a817afc1130e4163d5a67e9645b9c445b7` | `488338590.91882515` |
| Book A, Deribit BTC options, trade date February 18, 2025 | 11,317 | `a464fcfe316fbbde3379c7c43c4cd40c041fdce816759b4970dbf2f1ffa45aea` | `33842393.33902399` |
| Book A with one volatility changed (tamper check, GPU) | 11,317 | `f40ef8b48c711add469a7e8cab0ab61326ee499bee4db395d0a4632e2e6c513b` | same bits as Book A |

The tamper changes the output vector but not the book total's bits, which is why `verify` checks the full output vector hash and the input hash, not just the total.

Book A is not stored here. It is rebuilt from Deribit's public trade history by `reproduce.sh` (https://luxiedge.com/downloads/reproduce.sh); its `input_sha256` is `7ffb96d4668d7ca795d87888bf99884d0e23653a0bb7ddf6e466d02c2170b39e`. The tamper step is the one `reproduce.sh` runs.

| Report CSV | sha256 |
|------------|--------|
| `example_book.csv`, CPU mode | `bcce365f5c7d36d317f6f4adce19b192670ca3c0df52ed42375cb5f998788428` |
| `example_book.csv`, GPU mode | `2243aa72daf18a062e9aa5945a7c682d49f7e2c6d55221372ae9c2f2e769a066` |
| `stress_book_a.csv`, CPU mode | `25af0b36ad7b1277d8df36cca137df752be339e91f079e23e59a4980ad9d3766` |
| `stress_book_a.csv`, GPU mode | `e92f3fbebb052abfcf96fc2572414697a07914fdcb1c31646c713504dc3e9bc6` |

Each value is the same on all eight machines. CPU and GPU CSVs differ only in the `mode` column.

## Download measured here

Engine **v0.3.0**, `git_sha` **`ee4aeec0c46f84dfbe0f2d31068c55624771d989`**, `git_dirty=false`.

| File | sha256 |
|------|--------|
| `luxi-book-linux-x86_64` | `b80c2fde4351aed0d4cb7b005cda05637564bdaac28c315a7d0b60202552128a` |
| `luxi-book-linux-x86_64-cuda` | `7f8e39dc1ff6b61e012d0b88872314b45dc1a5145d7ad23c24f333ab66a98c3b` |

The CUDA binary embeds the kernel as PTX text for compute 8.0 (`features=cuda; PTX sm_80; -fmad=false`), with no prebuilt GPU code, so the NVIDIA driver compiled it at run time on every GPU here, including the two Blackwell GPUs (compute 12.0). The macOS binary was not part of this run.

## Machines

All pods: one GPU, RunPod secure cloud, Ubuntu 22.04 container (glibc 2.35), NVIDIA driver 595.112.07 or 595.112.13 (CUDA 13.2 driver API).

| Dir | GPU | Compute capability | Driver | Host CPU | host_simd |
|-----|-----|--------------------|--------|----------|-----------|
| `h200/` | NVIDIA H200 | 9.0 (Hopper) | 595.112.07 | Intel Xeon Platinum 8568Y+ | avx512 |
| `h100/` | NVIDIA H100 80GB HBM3 | 9.0 (Hopper) | 595.112.07 | Intel Xeon Platinum 8468 | avx512 |
| `a100/` | NVIDIA A100-SXM4-80GB | 8.0 (Ampere) | 595.112.07 | AMD EPYC 7742 | avx2 |
| `rtx-a6000/` | NVIDIA RTX A6000 | 8.6 (Ampere) | 595.112.07 | AMD EPYC 7543 | avx2 |
| `rtx-4090/` | NVIDIA GeForce RTX 4090 | 8.9 (Ada) | 595.112.13 | AMD Ryzen 9 7950X | avx512 |
| `l4/` | NVIDIA L4 | 8.9 (Ada) | 595.112.07 | AMD EPYC 7542 | avx2 |
| `rtx-5090/` | NVIDIA GeForce RTX 5090 | 12.0 (Blackwell) | 595.112.13 | AMD EPYC 7V13 | avx2 |
| `rtx-pro-6000/` | NVIDIA RTX PRO 6000 Blackwell Server Edition | 12.0 (Blackwell) | 595.112.07 | AMD EPYC 9554 | avx512 |

Full GPU UUIDs are in each GPU receipt (`device_uuid`) and `nvidia-smi.txt`. `host_simd` is recorded for the record; pricing is scalar and does not depend on it. Each pod signed with its own fresh key, so the `lxq2_...` seals differ between machines while the output hashes are the same. That is intentional.

## Verifying a GPU receipt

Verify a GPU receipt with `--mode gpu` on a machine with an NVIDIA GPU:

```bash
./luxi-book-linux-x86_64-cuda verify --book example_book.csv --receipt ex_gpu.json --mode gpu
```

A CPU-mode `verify` of a GPU receipt reports `[FAIL] mode: payload=gpu verify_mode=cpu` by design, even though every other line is OK. The GPU receipt also carries the CPU path's hash (`cpu_output_vector_sha256`), which is the same value.

## Files

Per GPU folder:

| File | What |
|------|------|
| `ex_cpu.*`, `sa_cpu.*`, `bookA_cpu.*` | CPU mode (`luxi-book-linux-x86_64`): report CSV (example and stress A), signed receipt, `price` log, `verify` log |
| `ex_gpu.*`, `sa_gpu.*`, `bookA_gpu.*` | GPU mode (`luxi-book-linux-x86_64-cuda --mode gpu`): the same files |
| `bookT_gpu.json`, `bookT_gpu.log` | Book A with one volatility changed, priced in GPU mode |
| `bookT_vs_bookA_receipt_verify.log` | `verify` of the original Book A GPU receipt against the changed book (expected FAIL) |
| `stress_b_cpu.json`, `stress_b_gpu.json` | stress B, one row at a time, each mode |
| `kernel_gpu_check.txt` | kernel check result on this GPU |
| `nvidia-smi.txt`, `download_check.txt` | GPU, driver, and the sha256 check of the downloaded binaries |
| `meta.json` | binary sha256, engine version, `git_sha`, hashes, verify results |

Book A report CSVs are not stored (11,317 rows each); their sha256 values are in `meta.json`.

Top level: `summary.txt` (one line per GPU), `cross_verify/` (`summary.txt` and the `verify` logs, `on-<gpu>/<other gpu>_<book>_xverify.log`), `verify_receipt_check.txt`, and `tools/`:

- `tools/run_kit.sh`: downloads the two Linux binaries from the pinned commit, checks sha256, runs `make_evidence_gpu.py`.
- `tools/make_evidence_gpu.py`: produces one GPU folder. It runs in a scratch folder with a fresh signing key (`LUXIQUANT_HOME`), never an install key. It also records run times; those were removed from the published `meta.json` and `kernel_gpu_check.txt`, because this folder is not a speed measurement.
- `tools/cross_verify.sh`: verifies another GPU's receipts in `--mode gpu`.

The kernel check program (`kernel_gpu_check`, sha256 `acb12c85226fa5e0f7de99f3d129d5f6ff09a65aedcbe97c0bd32c270f443b67`) and its 3,201,037-line reference are built from the private engine source and are not published. Built with nvcc 12.6, `-O3 -fmad=false`, PTX for compute_80, the same settings as the CUDA download. The reference comes from the engine's CPU path; its sha256 is `204cbd2130422e1528543477d4a7c898ce0f8b90f9a5c3aacceddc2c59b0ad24`. Each GPU reproduced it exactly.

`SHA256SUMS` covers every file in this folder except itself.

## Not measured here

- Speed. GPU mode is not a speed claim.
- Other GPUs, other NVIDIA driver branches, AMD or Apple GPUs. All eight pods ran driver 595.112.
- Books other than the three above.
- The macOS download (see the December 9 CPU folder).

## Non-claim

Measured for these books on these eight GPUs and their host CPUs. Not a universal claim for every book, every GPU, or every driver.
