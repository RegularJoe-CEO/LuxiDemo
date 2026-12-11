#!/usr/bin/env python3
"""Produce one LuxiBook v0.3.0 GPU evidence entry.

Same layout as evidence/v0.2.1-phi-fix-matrix/<device>/ (ex_cpu, sa_cpu, ex_gpu,
sa_gpu, stress_b_cpu.json, meta.json), plus the Deribit Book A trade-day book in
both modes, the one-digit tamper check in GPU mode, and the GPU run of the
kernel bit check (cuda/host_check/kernel_gpu_check.cu).

usage: make_evidence_gpu.py CPU_BIN CUDA_BIN TESTDATA_DIR BOOKA_DIR OUT_DIR LABEL KERNEL_CHECK REF_TXT

Runs in a scratch directory with relative book paths, with a fresh signing key
(LUXIQUANT_HOME inside the scratch area), never an install key.
"""
import hashlib, json, os, platform, shutil, subprocess, sys, tempfile, time

cpu_bin, cuda_bin, testdata, booka_dir, out, label, kcheck, ref = sys.argv[1:9]
cpu_bin, cuda_bin, kcheck, ref = map(os.path.abspath, (cpu_bin, cuda_bin, kcheck, ref))
os.makedirs(out, exist_ok=True)
out = os.path.abspath(out)

PINS = {
    'example': '3d92aba65f5b902c1954d337399b885878f45bb145a4320e60960cf6c4a30d9b',
    'stress_a': 'af17096b6031e2b81e822db13b0897a817afc1130e4163d5a67e9645b9c445b7',
    'book_a': 'a464fcfe316fbbde3379c7c43c4cd40c041fdce816759b4970dbf2f1ffa45aea',
    'book_a_tampered': 'f40ef8b48c711add469a7e8cab0ab61326ee499bee4db395d0a4632e2e6c513b',
}
REF_SHA = '204cbd2130422e1528543477d4a7c898ce0f8b90f9a5c3aacceddc2c59b0ad24'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(args, cwd, env):
    t = time.time()
    p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr, time.time() - t


work = tempfile.mkdtemp(prefix='luxibook_gpu_ev_')
env = dict(os.environ, LUXIQUANT_HOME=os.path.join(work, 'key_home'))
for b in ('example_book.csv', 'stress_book_a.csv', 'stress_book_b.csv'):
    shutil.copy(os.path.join(testdata, b), os.path.join(work, b))
for b in ('book_2025-02-18.csv', 'book_tampered.csv'):
    shutil.copy(os.path.join(booka_dir, b), os.path.join(work, b))


def smi(q):
    try:
        return subprocess.run(['nvidia-smi', '--query-gpu=' + q, '--format=csv,noheader'],
                              capture_output=True, text=True).stdout.strip().splitlines()[0]
    except Exception as e:
        return 'error: %s' % e


try:
    smi_head = subprocess.run(['nvidia-smi'], capture_output=True, text=True).stdout
except Exception as e:
    smi_head = 'nvidia-smi failed: %s\n' % e
cuda_ver = ''
for ln in smi_head.splitlines():
    if 'CUDA Version' in ln:
        cuda_ver = ln.split('CUDA Version:')[1].split()[0]
cpu_model = ''
try:
    for ln in open('/proc/cpuinfo'):
        if ln.startswith('model name'):
            cpu_model = ln.split(':', 1)[1].strip()
            break
except Exception:
    pass

meta = {
    'label': label,
    'date_utc': time.strftime('%Y-%m-%d %H:%M', time.gmtime()),
    'hostname': platform.node(),
    'os': platform.platform(terse=True),
    'host_cpu': cpu_model,
    'gpu_name': smi('name'),
    'gpu_driver': smi('driver_version'),
    'gpu_compute_cap': smi('compute_cap'),
    'driver_cuda_version': cuda_ver,
    'cpu_binary': os.path.basename(cpu_bin),
    'cpu_binary_sha256': sha(cpu_bin),
    'cuda_binary': os.path.basename(cuda_bin),
    'cuda_binary_sha256': sha(cuda_bin),
}
open(os.path.join(out, 'nvidia-smi.txt'), 'w').write(smi_head)

times = {}


