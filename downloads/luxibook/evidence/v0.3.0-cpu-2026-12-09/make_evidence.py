#!/usr/bin/env python3
"""Produce one LuxiBook evidence entry (same layout as evidence/v0.2.1-phi-fix-matrix/<device>/).

usage: make_evidence.py BINARY TESTDATA_DIR OUT_DIR LABEL [EXTRA_BINARY_FOR_CPU_MODE]

Runs in a scratch directory with relative book paths, so receipts record
input_file=example_book.csv (no local folder names). Uses a fresh
LUXIQUANT_HOME inside the scratch area (never the user's own install key).
"""
import hashlib, json, os, platform, shutil, subprocess, sys, tempfile

binary, testdata, out, label = sys.argv[1:5]
extra = sys.argv[5] if len(sys.argv) > 5 else None
binary = os.path.abspath(binary)
os.makedirs(out, exist_ok=True)
out = os.path.abspath(out)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def run(args, cwd, env):
    p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

work = tempfile.mkdtemp(prefix='luxibook_ev_')
key_home = os.path.join(work, 'key_home')
env = dict(os.environ, LUXIQUANT_HOME=key_home)
for b in ('example_book.csv', 'stress_book_a.csv', 'stress_book_b.csv'):
    shutil.copy(os.path.join(testdata, b), os.path.join(work, b))

meta = {
    'label': label,
    'date': '2026-12-09',
    'os': platform.platform(terse=True),
    'machine': platform.machine(),
    'binary': os.path.basename(binary),
    'binary_sha256': sha(binary),
}

def price_and_verify(bin_path, book, stem):
    code, so, se = run([bin_path, 'price', '--book', book, '--out', stem + '.csv', '--receipt', stem + '.json'], work, env)
    log = so + se
    vcode, vso, vse = run([bin_path, 'verify', '--book', book, '--receipt', stem + '.json'], work, env)
    r = json.load(open(os.path.join(work, stem + '.json')))
    return code, log, vcode, vso + vse, r

for book, stem, key in (('example_book.csv', 'ex_cpu', 'example'), ('stress_book_a.csv', 'sa_cpu', 'stress_a')):
    code, log, vcode, vlog, r = price_and_verify(binary, book, stem)
    if code != 0:
        sys.exit(f'price failed on {book}: {log}')
    open(os.path.join(work, stem + '.log'), 'w').write(log)
    open(os.path.join(work, stem + '_verify.log'), 'w').write(vlog)
    for ext in ('.csv', '.json', '.log', '_verify.log'):
        shutil.copy(os.path.join(work, stem + ext), os.path.join(out, stem + ext))
    meta.setdefault('engine_version', r.get('engine_version'))
    meta.setdefault('git_sha', r.get('git_sha'))
    meta.setdefault('git_dirty', r.get('git_dirty'))
    meta.setdefault('target', r.get('target'))
    meta.setdefault('host_simd', r.get('host_simd_capability'))
    meta.setdefault('fp_contract', r.get('fp_contract'))
    meta.setdefault('signer_fp', r.get('signer_fp'))
    meta[key] = {
        'output_vector_sha256_cpu': r['output_vector_sha256'],
        'book_price': r['book_price'],
        'row_count': r.get('row_count'),
        'report_csv_sha256': sha(os.path.join(work, stem + '.csv')),
        'verify_cpu': vcode == 0 and 'RESULT: PASS' in vlog,
    }

# Stress B: each degenerate row on its own, as in the v0.2.1 matrix.
lines = [l for l in open(os.path.join(work, 'stress_book_b.csv')).read().splitlines() if l.strip() and not l.lstrip().startswith('#')]
header, rows = lines[0], [l for l in lines[1:] if l.strip()]
id_col = [h.strip().lower() for h in header.split(',')].index('id') if 'id' in header.lower().split(',') else 0
res = []
for i, row in enumerate(rows):
    f = os.path.join(work, f'sb_{i}.csv')
    open(f, 'w').write(header + '\n' + row + '\n')
    code, so, se = run([binary, 'price', '--book', os.path.basename(f), '--out', f'sb_{i}_out.csv', '--receipt', f'sb_{i}_r.json'], work, env)
    res.append({'id': row.split(',')[id_col].strip(), 'refused': code != 0, 'code': code, 'stderr': se if code != 0 else ''})
json.dump(res, open(os.path.join(out, 'stress_b_cpu.json'), 'w'), indent=2)
meta['stress_b'] = {
    'total': len(res),
    'refused': sum(r['refused'] for r in res),
    'accepted': [r['id'] for r in res if not r['refused']],
}

if extra:
    extra = os.path.abspath(extra)
    em = {'binary': os.path.basename(extra), 'binary_sha256': sha(extra), 'mode': 'cpu'}
    for book, stem, key in (('example_book.csv', 'x_ex', 'example'), ('stress_book_a.csv', 'x_sa', 'stress_a')):
        code, log, vcode, vlog, r = price_and_verify(extra, book, stem)
        em[key] = {'output_vector_sha256_cpu': r['output_vector_sha256'], 'book_price': r['book_price'],
                   'report_csv_sha256': sha(os.path.join(work, stem + '.csv')),
                   'verify_cpu': vcode == 0 and 'RESULT: PASS' in vlog}
    meta['cuda_binary_cpu_mode'] = em

json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=2)
open(os.path.join(out, 'meta.json'), 'a').write('\n')
shutil.rmtree(work)
print(json.dumps(meta, indent=2))
