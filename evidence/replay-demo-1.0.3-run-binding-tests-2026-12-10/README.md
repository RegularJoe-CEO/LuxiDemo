# luxi-replay-demo 1.0.3: run-binding tests (CPU, no GPU)

Date: 2026-12-10. Package: `downloads/luxi-replay-demo/luxi-replay-demo-1.0.3-linux-x86_64.tar.gz`.
Tests ran on a Linux x86_64 CPU machine with the pinned model files (revision `925259de674c80799e9455bfcd2bf50f999022cb`) and the
CPU replay path of the unchanged engine. The GPU path (`lx_evalrun`) was not run: see "Not tested".

- `run_tests.py`: the 51 checks. `test_output.txt` / `results.json`: their output (51/51 passed).
- `cpu_run_jobs.py`: test helper that runs job files through `lx_replay.run_job` on the CPU with the same job loading, signing hook
  and record checks that `luxi run` uses on a GPU.
- `records_run_A/`, `records_run_B/`: the signed records of two greedy runs of the same three jobs with different challenges
  (`r2-chal-3090a-5c1f0e9a77d2` / `R2-3090-A` and `r2-chal-3090b-0b7e44d1c9a8` / `R2-3090-B`), signed with the throwaway key in `test_public_key.txt`.
  Outputs identical, envelopes distinct. `compare_A_B.json` is `luxi compare-dirs --require-distinct` on them.
- `wrapper_diff_1.0.2_to_1.0.3.patch`: every change to `cli/luxi_cli.py` and `verifier/luxi_verify.py`.

The prompts are three short test questions, not Council of AI material. These records prove the signing and checking logic, not
cross-hardware reproducibility.

## What was checked
Two runs with different challenges give distinct signed envelopes that both pass `luxi verify` with the challenge and run id expected;
the same challenge and run id repeated gives a byte-identical envelope; every edit to the challenge, run id or a requested setting (in
the receipt, the job, the readable copy, stripped, or re-signed with another key) is rejected; `compare-dirs` keeps identical and
differing outputs apart from binding differences; 1.0.2 and Nov 9 records still verify (reported unbound); arguments are validated;
engine files, `build_sha256`, fixtures and the public key are byte-identical to 1.0.2.

## Not tested
- `luxi run` on a GPU (`lx_evalrun`). It signs through the same receipt module, which the CPU path proves is wrapped, but a
  one-job GPU smoke test is still needed before release.