def price_and_verify(bin_path, book, stem, mode, keep_csv=True):
    args = [bin_path, 'price', '--book', book, '--out', stem + '.csv', '--receipt', stem + '.json']
    if mode == 'gpu':
        args += ['--mode', 'gpu']
    code, so, se, dt = run(args, work, env)
    times[stem] = round(dt, 4)
    log = so + se
    open(os.path.join(out, stem + '.log'), 'w').write(log)
    if code != 0:
        return {'price_exit': code, 'error': log[-2000:]}
    vargs = [bin_path, 'verify', '--book', book, '--receipt', stem + '.json']
    if mode == 'gpu':
        vargs += ['--mode', 'gpu']
    vcode, vso, vse, vdt = run(vargs, work, env)
    times[stem + '_verify'] = round(vdt, 4)
    open(os.path.join(out, stem + '_verify.log'), 'w').write(vso + vse)
    r = json.load(open(os.path.join(work, stem + '.json')))
    shutil.copy(os.path.join(work, stem + '.json'), os.path.join(out, stem + '.json'))
    csv_sha = sha(os.path.join(work, stem + '.csv'))
    # report rows carry a mode column (cpu or gpu); hash the file with that column blanked
    rows = open(os.path.join(work, stem + '.csv')).read().splitlines()
    hdr = rows[0].split(',') if rows else []
    mi = hdr.index('mode') if 'mode' in hdr else None
    if mi is not None:
        rows = [','.join('' if i == mi else v for i, v in enumerate(r.split(','))) for r in rows]
    same_key = hashlib.sha256('\n'.join(rows).encode()).hexdigest()
    if keep_csv:
        shutil.copy(os.path.join(work, stem + '.csv'), os.path.join(out, stem + '.csv'))
    d = {
        'output_vector_sha256': r['output_vector_sha256'],
        'book_price': r['book_price'],
        'row_count': r.get('row_count'),
        'report_csv_sha256': csv_sha,
        'report_csv_same_key': same_key,
        'verify_pass': vcode == 0 and 'RESULT: PASS' in (vso + vse),
        'engine_version': r.get('engine_version'),
        'git_sha': r.get('git_sha'),
    }
    if mode == 'gpu':
        d['cpu_output_vector_sha256_in_receipt'] = r.get('cpu_output_vector_sha256')
        d['cpu_gpu_match_line'] = [l.strip() for l in log.splitlines() if 'cpu_gpu_match' in l]
        for k in ('device_name', 'device_uuid', 'compute_capability', 'kernel', 'kernel_sha256', 'cuda_build', 'phi_impl'):
            d[k] = r.get(k)
    return d


books = (('example_book.csv', 'ex', 'example', True), ('stress_book_a.csv', 'sa', 'stress_a', True),
         ('book_2025-02-18.csv', 'bookA', 'book_a', False))
results = {}
for book, stem, key, keep in books:
    c = price_and_verify(cpu_bin, book, stem + '_cpu', 'cpu', keep)
    g = price_and_verify(cuda_bin, book, stem + '_gpu', 'gpu', keep)
    results[key] = {'cpu': c, 'gpu': g}
    meta[key] = {
        'pin': PINS[key],
        'output_vector_sha256_cpu': c.get('output_vector_sha256'),
        'output_vector_sha256_gpu': g.get('output_vector_sha256'),
        'book_price_cpu': c.get('book_price'),
        'book_price_gpu': g.get('book_price'),
        'row_count': c.get('row_count'),
        'report_csv_same_except_mode_column': c.get('report_csv_same_key') == g.get('report_csv_same_key'),
        'report_csv_sha256': g.get('report_csv_sha256'),
        'cpu_gpu_match': c.get('output_vector_sha256') is not None and c.get('output_vector_sha256') == g.get('output_vector_sha256'),
        'matches_pin': g.get('output_vector_sha256') == PINS[key] and c.get('output_vector_sha256') == PINS[key],
        'verify_cpu': c.get('verify_pass'),
        'verify_gpu': g.get('verify_pass'),
        'gpu_receipt_cpu_hash': g.get('cpu_output_vector_sha256_in_receipt'),
        'gpu_log_cpu_gpu_match': g.get('cpu_gpu_match_line'),
        'errors': {m: x['error'] for m, x in (('cpu', c), ('gpu', g)) if 'error' in x},
    }
    for k in ('device_name', 'device_uuid', 'compute_capability', 'kernel', 'kernel_sha256', 'cuda_build', 'phi_impl', 'engine_version', 'git_sha'):
        if g.get(k) is not None:
            meta.setdefault(k, g.get(k))

# One-digit tamper on Book A, GPU mode: re-price the tampered book, and check
# that the receipt sealed for the real book fails against it.
code, so, se, dt = run([cuda_bin, 'price', '--book', 'book_tampered.csv', '--out', 'bookT_gpu.csv',
                        '--receipt', 'bookT_gpu.json', '--mode', 'gpu'], work, env)
