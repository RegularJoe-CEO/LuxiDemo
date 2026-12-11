# LuxiBook - public try

LuxiBook is the free download. It contains the option-book pricer below and [LuxiSize](#included-luxisize-sizing-calculator), the sizing calculator.

Closed binaries from [luxi-quant-engine](https://github.com/RegularJoe-CEO/luxi-quant-engine) **v0.3.0**, built from engine commit `ee4aeec`, the value each binary reports as `git_sha` (`git_dirty=false`). **v0.3.0** replaces the pricing math (`exp`, `ln` and the normal CDF). Prices and Greeks change in their last digits, so every output hash changed. Measured on two CPUs on December 9, 2026 ([`evidence/v0.3.0-cpu-2026-12-09/`](evidence/v0.3.0-cpu-2026-12-09/)), and in CPU and GPU mode on eight NVIDIA GPUs on December 10, 2026 ([`evidence/v0.3.0-gpu-2026-12-10/`](evidence/v0.3.0-gpu-2026-12-10/)): the same output hashes on every machine. v0.2.1 and v0.2.0 stay below as history, with their own downloads and evidence. **No engine source. No NDA.**


**“Unsigned” here means the OS binary is not Apple-notarized / code-signed.**  
It does **not** mean the calculation receipt is unsigned. Receipts are **Ed25519-signed** (`lxq2_…`).

## What changed in v0.3.0

Slower or not yet measured:

- **`ln` alone is slower:** 5.9 ns vs 5.0 ns on an AMD EPYC (Zen 4) Linux VM (18%), 4.2 ns vs 3.7 ns on an Apple M1 Pro (14%). It runs once per position. One core, release build, best of 5, December 9, 2026.
- **GPU mode is not a speed claim.** On December 10, 2026, `--mode gpu` gave the CPU path's output hash on eight NVIDIA GPUs (H200, H100, A100, RTX A6000, RTX 4090, L4, RTX 5090 and RTX PRO 6000) for three books (below). That is a bit-identity result. No GPU timings are published.

Better:

- **Accuracy** against exact values (mpmath, 50 digits). On `example_book.csv` the worst error over prices and all five Greeks is 8.7 ulp; v0.2.1 was up to 1.8e4 ulp on prices and 1.9e8 ulp on Greeks. On `stress_book_a.csv`, v0.2.1 returned a negative put price (-1.13e-15, exact +9.30e-17) and zero deltas where the exact value is not zero; v0.3.0 has the right sign and size on every row.
- **Speed**, pricing 1M random positions on one core: 102 ms vs 497 ms on the AMD EPYC (4.9x faster), 70 ms vs 322 ms on the Apple M1 Pro (4.6x faster). Same conditions as above.
- **`verify` on an older receipt** now says so: `RESULT: FAIL (engine version)`, with both versions named, when the seal and the input hash hold and only the re-price differs. A receipt only re-prices with the engine version that made it. Check v0.2.x receipts with the v0.2.1 binaries below.

## Downloads

| File | Platform | Notes |
|------|----------|--------|
| `luxi-book-macos-arm64` | macOS Apple Silicon | CPU only |
| `luxi-book-linux-x86_64` | Linux x86_64 | CPU only |
| `luxi-book-linux-x86_64-cuda` | Linux x86_64 + NVIDIA | supports `--mode gpu` (v0.3.0 measured on eight NVIDIA GPUs, December 10, 2026) |
| `example_book.csv` | all | synthetic example book |
| `*.sha256` | all | binary checksums (content hash of the download) |
| [`evidence/v0.3.0-cpu-2026-12-09/`](evidence/v0.3.0-cpu-2026-12-09/) | all | v0.3.0 CPU evidence: AMD EPYC Linux, Apple M1 Pro macOS |
| [`evidence/v0.3.0-gpu-2026-12-10/`](evidence/v0.3.0-gpu-2026-12-10/) | Linux x86_64 + NVIDIA | v0.3.0 GPU evidence: eight NVIDIA GPUs, CPU and GPU mode |
| [`evidence/v0.2.1-phi-fix-matrix/`](evidence/v0.2.1-phi-fix-matrix/) | all | v0.2.1 history (old math): five-GPU matrix |
| [`evidence/v0.2.0-matrix/`](evidence/v0.2.0-matrix/) | all | v0.2.0 history (determinism only) |

There is **no** macOS GPU binary. Use the CUDA Linux build only on machines with an NVIDIA driver; without one, `--mode gpu` stops with an error and does not fall back to the CPU.

### Previous version: v0.2.1

For checking v0.2.x receipts. Pinned at LuxiDemo commit `836a992`:

| File | sha256 |
|------|--------|
| [`luxi-book-macos-arm64` (v0.2.1)](https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/836a9929e529911d9e8c521081a94c40f0e741f9/downloads/luxibook/luxi-book-macos-arm64) | `3564b86f2563265ce7a7211f4513a861c75c07d9841e0503f2f9f359a55def6c` |
| [`luxi-book-linux-x86_64` (v0.2.1)](https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/836a9929e529911d9e8c521081a94c40f0e741f9/downloads/luxibook/luxi-book-linux-x86_64) | `b4c14b9e0ceddf86e7a518d36d9ea48e5d6b07c72c331294a90af2100cc53c29` |
| [`luxi-book-linux-x86_64-cuda` (v0.2.1)](https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/836a9929e529911d9e8c521081a94c40f0e741f9/downloads/luxibook/luxi-book-linux-x86_64-cuda) | `ff4dc7b68445f2c653cc8ce746eabc1b81e802036d641228f353ca5e31624a33` |

## Included: LuxiSize sizing calculator

LuxiBook also includes **LuxiSize**, a small free offline calculator CLI for leveraged crypto / retail traders. It is not the LuxiQuant Risk State Engine, and it ships as its own binary, separate from the option pricer above.

Three calculations, each with an **Ed25519-signed** `lxr1_…` calculation receipt (per-install identity):

| Calculation | Example |
|-------------|---------|
| Liquidation price (isolated approx.) | `liq --side long --entry 65000 --leverage 10` → **58825** |
| Position size from risk % | `size --balance 10000 --risk 1 --entry 65000 --stop 63000` → **0.05** base |
| Max $ loss at stop | `risk --size 0.5 --entry 65000 --stop 63000` → **1000** |

| File | Platform |
|------|----------|
| [`luxirisk-macos-arm64`](../../luxirisk/dist/luxirisk-macos-arm64) | macOS Apple Silicon |
| [`luxirisk-linux-x86_64`](../../luxirisk/dist/luxirisk-linux-x86_64) | Linux x86_64 |
| [`luxirisk-windows-x86_64.exe`](../../luxirisk/dist/luxirisk-windows-x86_64.exe) | Windows x86_64 |

The same files, with `.sha256` checksums, are attached to the [`luxirisk-v0.2` release](https://github.com/RegularJoe-CEO/LuxiDemo/releases/tag/luxirisk-v0.2). The binaries are not code-signed: on macOS right-click → Open; on Windows SmartScreen → More info → Run anyway.

```bash
chmod +x luxirisk-macos-arm64
shasum -a 256 -c luxirisk-macos-arm64.sha256
./luxirisk-macos-arm64 liq --side long --entry 65000 --leverage 10
```

Full guide: [`../../luxirisk/README.md`](../../luxirisk/README.md) · formulas: [`../../luxirisk/FORMULAS.md`](../../luxirisk/FORMULAS.md) · test vectors: [`../../luxirisk/test-vectors/`](../../luxirisk/test-vectors/)

## Commands

```bash
# Mac
chmod +x luxi-book-macos-arm64
shasum -a 256 -c luxi-book-macos-arm64.sha256
./luxi-book-macos-arm64 price --book example_book.csv --out report.csv --receipt receipt.json
./luxi-book-macos-arm64 verify --book example_book.csv --receipt receipt.json

# Linux CPU
chmod +x luxi-book-linux-x86_64
./luxi-book-linux-x86_64 price --book example_book.csv --out report.csv --receipt receipt.json
./luxi-book-linux-x86_64 verify --book example_book.csv --receipt receipt.json

# Linux CUDA (NVIDIA required at runtime for --mode gpu)
chmod +x luxi-book-linux-x86_64-cuda
./luxi-book-linux-x86_64-cuda price --book example_book.csv --out report.csv --receipt receipt.json --mode gpu
./luxi-book-linux-x86_64-cuda verify --book example_book.csv --receipt receipt.json --mode gpu
```

Optional: `--stamp` (requires a stamp-enabled build) brackets the run with a public randomness beacon for a **not-before** time bound only - not a two-sided “timestamp.”

First `price` creates a per-install Ed25519 key (mode `0600`) under the platform config directory (or `LUXIQUANT_HOME`). No setup step is required.

Verify a receipt with the same engine version that made it. The current download is v0.3.0; for v0.2.x receipts use the [v0.2.1 binaries](#previous-version-v021).

## Deterministic output (the comparable value)

For **`example_book.csv` only**, the v0.3.0 **output vector hash** is:

`3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b`

ATM_CALL price: `10.4505835721855647` (the textbook value 10.450583572185565, to double precision)  
`book_price` bits: `f53398c067f66240` (full decimal `151.70016507842197`)

Hostile **`stress_book_a.csv`** (237 rows):

`af17096b6031e2b81e822db13b0897a817afc1130e4163d5a67e9645b9c445b7`  
`book_price` = `488338590.91882515`

This hash is **not** the signed receipt string. Two installs can share this hash and still produce **different** `lxq2_…` seals. That is intentional.

### v0.3.0 measured on CPUs (December 9, 2026)

| Machine | OS | Binary | `example_book.csv` | `stress_book_a.csv` | Report CSVs | `verify` | Stress B |
|---------|----|--------|--------------------|---------------------|-------------|----------|----------|
| AMD EPYC (Zen 4) VM, `avx512` | Linux x86_64 | `luxi-book-linux-x86_64`, and `luxi-book-linux-x86_64-cuda` in CPU mode | `3d92aba6…` | `af17096b…` | identical | PASS | 13 of 15 refused |
| Apple M1 Pro, `neon` | macOS 26.6.2 | `luxi-book-macos-arm64` | `3d92aba6…` | `af17096b…` | identical | PASS | 13 of 15 refused |

Each machine's binary also verified the other machine's receipts: PASS. Stress B accepts the same two rows as v0.2.1 (`BAD_SIGMA_SUBNORMAL`, `BAD_T_SUBNORMAL`). Stored receipts, reports and logs: [`evidence/v0.3.0-cpu-2026-12-09/`](evidence/v0.3.0-cpu-2026-12-09/).

**Non-claim:** two CPUs and two books. Not a universal claim for every book or every SKU.

### v0.3.0 measured on GPUs (December 10, 2026)

Eight one-GPU RunPod pods, NVIDIA driver 595.112. Each pod downloaded the two Linux binaries above from the pinned commit, checked their sha256, and ran CPU mode (`luxi-book-linux-x86_64`) and GPU mode (`luxi-book-linux-x86_64-cuda --mode gpu`) on three books. **This is a bit-identity result, not a speed claim.**

| GPU | Architecture, compute capability | Host CPU | `example_book.csv` | `stress_book_a.csv` | Book A | `verify` |
|-----|----------------------------------|----------|--------------------|---------------------|--------|----------|
| H200 | Hopper 9.0 | Intel Xeon Platinum 8568Y+ | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| H100 80GB HBM3 | Hopper 9.0 | Intel Xeon Platinum 8468 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| A100-SXM4-80GB | Ampere 8.0 | AMD EPYC 7742 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| RTX A6000 | Ampere 8.6 | AMD EPYC 7543 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| GeForce RTX 4090 | Ada 8.9 | AMD Ryzen 9 7950X | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| L4 | Ada 8.9 | AMD EPYC 7542 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| GeForce RTX 5090 | Blackwell 12.0 | AMD EPYC 7V13 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |
| RTX PRO 6000 Blackwell Server Edition | Blackwell 12.0 | AMD EPYC 9554 | `3d92aba6…` | `af17096b…` | `a464fcfe…` | PASS |

Each hash cell is the same in CPU mode and GPU mode on that machine. Book A is the February 18, 2025 Deribit BTC options trade-day book (11,317 trades) that [`reproduce.sh`](https://luxiedge.com/downloads/reproduce.sh) rebuilds from public data; v0.3.0 output hash `a464fcfe316fbbde3379c7c43c4cd40c041fdce816759b4970dbf2f1ffa45aea`.

- The GPU report CSVs match the CPU report CSVs except for the `mode` column. The CPU report CSVs are byte-identical to the December 9 CPU folder.
- Changing one implied volatility in one Book A row (15th significant digit) changed the GPU output hash, and `verify` of the original receipt against the changed book returned FAIL, as it should.
- Stress B: 13 of 15 rows refused in both modes, the same two accepted as on the CPU.
- The CUDA download carries the kernel as PTX for compute 8.0 only, so the driver compiled it at run time on every GPU, including both Blackwell GPUs. A separate check ran the kernel's math (`exp`, `ln`, `sqrt`, normal CDF and density, Black-Scholes and Black-76 with five Greeks) on 3,201,037 test lines on each GPU: identical to the CPU reference on all eight.
- Each GPU verified the next GPU's three GPU receipts in `--mode gpu`: 24 of 24 PASS. `verify_receipt.py` checked all 56 seals: PASS.
- Verify a GPU receipt with `--mode gpu`. A CPU-mode `verify` of a GPU receipt reports `[FAIL] mode` by design.

Stored receipts, reports, logs and scripts: [`evidence/v0.3.0-gpu-2026-12-10/`](evidence/v0.3.0-gpu-2026-12-10/).

**Non-claim:** these eight GPUs, one driver branch (595.112), three books. Not a speed claim, and not a claim for other GPUs, drivers or books.

## History: v0.2.1 and v0.2.0 (old math)

Everything in this section was measured with the **old** pricing math. These hashes are reproduced by the v0.2.1 binaries above, not by the current v0.3.0 download.

### v0.2.1 deterministic output

For **`example_book.csv` only**, the v0.2.1 **output vector hash** was:

`4a21b1e708fa5c694bf48237df5e5bd3b94599e6273d07986283c6c6b8e3c97a`

ATM_CALL price: `10.4505835721856215`  
`book_price` bits: `343698c067f66240` (full decimal `151.70016507843832`)

Hostile **`stress_book_a.csv`** (237 rows; post-fix constant on v0.2.1):

`902667a1070b83bff57ac642cf16779d998b5a954c046c450b154237e9e196e2`  
`book_price` = `488338590.9188194`

This hash is **not** the signed receipt string. Two installs can share this hash and still produce **different** `lxq2_…` seals. That is intentional.

### v0.2.1 cross-box matrix after Φ fix

See [`evidence/v0.2.1-phi-fix-matrix/`](evidence/v0.2.1-phi-fix-matrix/). Five GPUs (H200, H100, A100, RTX 5090, RTX 4090): example + stress A bit-identical CPU↔GPU. **Those hosts are not the v0.2.0 matrix pods** - do not merge the tables (e.g. the v0.2.1 4090 host reports `avx2`; the v0.2.0 4090 host reported `avx512`).

**Metadata note on this pack.** The receipts here report `engine_version=0.2.0` and `git_sha=unknown`, because they were produced by a build made from the fix branch before the commit that bumped the version and made `git_sha` a build requirement. The numbers in them are the post-fix numbers: every stress A receipt in this pack carries `output_vector_sha256=902667a1070b83bff57ac642cf16779d998b5a954c046c450b154237e9e196e2` and `book_price=488338590.9188194`, which is what the **v0.2.1** download (pinned links above) reproduces. The v0.2.1 downloads report `engine_version=0.2.1` and the full `git_sha`.

### v0.2.0 cross-box matrix (historical · same CUDA binary on GPU rows)

**Superseded for accuracy.** Kept as determinism evidence on the pre-fix Φ path for `example_book.csv` only.

Measured on engine commits **`b4645c2`** (RTX 4090, H200, H100 A/B) and **`4a86d2a`** (A100, RTX 5090). Receipts from either verify under the v0.2.1 download (pinned links above).

**What this measures:** CPU scalar gold path and the CUDA kernel (device port of `exp`/`ln`/`erf`/`normcdf`/`normpdf`, no vendor `libm` for those five) agree bit for bit on this book - across **Ampere** (A100), **Ada** (RTX 4090), **Hopper** (H100/H200), and **Blackwell** (RTX 5090).

| Device | Arch | Host CPU | GPU UUID | CPU | GPU | CPU↔GPU |
|--------|------|----------|----------|-----|-----|---------|
| **RTX 5090** | Blackwell CC 12.0 · **JIT of sm_80 PTX** (not a baked sm_120 target) | EPYC 9354 · avx512 | `GPU-93ed02cb-…` | PASS | PASS | agree |
| RTX 4090 | Ada sm_89 | EPYC 9254 · avx512 | `GPU-4c59e6d9-…` | PASS | PASS | agree |
| **A100-SXM4-80GB** | Ampere sm_80 | EPYC 7543 · **avx2** (first avx2 x86 host in this matrix) | `GPU-b2a79db3-…` | PASS | PASS | agree |
| H200 | Hopper sm_90 | Xeon 8568Y+ · avx512 | `GPU-2d296bd2-…` | PASS | PASS | agree |
| H100 80GB (A) | Hopper sm_90 | Xeon 8462Y+ · avx512 | `GPU-b3bcc572-…` | PASS | PASS | agree |
| H100 80GB (B) | Hopper sm_90 | Xeon 8462Y+ · avx512 | `GPU-d13abf0e-…` | PASS | PASS | agree |
| Mac Mini (arm64 download) | - | Apple Silicon | - | PASS | n/a | - |

**RTX 5090 code path (strongest row - do not blur with offline sm_120 builds):** the published binary embeds **PTX compiled for sm_80** (`cuda_build`: `features=cuda; PTX sm_80; -fmad=false`). On CC 12.0 the driver **JIT-compiles that PTX at runtime**. There is **no** compiled-in sm_120 (or sm_120f) cubin in this binary. A distinct code-generation path, produced at runtime on hardware newer than the kernel’s PTX target, still matched the CPU scalar path bit for bit on `example_book.csv`.

**A100** is a **measured v0.2.0** row (`4a86d2a`), not a v1-era historical line. Its host reports `host_simd_capability=avx2` (book pricing is still the scalar deterministic path on every host).

**Scope of the table:** 6 NVIDIA GPUs on **5 RunPod public endpoints** - prior three endpoints for 4090 / H200 / both H100 pods, plus **A100** at `38.80.152.72:31171` and **RTX 5090** at `157.157.221.29:54914` - **plus** the published Mac Mini arm64 binary. A100 and 5090 were **not** in the first four-device set; the 5090 endpoint is on a **different public /16** (`157.157` vs `38.80`). No datacenter or region claim is made from the endpoints alone. H100 A and B are **two devices and two installs** (distinct GPU UUIDs and `signer_fp`); they are **not** claimed as separate physical servers.

Stored receipts: [`evidence/v0.2.0-matrix/`](evidence/v0.2.0-matrix/) (`r_cpu.json` / `r_gpu.json` per device; A100 and RTX 5090 also store CSVs and run logs).

#### Same SKU, independent installs (H100 A vs B)

| | H100 (A) | H100 (B) |
|--|----------|----------|
| GPU UUID | `GPU-b3bcc572-…` | `GPU-d13abf0e-…` |
| Install `signer_fp` | (see `evidence/…/h100-a/meta.json`) | (see `evidence/…/h100-b/meta.json`) |
| `output_vector_sha256` | identical | identical |
| `lxq2_` seal | different | different |

**The number is install-independent; the receipt is not.** That is the design.

Also historical (v1-era binary, 2026-08-15 - separate from the measured A100 row above): multi-host RunPod x86 CPU (×3 hosts) + H100/H200 two-run GPU matrix under that older binary.

**Non-claim:** CPU↔GPU agreement is **measured** on the devices above for **`example_book.csv` only**. It is **not** a universal claim for every book or every SKU.

## The signed receipt (per-install; not a published constant)

Scheme: **`luxiquant-receipt-v2`**. Share token prefix: **`lxq2_`**.

The receipt is an Ed25519 seal over a canonical text payload that includes the output vector hash, input hash, build id, device fields (when GPU), and `host_simd_capability` (host CPU feature label - book pricing uses scalar deterministic kernels on every host).

**By design the receipt differs on every install and every device.** Do not compare your `lxq2_…` string to someone else’s. Compare **`output_vector_sha256`**.

`key_custody=file`: while custody is file-backed, **any process running as that user can mint a receipt with that key.** The seal binds the install, not a human identity.

What the receipt proves (use these words):

> The receipt proves that the install holding key *K* asserted this output vector hash, from this input hash, on this build, on this device, using this instruction-path label - and that the assertion was made no earlier than `t(beacon_round)`.

It does **not** prove the number is “correct” (that is textbook unit tests in the private engine). It is **tamper-evident**, not tamper-proof.

## OS binary notes

macOS: right-click → Open if Gatekeeper blocks (binary is **not Apple-notarized**).  
Linux: `chmod +x` then run.  
Always check `*.sha256` before trusting a download.
