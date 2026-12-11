#!/usr/bin/env python3
"""luxi-replay-demo 1.0.3 run-binding tests (CPU, no GPU). Usage: LUXI_PKG=<package dir> python run_tests.py <model dir> <workdir>"""
import copy, glob, hashlib, json, os, subprocess, sys
PKG = os.environ['LUXI_PKG']; MODEL, W = sys.argv[1], sys.argv[2]
PY = sys.executable; CLI = [PY, os.path.join(PKG, 'cli', 'luxi_cli.py')]; VER = [PY, os.path.join(PKG, 'verifier', 'luxi_verify.py')]
HELP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpu_run_jobs.py')
os.makedirs(W, exist_ok=True)
sys.path.insert(0, os.path.join(PKG, 'verifier')); import luxi_verify as LV
from nacl.signing import SigningKey
res = []
def run(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, LUXI_PKG=PKG), **k)
def check(name, ok, detail=''):
    res.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''), flush=True)
def load(d): return {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(os.path.join(d, 'bundle_*.json')))}
def vk(keyfile): return bytes(SigningKey(bytes.fromhex(open(keyfile).read().strip())).verify_key).hex()
KEY = os.path.join(W, 'study_key.hex'); open(KEY, 'w').write(bytes(SigningKey.generate()).hex()); PUB = vk(KEY)

# prompts -> jobs (greedy and sampled)
P = os.path.join(W, 'prompts.jsonl')
open(P, 'w').write('\n'.join(json.dumps(dict(id=f'q{i}', prompt=t)) for i, t in enumerate(
    ['What is 7 times 8? Answer briefly.', 'Name the capital of France in one word.', 'Is 91 prime? Answer yes or no, then stop.'])) + '\n')
r = run(CLI + ['make-jobs', '--prompts', P, '--temperature', '0', '--max-new', '24', '--out', os.path.join(W, 'jobs_greedy'), '--model', MODEL]); check('make-jobs greedy', r.returncode == 0, r.stderr[-200:])
r = run(CLI + ['make-jobs', '--prompts', P, '--temperature', '0.6', '--top-p', '0.95', '--seed', '1', '--max-new', '24', '--out', os.path.join(W, 'jobs_s1'), '--model', MODEL]); check('make-jobs sampled seed 1', r.returncode == 0)
r = run(CLI + ['make-jobs', '--prompts', P, '--temperature', '0.6', '--top-p', '0.95', '--seed', '2', '--max-new', '24', '--out', os.path.join(W, 'jobs_s2'), '--model', MODEL]); check('make-jobs sampled seed 2', r.returncode == 0)

def runjobs(jd, out, ch, rid):
    a = [PY, HELP, '--jobs', os.path.join(W, jd, 'job-*.json'), '--out', os.path.join(W, out), '--model', MODEL, '--key', KEY]
    if ch: a += ['--challenge', ch, '--run-id', rid]
    r = run(a); ok = r.returncode == 0 and 'verifies' in r.stdout and 'Error' not in r.stderr
    return ok, r

# 1. two runs, different challenges, same hardware/jobs
ok1, r1 = runjobs('jobs_greedy', 'A', 'r2-chal-3090a-5c1f0e9a77d2', 'R2-3090-A'); check('run A (greedy, challenge A) signs and verifies itself', ok1, r1.stderr[-300:])
ok2, r2 = runjobs('jobs_greedy', 'B', 'r2-chal-3090b-0b7e44d1c9a8', 'R2-3090-B'); check('run B (greedy, challenge B) signs and verifies itself', ok2, r2.stderr[-300:])
ok3, r3 = runjobs('jobs_greedy', 'A_again', 'r2-chal-3090a-5c1f0e9a77d2', 'R2-3090-A'); check('run A repeated with the same challenge and run id', ok3)
A, B, A2 = load(os.path.join(W, 'A')), load(os.path.join(W, 'B')), load(os.path.join(W, 'A_again'))
check('3 records per run', len(A) == len(B) == 3)
for tag, d, ch, rid in (('A', 'A', 'r2-chal-3090a-5c1f0e9a77d2', 'R2-3090-A'), ('B', 'B', 'r2-chal-3090b-0b7e44d1c9a8', 'R2-3090-B')):
    allok = True
    for fn in sorted(os.listdir(os.path.join(W, d))):
        if not fn.startswith('bundle_'): continue
        r = run(VER + ['verify', os.path.join(W, d, fn), '--trusted-key', PUB, '--expect-challenge', ch, '--expect-run-id', rid, '--require-binding'])
        allok &= r.returncode == 0
    check(f'luxi verify passes for every record of run {tag}, expecting its own challenge and run id', allok)
