"""Luxi vs vLLM cross-GPU head-to-head comparison (Nov 30 2026).
Usage: python3 cmp_h2h.py RESULTS_DIR OUT.json
Answers keyed by (job_id, sample); identical = every generated token equal."""
import glob, json, os, sys, statistics
D, OUT = sys.argv[1], sys.argv[2]
def luxi(g):
    R = {}
    for f in glob.glob(os.path.join(D, g, 'luxi_full', 'records', 'bundle_*.json')):
        B = json.load(open(f))
        for s, o in enumerate(B['calls'][0]['outputs']): R[(B['job']['job_id'], s)] = list(o)
    return R or None
def vllm(g, f='vllm_bi.json'):
    p = os.path.join(D, g, f)
    if not os.path.exists(p): return None
    return {(r['job_id'], r['s']): r['tokens'] for r in json.load(open(p))['rows']}
def fd(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y: return i
    return min(len(a), len(b))
gpus = sorted(d for d in os.listdir(D) if os.path.exists(os.path.join(D, d, 'DONE')))
res = dict(gpus={}, luxi_pairs=[], vllm_pairs=[])
L = {g: luxi(g) for g in gpus}; V = {g: vllm(g) for g in gpus}
for g in gpus:
    gi = open(os.path.join(D, g, 'gpu.csv')).read().strip().splitlines()[-1]
    fr = os.path.join(D, g, 'luxi_full', 'full_suite_result.json')
    lr = json.load(open(fr)) if os.path.exists(fr) else None
    vj = os.path.join(D, g, 'vllm_bi.json')
    vm = {k: v for k, v in json.load(open(vj)).items() if k != 'rows'} if os.path.exists(vj) else None
    res['gpus'][g] = dict(gpu_csv=gi, luxi_ran=L[g] is not None, luxi_tokens=sum(map(len, L[g].values())) if L[g] else None,
                          luxi_suite=lr, vllm_ran=V[g] is not None, vllm_meta=vm)
for name, S in (('luxi_pairs', L), ('vllm_pairs', V)):
    ok = [g for g in gpus if S[g]]
    for i in range(len(ok)):
        for j in range(i + 1, len(ok)):
            A, B = S[ok[i]], S[ok[j]]; ks = sorted(set(A) & set(B))
            d = [fd(A[k], B[k]) for k in ks if A[k] != B[k]]
            res[name].append(dict(a=ok[i], b=ok[j], answers=len(ks), identical=len(ks) - len(d),
                                  first_split_median=statistics.median(d) if d else None, first_split_min=min(d) if d else None))
json.dump(res, open(OUT, 'w'), indent=1, default=str)
for name in ('luxi_pairs', 'vllm_pairs'):
    print(name)
    for p in res[name]: print(f"  {p['a']:>8} vs {p['b']:<8} identical {p['identical']:3d}/{p['answers']}" + (f"  first split median {p['first_split_median']} min {p['first_split_min']}" if p['first_split_min'] is not None else ''))
print('vllm ran on:', [g for g in gpus if V[g]], ' did not run on:', [g for g in gpus if not V[g]])
