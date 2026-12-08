"""Length-matched control set.  The Liang TOEFL essays are short (median 108 words) while the other groups were cut
at 250 words.  This builds copies of the comparison groups cut to lengths drawn (with replacement, fixed seed) from the
TOEFL essays' own word counts, so TOEFL can be compared with native and English-learner essays of the same length.
Usage: python -I tools/length_matched.py eval_set.jsonl eval_short.jsonl"""
import sys, json, random
GROUPS = ['persuade_nonell', 'persuade_ell', 'ellipse_ell', 'liang_hewlett', 'raid_human', 'raid_ai']
src, dst = sys.argv[1], sys.argv[2]
docs = [json.loads(l) for l in open(src)]
lens = [d['n_words'] for d in docs if d['stratum'] == 'liang_toefl']
rng = random.Random(108)
with open(dst, 'w') as o:
    for d in docs:
        if d['stratum'] in GROUPS:
            L = rng.choice(lens); w = d['text'].split()[:L]
            o.write(json.dumps({**d, 'id': d['id'] + ':short', 'stratum': d['stratum'] + '_short', 'text': ' '.join(w),
                                'n_words': len(w)}) + '\n')
        elif d['stratum'] == 'liang_toefl':
            o.write(json.dumps(d) + '\n')     # TOEFL as-is (already short)