same_out = all(A[k]['calls'][0]['outputs'] == B[k]['calls'][0]['outputs'] and A[k]['calls'][0]['fps'] == B[k]['calls'][0]['fps'] for k in A)
check('outputs, token ids and fingerprints identical between run A and run B', same_out)
env_diff = all(A[k]['receipts'][0]['receipt'] != B[k]['receipts'][0]['receipt'] for k in A)
check('signed envelopes are DISTINCT between run A and run B for every job', env_diff)
check('same challenge + run id + same output gives a byte-identical envelope (expected: only the challenge separates runs)',
      all(A[k]['receipts'][0]['receipt'] == A2[k]['receipts'][0]['receipt'] for k in A))
f = LV.parse_payload(A[sorted(A)[0]]['receipts'][0]['payload'])
check('payload carries challenge, run id, binding schema and scope', f['challenge'] == 'r2-chal-3090a-5c1f0e9a77d2' and f['run_id'] == 'R2-3090-A' and f['binding_schema'] == LV.BIND_SCHEMA and 'no hardware attestation' in f['binding_scope'])
check('payload carries the requested sampling; temperature 0 request signed as 0.0 while the engine ran top_k 1 / temperature 1.0',
      f['req_temperature'] == '0.0' and f['temperature'] == '1.0' and f['top_k'] == '1' and f['req_top_k'] == '0' and f['req_seed'] == '2026' and f['req_max_new'] == '24' and f['req_top_p_pct'] == '100', json.dumps({k: v for k, v in f.items() if k.startswith('req_') or k in ('temperature', 'top_k')}))

# 2. wrong expectations
k0 = os.path.join(W, 'A', sorted(os.listdir(os.path.join(W, 'A')))[0])
check('verify rejects a record when you expect a different challenge', run(VER + ['verify', k0, '--trusted-key', PUB, '--expect-challenge', 'r2-chal-3090b-0b7e44d1c9a8']).returncode == 1)
check('verify rejects a record when you expect a different run id', run(VER + ['verify', k0, '--trusted-key', PUB, '--expect-run-id', 'R2-3090-B']).returncode == 1)
check('verify rejects a wrong trusted key', run(VER + ['verify', k0, '--trusted-key', vk(KEY)[:-1] + ('0' if vk(KEY)[-1] != '0' else '1')]).returncode == 1)

# 3. tamper: edit every bound field in each way
def mutate(X, how):
    X = copy.deepcopy(X); r = X['receipts'][0]; f = LV.parse_payload(r['payload'])
    if how.startswith('payload:'):
        key = how[8:]; new = {'challenge': 'other-challenge', 'run_id': 'R2-other', 'req_temperature': '0.7', 'req_top_p_pct': '90', 'req_top_k': '5', 'req_seed': '7', 'req_max_new': '25'}[key]
        r['payload'] = r['payload'].replace(f'{key}={f[key]}\n', f'{key}={new}\n')
    elif how == 'job-requested-seed': X['job']['sampling_requested']['seed'] = 7
    elif how == 'job-requested-temp': X['job']['sampling_requested']['temperature'] = 0.7
    elif how == 'mirror': X['binding']['challenge'] = 'other'
    elif how == 'strip': r['payload'] = ''.join(l + '\n' for l in r['payload'].split('\n') if l and l.split('=', 1)[0] not in LV.BINDING_FIELDS)
    elif how == 'resign-forged':
        r['payload'] = r['payload'].replace(f'challenge={f["challenge"]}\n', 'challenge=forged\n'); LV.resign_all(X, SigningKey.generate())
    return X
