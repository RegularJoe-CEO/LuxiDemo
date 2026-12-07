# Luxi replay demo 1.0.2: temperature 0 and your own prompts, tests of December 7, 2026

Package `luxi-replay-demo-1.0.2-linux-x86_64.tar.gz`, sha256 `e565986948504bbab456e794e17b30748cac0d5141dacdebe37640e47ec8401a`.
Engine files byte-identical to 1.0.1 (`build_sha256` `9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694`);
every shipped file and its sha256 in both releases: [`CHANGES_FROM_1.0.1.txt`](CHANGES_FROM_1.0.1.txt) (56 identical, 4 changed, 0 added).

Machine: RunPod RTX 3090 pod (secure cloud), NVIDIA GeForce RTX 3090, 24 GB, driver 595.112.07 ([`gpu.csv`](gpu.csv)).
Clean install from the tarball: `sha256sum -c`, `./install.sh --gpu`, `./luxi fetch-model`.

## Results

| Test | Result | Files |
|---|---|---|
| `inspect` | version 1.0.2; the out-of-date 1.0.0 note ("Only the first 16 hex digits...") is gone; names the full signed Nov 9 record | [`inspect.json`](inspect.json) |
| `demo --device gpu` (32-token replay) | same token ids and per-step fingerprints as the signed Nov 9 H100 NVL record (exit 0) | [`demo_gpu.log`](demo_gpu.log) |
| `full-suite --device gpu` | 136/136 answers and 546,114 tokens identical to the signed Nov 9 H100 NVL records; own records verify; 615.4 s at 32 slots | [`full_suite.log`](full_suite.log), [`full_suite_result.json`](full_suite_result.json) |
| `make-jobs --temperature 0` + `run`, 8 prompts ([`public_prompts.jsonl`](public_prompts.jsonl)) | 8/8 jobs, all ended at EOS (172 to 611 tokens), all records verify | [`p_run_t0_a/`](p_run_t0_a/) |
| Same temperature-0 jobs run a second time | all token ids and per-step fingerprints identical | [`compare_t0_a_vs_b.json`](compare_t0_a_vs_b.json) |
| Same prompts written by hand as `top_k 1`, temperature 1.0 | identical to the temperature-0 run: the mapping is exactly top-1 decoding | [`compare_t0_vs_topk1.json`](compare_t0_vs_topk1.json) |
| A temperature-0 job handed straight to the engine (what a 1.0.1 user would hit) | stops with the CUDA assertion "index out of bounds" in the sampler (exit 1) | [`raw_temperature0_into_engine_console.log`](raw_temperature0_into_engine_console.log) |
| `run --device cpu`; a job with temperature -0.5 | refused with a clear message (exit 2) | test logs (not published) |

The `inspect`, `demo` and temperature-0 tests ran on the final package above. The full suite ran on the first build of
1.0.2 on the same pod, 11 minutes earlier; the final package differs from it only in documentation text and two
comment/help strings in `cli/luxi_cli.py` (no code path changed). A separate test with 32 third-party prompts at
temperature 0 matched, token for token and fingerprint for fingerprint, records made the same day with `top_k 1` jobs;
those prompts and outputs belong to a study that is not yet public, so they are not in this folder.

Every record here is signed with this installation's own key, public key
`7df94e40b24a84c055e5a4ba71b16fb50fc6ed60773d8c3d5f13fd675d17a788`. Check with
`./luxi verify p_run_t0_a/records/bundle_pub-00-arith-1.json --trusted-key 7df94e40b24a84c055e5a4ba71b16fb50fc6ed60773d8c3d5f13fd675d17a788`.

## What the records show

- `job.sampling` is what the engine ran (`temperature "1.0"`, `top_k 1`, `top_p_pct 100`, seed 2026, `max_new 1024`).
  These values are in the signed receipt and `verify` checks them against the job.
- `job.sampling_requested` is the request as written (temperature 0). It is kept for reading and is not part of the
  signed receipt.

## Limits

- One GPU type (RTX 3090), one pod, one day. The temperature-0 path adds no engine code, so the cross-machine results of
  the unchanged engine files apply to it, but only the RTX 3090 was run here.
- Identical outputs say nothing about whether an answer is correct. At temperature 0 this model answered "Sydney" to
  "Name the capital of Australia" (`pub-07-word-1`), the same on every run.
