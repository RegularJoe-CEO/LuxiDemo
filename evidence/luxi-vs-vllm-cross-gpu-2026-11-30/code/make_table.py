import json, os, re, sys
D = sys.argv[1]
order = ['a40','rtx3090','a100sxm','l4','l40s','rtx4090','h100sxm','h100nvl','rtx5090','pro6000']
rows = []
for g in order:
    p = os.path.join(D, g)
    if not os.path.exists(os.path.join(p, 'DONE')): continue
    name, drv, _, cc = [x.strip() for x in open(os.path.join(p,'gpu.csv')).read().strip().splitlines()[-1].split(',')][:4]
    lr = json.load(open(os.path.join(p,'luxi_full','full_suite_result.json')))
    vs = lr.get('vs_nov09_h100', {})
    luxi_ok = 'RESULT: 136/136' in open(os.path.join(p,'luxi_full.log')).read()
    vj = os.path.join(p,'vllm_bi.json'); vlog = open(os.path.join(p,'vllm_bi.log')).read() if os.path.exists(os.path.join(p,'vllm_bi.log')) else ''
    if os.path.exists(vj):
        V = json.load(open(vj)); vst = f"ran, {V['gen_tokens']:,} tokens, {V['tok_s']:,} tok/s"
    else:
        m = re.search(r'RuntimeError: (dispatch_scaled_mm|cutlass_scaled_mm_sm89_fp8_batch_invariant_epilogue)[^\n]*', vlog)
        vst = 'FAILED at startup: ' + (m.group(0)[:160].replace('/workspace/csrc/','') if m else 'see vllm_bi.log')
    rows.append(dict(gpu=name, cc=cc, driver=drv, luxi='136/136 identical to signed Nov 9 H100 NVL record' if luxi_ok else 'NOT identical',
                     luxi_tok_s=lr['run']['tok_s'], luxi_slots=lr['run']['slots'], vllm=vst))
json.dump(rows, open(sys.argv[2],'w'), indent=1)
for r in rows: print(r)
