"""vLLM side of the Luxi vs vLLM cross-GPU head-to-head (Nov 30 2026).
Same 136 requests as the Luxi replay demo full suite: the 17 jobs in the demo's signed Nov 9 reference bundles
(sorted by job_id), exact prompt token ids from each bundle, 8 samples each, temperature 0.6, top-p 0.95,
up to 16,384 new tokens, fixed per-request seed 1000*job_index + sample. Same W8A8 model files Luxi uses.
--bi sets VLLM_BATCH_INVARIANT=1 (vLLM's exact mode).
  python vllm_p17.py --model /root/m_r1 --ref DIR --out vllm_bi.json --bi"""
import argparse, glob, json, os, time
ap = argparse.ArgumentParser()
ap.add_argument('--model', required=True); ap.add_argument('--out', required=True); ap.add_argument('--ref', required=True)
ap.add_argument('--gpu-mem', type=float, default=0.85); ap.add_argument('--max', type=int, default=16384)
ap.add_argument('--maxlen', type=int, default=16823); ap.add_argument('--bi', action='store_true')
a = ap.parse_args()
if a.bi:
    os.environ['VLLM_BATCH_INVARIANT'] = '1'


def main():
    import torch, vllm
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    bundles = sorted((json.load(open(f)) for f in glob.glob(os.path.join(a.ref, 'bundle_*.json'))), key=lambda B: B['job']['job_id'])
    reqs, sps, keys = [], [], []
    for ji, B in enumerate(bundles):
        c = B['job']['calls'][0]
        p = [t for s in c['segments'] for t in s['tokens']]
        for s in range(int(c['n_samples'])):
            reqs.append(TokensPrompt(prompt_token_ids=p))
            sps.append(SamplingParams(temperature=0.6, top_p=0.95, max_tokens=a.max, seed=1000 * ji + s))
            keys.append((B['job']['job_id'], s))
    t = time.time()
    llm = LLM(model=a.model, enable_prefix_caching=False, seed=0, max_model_len=a.maxlen, gpu_memory_utilization=a.gpu_mem)
    load_s = time.time() - t
    t0 = time.time()
    outs = llm.generate(reqs, sps, use_tqdm=False)
    secs = time.time() - t0
    rows = [dict(job_id=k[0], s=k[1], tokens=list(o.outputs[0].token_ids), finish=o.outputs[0].finish_reason) for k, o in zip(keys, outs)]
    nt = sum(len(r['tokens']) for r in rows)
    R = dict(device=torch.cuda.get_device_name(0), vllm=vllm.__version__, torch=torch.__version__, bi=a.bi, model=a.model,
             secs=round(secs, 1), load_s=round(load_s, 1), gen_tokens=nt, tok_s=round(nt / secs, 1), rows=rows)
    json.dump(R, open(a.out, 'w'))
    print('done', R['device'], 'bi' if a.bi else 'normal', 'rows', len(rows), 'secs', R['secs'], 'tok', nt, 'tok/s', R['tok_s'], flush=True)


if __name__ == '__main__':
    main()
