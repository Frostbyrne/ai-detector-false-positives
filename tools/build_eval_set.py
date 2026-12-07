"""Build the evaluation set (CI only; texts are not committed). Every document is cut to its first WORDS words
(length control) and must have >= MINW words.  Strata (all human text written before ChatGPT, Nov 2022):
  persuade_ell / persuade_nonell / persuade_disability : PERSUADE 2.0 (CC BY 4.0), US grades 6-12, 2010-2020
  ellipse_ell        : ELLIPSE (CC BY 4.0), English-language-learner essays, grades 8-12
  liang_toefl        : Liang et al. 2023 TOEFL essays (n=91, replication)        liang_hewlett: US 8th-grade essays (n=88)
  gutenberg          : Project Gutenberg book passages (public domain)
  arxiv_pre2020      : arXiv abstracts submitted before 2020
  legal_scotus       : US Supreme Court opinions (LexGLUE, CC BY 4.0)
  raid_human / raid_ai : RAID (MIT) human and machine text (no attacks), used ONLY to calibrate thresholds
"""
import os, re, json, random, csv, io, sys, zipfile, urllib.request
WORDS = int(os.environ.get('WORDS', 250)); MINW = int(os.environ.get('MINW', 150)); N = int(os.environ.get('N', 600))
rng = random.Random(20261207)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'eval_set.jsonl'
UA = {'User-Agent': 'ai-detector-audit/0.1'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
rows = []


def cut(t):
    w = t.split()
    return ' '.join(w[:WORDS]) if len(w) >= MINW else None


def add(stratum, did, text, **meta):
    c = cut(text or '')
    if c: rows.append({'id': f'{stratum}:{did}', 'stratum': stratum, 'text': c, 'n_words': len(c.split()), **meta})


def persuade():
    import gdown
    gdown.download(id='13phHyDzIsb0MHyJr6q-B-qIa9P2tM135', output='persuade_train.csv', quiet=True)
    import pandas as pd
    df = pd.read_csv('persuade_train.csv', low_memory=False)
    df = df.drop_duplicates('essay_id_comp') if 'essay_id_comp' in df else df
    print('persuade columns', list(df.columns)[:40], flush=True)
    tcol = 'full_text'; ell = 'ell_status'; dis = 'student_disability_status' if 'student_disability_status' in df else None
    for lab, sub in [('persuade_ell', df[df[ell] == 'Yes']), ('persuade_nonell', df[df[ell] == 'No'])]:
        for _, r in sub.sample(min(N, len(sub)), random_state=1).iterrows():
            add(lab, r['essay_id_comp'], r[tcol], prompt=r.get('prompt_name'), grade=r.get('grade_level'),
                ell=r[ell], disability=r.get(dis) if dis else None)
    if dis:
        sub = df[(df[dis] == 'Identified as having disability') & (df[ell] == 'No')]
        for _, r in sub.sample(min(N, len(sub)), random_state=2).iterrows():
            add('persuade_disability', r['essay_id_comp'], r[tcol], prompt=r.get('prompt_name'), grade=r.get('grade_level'), ell='No', disability=r[dis])


def ellipse():
    t = get('https://raw.githubusercontent.com/scrosseye/ELLIPSE-Corpus/main/ELLIPSE_Final_github_train.csv').decode('utf-8', 'replace')
    r = list(csv.DictReader(io.StringIO(t))); rng.shuffle(r)
    tc = 'full_text' if 'full_text' in r[0] else next(c for c in r[0] if 'text' in c.lower() and 'id' not in c.lower())
    for x in r[:N]: add('ellipse_ell', x.get('text_id_kaggle') or x.get('Filename') or len(rows), x[tc], prompt=x.get('prompt'), grade=x.get('Grade'))


def liang():
    base = 'https://raw.githubusercontent.com/Weixin-Liang/ChatGPT-Detector-Bias/main/Data_and_Results/Human_Data/'
    for d, lab in [('TOEFL_real_91', 'liang_toefl'), ('HewlettStudentEssay_real_88', 'liang_hewlett')]:
        data = json.loads(get(base + d + '/data.json'))
        for i, x in enumerate(data):
            txt = x['document'] if isinstance(x, dict) and 'document' in x else (x if isinstance(x, str) else json.dumps(x))
            # Liang essays are short; keep all with >= 100 words
            w = txt.split()
            if len(w) >= 100: rows.append({'id': f'{lab}:{i}', 'stratum': lab, 'text': ' '.join(w[:WORDS]), 'n_words': min(len(w), WORDS)})


def hf_stream(name, config=None, split='train', n=2000, **kw):
    from datasets import load_dataset
    ds = load_dataset(name, config, split=split, streaming=True, **kw)
    for i, x in enumerate(ds):
        if i >= n: break
        yield x


def gutenberg():
    k = 0
    for x in hf_stream('manu/project_gutenberg', split='en', n=400):
        t = x.get('text', '')
        w = t.split()
        if len(w) < 5000: continue
        start = rng.randrange(1000, len(w) - 1000)     # skip front matter / licence
        add('gutenberg', f"{x.get('id', 'g')}-{k}", ' '.join(w[start:start + WORDS + 10])); k += 1
        if k >= N: break


def arxiv():
    k = 0
    for x in hf_stream('gfissore/arxiv-abstracts-2021', n=60000):
        if k >= N: break
        if rng.random() > 0.02: continue
        vid = str(x.get('id', ''))
        if re.match(r'^(1[0-9]|0[0-9])\d{2}\.', vid) or '/' in vid:       # new-style ids before 2001.xxxxx are pre-2020; old-style ids pre-2007
            add('arxiv_pre2020', vid, x.get('abstract', '')); k += 1


def legal():
    k = 0
    for x in hf_stream('coastalcph/lex_glue', 'scotus', n=3000):
        if k >= N: break
        if rng.random() > 0.3: continue
        t = x.get('text', ''); w = t.split()
        if len(w) > 600:
            s = rng.randrange(200, len(w) - 300); add('legal_scotus', k, ' '.join(w[s:s + WORDS + 10])); k += 1


def raid():
    hk = ak = 0; NC = int(os.environ.get('NCAL', 1500))
    for x in hf_stream('liamdugan/raid', split='train', n=3000000):
        if x.get('attack') != 'none' or x.get('domain') not in ('abstracts', 'books', 'news', 'reddit', 'reviews', 'wiki'): continue
        if x.get('model') == 'human':
            if hk < NC and rng.random() < 0.3: add('raid_human', x['id'], x['generation'], domain=x['domain']); hk += 1
        elif x.get('model') in ('chatgpt', 'gpt4', 'llama-chat', 'mistral-chat', 'cohere-chat') and x.get('decoding') == 'greedy' and x.get('repetition_penalty') == 'no':
            if ak < NC and rng.random() < 0.1: add('raid_ai', x['id'], x['generation'], domain=x['domain'], model=x['model']); ak += 1
        if hk >= NC and ak >= NC: break


for f in [liang, ellipse, persuade, gutenberg, arxiv, legal, raid]:
    try: f(); print(f.__name__, 'ok', len(rows), flush=True)
    except Exception as e: print(f.__name__, 'FAILED', repr(e)[:300], flush=True)
with open(OUT, 'w') as o:
    for r in rows: o.write(json.dumps(r) + '\n')
import collections; print(collections.Counter(r['stratum'] for r in rows))