KB = sorted(A)[0]
for how in ['payload:challenge', 'payload:run_id', 'payload:req_temperature', 'payload:req_top_p_pct', 'payload:req_top_k', 'payload:req_seed', 'payload:req_max_new',
            'job-requested-seed', 'job-requested-temp', 'mirror', 'strip', 'resign-forged']:
    e, _ = LV.verify(mutate(A[KB], how), PUB)
    check(f'tamper "{how}" makes verify fail', bool(e), (e[0][:90] if e else 'ACCEPTED'))
check('untouched record still verifies', not LV.verify(A[KB], PUB)[0])
r = run(VER + ['tamper-test', k0, '--trusted-key', PUB]); T = json.loads(r.stdout)
check('built-in tamper-test: original accepted, every edit rejected (' + str(len(T['results'])) + ' cases)', T['all_edits_rejected_and_original_accepted'] and r.returncode == 0)
check('built-in tamper-test includes challenge, run id and sampling cases', sum('challenge' in x['test'] or 'run id' in x['test'] or 'requested' in x['test'] for x in T['results']) >= 8)

# 4. compare-dirs across distinct challenges
r = run(VER + ['compare-dirs', os.path.join(W, 'A'), os.path.join(W, 'B'), '--require-distinct', '--out', os.path.join(W, 'compare_A_B.json')]); S = json.loads(r.stdout)
check('compare-dirs A vs B: exit 0, all outputs identical, all runs distinguishable', r.returncode == 0 and S['all_outputs_identical'] and S['all_runs_distinguishable'], f'answers {S["answers_identical"]}/{S["answers"]}, tokens {S["tokens_a"]}/{S["tokens_b"]}')
check('compare-dirs lists binding differences separately (challenge, run_id) and no engine/other differences', S['run_binding_field_diffs'] == ['challenge', 'run_id'] and S['engine_or_build_field_diffs'] == [] and not S['mismatches'])
r = run(VER + ['compare-dirs', os.path.join(W, 'A'), os.path.join(W, 'A_again'), '--require-distinct']); S2 = json.loads(r.stdout)
check('compare-dirs A vs repeat-of-A (same challenge, same run id): outputs identical but exit 1 with --require-distinct', r.returncode == 1 and S2['all_outputs_identical'] and not S2['all_runs_distinguishable'] and S2['jobs_signed_envelopes_identical'] == 3)
r = run(VER + ['compare-dirs', os.path.join(W, 'A'), os.path.join(W, 'A_again')]); check('without --require-distinct the same pair exits 0 (outputs are the question)', r.returncode == 0)
r = run(VER + ['compare', os.path.join(W, 'A', KB), os.path.join(W, 'B', KB), '--require-distinct']); C1 = json.loads(r.stdout)
check('compare (single record) A vs B: identical outputs, distinct envelopes', r.returncode == 0 and C1['outputs_identical'] and not C1['signed_envelopes_identical'] and C1['runs_distinguishable'])

# 5. differing outputs stay separated from binding differences
ok, r = runjobs('jobs_s1', 'S1', 'r2-chal-4090-aaaa1111', 'R2-4090'); ok2, r_ = runjobs('jobs_s2', 'S2', 'r2-chal-a100-bbbb2222', 'R2-A100'); check('sampled runs (seed 1, seed 2) with different challenges', ok and ok2, (r.stderr + r_.stderr)[-300:])
r = run(VER + ['compare-dirs', os.path.join(W, 'S1'), os.path.join(W, 'S2')]); S3 = json.loads(r.stdout)
check('compare-dirs separates differing outputs (exit 1, mismatches listed, first mismatch located) from run-binding differences',
      r.returncode == 1 and not S3['all_outputs_identical'] and S3['mismatches'] and 'first_mismatch' in S3['mismatches'][0] and 'challenge' in S3['run_binding_field_diffs'] and S3['answers_identical'] < S3['answers'],
      f'answers identical {S3["answers_identical"]}/{S3["answers"]}')