open(os.path.join(out, 'bookT_gpu.log'), 'w').write(so + se)
tam = {'price_exit': code}
if code == 0:
    rt = json.load(open(os.path.join(work, 'bookT_gpu.json')))
    shutil.copy(os.path.join(work, 'bookT_gpu.json'), os.path.join(out, 'bookT_gpu.json'))
    tam['output_vector_sha256_gpu'] = rt['output_vector_sha256']
    tam['matches_pin'] = rt['output_vector_sha256'] == PINS['book_a_tampered']
    tam['book_price_bits_same_as_real'] = rt['book_price'] == results['book_a']['gpu'].get('book_price')
vcode, vso, vse, _ = run([cuda_bin, 'verify', '--book', 'book_tampered.csv', '--receipt', 'bookA_gpu.json', '--mode', 'gpu'], work, env)
open(os.path.join(out, 'bookT_vs_bookA_receipt_verify.log'), 'w').write(vso + vse)
tam['verify_real_receipt_on_tampered_book_exit'] = vcode
tam['verify_fails_as_expected'] = vcode != 0 and 'RESULT: PASS' not in (vso + vse) and '[FAIL] output_vector_sha256' in (vso + vse) and '[OK  ] mode' in (vso + vse)
meta['book_a_tamper_gpu'] = tam

# Stress B, one degenerate row at a time, CPU and GPU.
lines = [l for l in open(os.path.join(work, 'stress_book_b.csv')).read().splitlines() if l.strip() and not l.lstrip().startswith('#')]
header, rows = lines[0], [l for l in lines[1:] if l.strip()]
cols = [h.strip().lower() for h in header.split(',')]
id_col = cols.index('id') if 'id' in cols else 0
for mode, binp in (('cpu', cpu_bin), ('gpu', cuda_bin)):
    res = []
    for i, row in enumerate(rows):
        f = os.path.join(work, f'sb_{i}.csv')
        open(f, 'w').write(header + '\n' + row + '\n')
        args = [binp, 'price', '--book', os.path.basename(f), '--out', f'sb_{mode}_{i}_out.csv', '--receipt', f'sb_{mode}_{i}_r.json']
        if mode == 'gpu':
            args += ['--mode', 'gpu']
        code, so, se, _ = run(args, work, env)
        res.append({'id': row.split(',')[id_col].strip(), 'refused': code != 0, 'code': code, 'stderr': se if code != 0 else ''})
    json.dump(res, open(os.path.join(out, f'stress_b_{mode}.json'), 'w'), indent=2)
    meta[f'stress_b_{mode}'] = {'total': len(res), 'refused': sum(r['refused'] for r in res),
                                'accepted': [r['id'] for r in res if not r['refused']]}

# Kernel bit check on this GPU: 3,201,037 reference lines.
kc = {'reference_sha256': sha(ref)}
kc['reference_ok'] = kc['reference_sha256'] == REF_SHA
gout = os.path.join(work, 'gpu_lines.txt')
t = time.time()
with open(gout, 'w') as fo:
    p = subprocess.run([kcheck, ref], stdout=fo, stderr=subprocess.PIPE, text=True)
kc['seconds'] = round(time.time() - t, 2)
kc['exit'] = p.returncode
kc['stderr'] = p.stderr.strip()[-500:]
kc['checker_sha256'] = sha(kcheck)
kc['gpu_output_sha256'] = sha(gout)
kc['match'] = p.returncode == 0 and kc['gpu_output_sha256'] == kc['reference_sha256']
if not kc['match'] and p.returncode == 0:
    n = 0
    diffs = []
    with open(ref) as a, open(gout) as b:
        for la, lb in zip(a, b):
            n += 1
            if la != lb:
                diffs.append((n, la.strip(), lb.strip()))
                if len(diffs) >= 20:
                    break
    kc['first_differences'] = diffs
    kc['differing_lines'] = sum(1 for la, lb in zip(open(ref), open(gout)) if la != lb)
open(os.path.join(out, 'kernel_gpu_check.txt'), 'w').write(json.dumps(kc, indent=2) + '\n')
meta['kernel_gpu_check'] = {k: kc[k] for k in ('match', 'reference_sha256', 'gpu_output_sha256', 'exit', 'stderr') if k in kc}
meta['seconds_internal'] = times

json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=2)
open(os.path.join(out, 'meta.json'), 'a').write('\n')
shutil.rmtree(work)

ok = all(meta[k]['matches_pin'] and meta[k]['cpu_gpu_match'] and meta[k]['verify_cpu'] and meta[k]['verify_gpu']
         for k in ('example', 'stress_a', 'book_a'))
ok = ok and tam.get('matches_pin') and tam.get('verify_fails_as_expected') and kc['match']
print(json.dumps(meta, indent=2))
print('SUMMARY', label, meta['gpu_name'], 'ALL_OK' if ok else 'PROBLEM')
