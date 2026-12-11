#!/usr/bin/env python3
"""Test helper (CPU): runs job files the way `luxi run` does on a GPU (same load_user_job, same signing hook, same record checks),
but on the CPU path through lx_replay.run_job, so the 1.0.3 run binding can be tested without a GPU. Not part of the package."""
import argparse, glob, json, os, sys
PKG = os.environ['LUXI_PKG']
sys.path.insert(0, os.path.join(PKG, 'cli'))
import luxi_cli as C
ap = argparse.ArgumentParser()
ap.add_argument('--jobs'); ap.add_argument('--out'); ap.add_argument('--model'); ap.add_argument('--key')
ap.add_argument('--challenge', default=''); ap.add_argument('--run-id', default='')
a = ap.parse_args()
C.engine_env()
import torch, lx_replay as R
from lx_engine import LxModel
torch.set_num_threads(16)
jobs = [C.load_user_job(f)[0] for f in sorted(glob.glob(a.jobs)) if not f.endswith('jobs_manifest.json')]
C.install_binding({j['job_id']: j for j in jobs}, a.challenge, a.run_id)
C.check_weights(a.model, full=False)
sk, _ = C.signing_key(a.key)
m = LxModel(a.model, dev='cpu', maxB=1, maxctx=C.MAXCTX); m.mdir = a.model
os.makedirs(a.out, exist_ok=True)
pub = bytes(sk.verify_key).hex()
for j in jobs:
    B = R.run_job(m, j, 'cpu', sk)
    B['binding'] = C.binding_block(a.challenge, a.run_id)
    errs = C.own_verify(B, pub, a.challenge, a.run_id)
    json.dump(B, open(os.path.join(a.out, f'bundle_{j["job_id"]}.json'), 'w'))
    print(j['job_id'], 'verifies' if not errs else errs)