check('differing job records are reported with output_field_diffs, not hidden behind challenge differences', all('output_field_diffs' in m for m in S3['mismatches']))

# 6. old records and the Nov 9 reference
ref = glob.glob(os.path.join(PKG, 'reference', 'nov09_h100_nvl_signed', 'full_suite', '*.json'))[0]; BENCH = open(os.path.join(PKG, 'reference', 'keys', 'luxi_benchmark_key_2026-11.pub')).read().split()[0]
r = run(VER + ['verify', ref, '--trusted-key', BENCH]); R = json.loads(r.stdout)
check('Nov 9 signed reference record (older schema) still verifies, reported as unbound', r.returncode == 0 and R['run_binding']['status'] == 'unbound')
check('--require-binding rejects an older, unbound record', run(VER + ['verify', ref, '--trusted-key', BENCH, '--require-binding']).returncode == 1)
r = run(VER + ['compare', ref, ref]); check('compare of an older record with itself still works', r.returncode == 0)
old = os.environ.get('OLD102_RECORD')
if old:
    ok = run(VER + ['verify', old, '--trusted-key', os.environ['OLD102_KEY']]).returncode == 0
    check('a record made by 1.0.2 (CPU demo, temperature 0.6) verifies with the 1.0.3 verifier', ok)
    r = run(VER + ['compare', old, os.path.join(W, 'tiny_bound.json')]) if os.path.exists(os.path.join(W, 'tiny_bound.json')) else None

# 7. argument checks
d = os.path.join(W, 'argchk')
for args, label in ((['--challenge', 'abc'], 'challenge without run id'), (['--run-id', 'R1'], 'run id without challenge'), (['--challenge', 'has space', '--run-id', 'R1'], 'challenge with a space'),
                    (['--challenge', 'ok', '--run-id', 'bad id!'], 'run id with illegal characters')):
    r = run(CLI + ['demo', '--device', 'cpu', '--model', MODEL, '--out', d] + args); check(f'demo rejects {label} (exit 2)', r.returncode == 2, r.stderr.strip()[-90:])

# 8. engine files unchanged
old_pkg = os.environ.get('OLD_PKG')
if old_pkg:
    BI = json.load(open(os.path.join(PKG, 'BUILD_INFO.json'))); BO = json.load(open(os.path.join(old_pkg, 'BUILD_INFO.json')))
    sh = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    same = all(sh(os.path.join(PKG, 'engine', n)) == sh(os.path.join(old_pkg, 'engine', n)) for n in BI['build_files'])
    check('all engine build files byte-identical to 1.0.2', same)
    check('build_sha256 unchanged: ' + BI['build_sha256'], BI['build_sha256'] == '9f7931d9d5457e2f9e48241836ae741eff6100a7140d9863967f8c42417a6694' == BO['build_sha256'])
    same2 = all(sh(os.path.join(PKG, p)) == sh(os.path.join(old_pkg, p)) for p in ['reference/keys/luxi_benchmark_key_2026-11.pub', 'fixtures/tiny/fixture.json', 'fixtures/full_suite/fixture.json'])
    check('fixtures and public key byte-identical to 1.0.2', same2)
n = sum(1 for x in res if x[1]); print(f'\n{n}/{len(res)} checks passed'); json.dump([dict(test=a, passed=b, detail=c) for a, b, c in res], open(os.path.join(W, 'results.json'), 'w'), indent=1)
sys.exit(0 if n == len(res) else 1)
