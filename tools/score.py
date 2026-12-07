"""Score the evaluation set with one detector (optionally one shard).  Output: CSV id,score where HIGHER = more AI-like.
Classifiers: probability of the AI label (label found from id2label names; direction re-checked empirically in analysis).
Zero-shot: Fast-DetectGPT (analytic sampling discrepancy, Bao et al. 2024) with one small LM as scorer+sampler;
Binoculars (Hans et al. 2024) with an observer/performer pair; score = -(log-ppl / cross-ppl) so higher = AI."""
import sys, os, json, csv, argparse, math, time
import torch
torch.set_num_threads(int(os.environ.get('THREADS', 4)))

CLASSIFIERS = {
    'roberta-openai-base': 'openai-community/roberta-base-openai-detector',
    'roberta-openai-large': 'openai-community/roberta-large-openai-detector',
    'hellosimpleai-chatgpt-roberta': 'Hello-SimpleAI/chatgpt-detector-roberta',
    'fakespot-roberta': 'fakespot-ai/roberta-base-ai-text-detection-v1',
    'tabularisai-modernbert': 'tabularisai/ai-text-detection',
    'rasbt-modernbert': 'rasbt/ai-text-detector-modernbert',
    'oxidane-tmr': 'Oxidane/tmr-ai-text-detector',
}
AI_WORDS = ('fake', 'chatgpt', 'gpt', 'machine', 'generated', 'llm', 'ai')
HUMAN_WORDS = ('real', 'human')


def ai_index(id2label):
    labs = {int(k): str(v).lower() for k, v in id2label.items()}
    for i, l in labs.items():
        if any(w in l for w in AI_WORDS) and not any(w in l for w in HUMAN_WORDS): return i, labs, 'name'
    for i, l in labs.items():
        if any(w in l for w in HUMAN_WORDS): return 1 - i, labs, 'complement-of-human'
    return 1, labs, 'assumed LABEL_1 = AI'


def run_classifier(name, docs, out):
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    mid = CLASSIFIERS[name]
    tok = AutoTokenizer.from_pretrained(mid); model = AutoModelForSequenceClassification.from_pretrained(mid).eval()
    ai, labs, how = ai_index(model.config.id2label)
    meta = {'model': mid, 'labels': labs, 'ai_index': ai, 'ai_label_rule': how}
    with torch.no_grad():
        for i in range(0, len(docs), 8):
            batch = docs[i:i + 8]
            enc = tok([d['text'] for d in batch], truncation=True, max_length=512, padding=True, return_tensors='pt')
            logits = model(**enc).logits
            if logits.shape[-1] == 1: p = torch.sigmoid(logits[:, 0])
            else: p = torch.softmax(logits, -1)[:, ai]
            for d, s in zip(batch, p.tolist()): out.writerow([d['id'], s])
            sys.stdout.flush()
    return meta


def run_fastdetect(docs, out, mid='EleutherAI/gpt-neo-125m'):
    from transformers import AutoTokenizer, AutoModelForCausalLM
    tok = AutoTokenizer.from_pretrained(mid); model = AutoModelForCausalLM.from_pretrained(mid).eval()
    with torch.no_grad():
        for d in docs:
            ids = tok(d['text'], return_tensors='pt', truncation=True, max_length=512).input_ids
            logits = model(ids).logits[:, :-1]; labels = ids[:, 1:]
            lp = torch.log_softmax(logits, -1); p = lp.exp()
            ll = lp.gather(-1, labels.unsqueeze(-1)).squeeze(-1)
            mean = (p * lp).sum(-1); var = (p * lp * lp).sum(-1) - mean ** 2
            s = ((ll - mean).sum() / var.sum().sqrt()).item()
            out.writerow([d['id'], s])
    return {'model': mid, 'method': 'Fast-DetectGPT analytic, scorer=sampler'}


def run_binoculars(docs, out, obs='Qwen/Qwen2.5-0.5B', perf='Qwen/Qwen2.5-0.5B-Instruct'):
    from transformers import AutoTokenizer, AutoModelForCausalLM
    tok = AutoTokenizer.from_pretrained(obs)
    mo = AutoModelForCausalLM.from_pretrained(obs, torch_dtype=torch.float32).eval()
    mp = AutoModelForCausalLM.from_pretrained(perf, torch_dtype=torch.float32).eval()
    with torch.no_grad():
        for d in docs:
            ids = tok(d['text'], return_tensors='pt', truncation=True, max_length=512).input_ids
            lo = mo(ids).logits[:, :-1]; lpf = mp(ids).logits[:, :-1]; y = ids[:, 1:]
            ppl = torch.nn.functional.cross_entropy(lpf.transpose(1, 2), y).item()        # performer log-ppl (as in reference impl.)
            xppl = -(torch.softmax(lo, -1) * torch.log_softmax(lpf, -1)).sum(-1).mean().item()
            out.writerow([d['id'], -(ppl / xppl)])
    return {'observer': obs, 'performer': perf, 'score': '-(log ppl / cross ppl); higher = more AI-like'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--detector', required=True); ap.add_argument('--data', default='eval_set.jsonl')
    ap.add_argument('--shard', default='0/1'); ap.add_argument('--outdir', default='scores')
    ap.add_argument('--skip-dir', default='', help='directory of earlier score CSVs; documents already scored there are skipped')
    a = ap.parse_args()
    i, n = map(int, a.shard.split('/'))
    docs = [json.loads(l) for l in open(a.data)]
    if a.skip_dir and os.path.isdir(a.skip_dir):
        done = set()
        for fn in os.listdir(a.skip_dir):
            if fn.endswith('.csv'):
                done.update(r['id'] for r in csv.DictReader(open(os.path.join(a.skip_dir, fn))))
        docs = [d for d in docs if d['id'] not in done]
    import random
    random.Random(20261207).shuffle(docs)      # so a timeout never leaves one group unscored
    docs = docs[i::n]
    os.makedirs(a.outdir, exist_ok=True)
    t = time.time()
    tag = 'r' if a.skip_dir else ''
    with open(os.path.join(a.outdir, f'{a.detector}.{tag}{i}of{n}.csv'), 'w', newline='', buffering=1) as f:   # line-buffered: a timeout loses at most one row
        w = csv.writer(f); w.writerow(['id', 'score'])
        if a.detector in CLASSIFIERS: meta = run_classifier(a.detector, docs, w)
        elif a.detector == 'fast-detectgpt-gptneo125m': meta = run_fastdetect(docs, w)
        elif a.detector == 'binoculars-qwen0.5b': meta = run_binoculars(docs, w)
        else: raise SystemExit('unknown detector')
    meta.update({'detector': a.detector, 'n_docs': len(docs), 'seconds': round(time.time() - t)})
    json.dump(meta, open(os.path.join(a.outdir, f'{a.detector}.{tag}{i}of{n}.meta.json'), 'w'), indent=1)
    print(meta)


if __name__ == '__main__':
    main()
