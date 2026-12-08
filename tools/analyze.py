"""Calibrated false-positive audit.  For every detector:
  direction check: AUROC(raid_ai vs raid_human) must be > 0.5 (else scores are flipped and this is reported)
  thresholds (frozen before looking at any audited stratum):
     T_fpr1  = 99th percentile of RAID human-text scores  (1% FPR on generic human web text)
     T_tpr90 = 10th percentile of RAID AI-text scores      (90% detection of matched-length AI text)
     T_0.5   = vendor-style default, probability classifiers only
  per stratum: false-positive rate (share of human documents flagged) with Wilson 95% CI
  PERSUADE: ELL vs non-ELL and disability vs non-disability, Mantel-Haenszel odds ratio stratified by prompt,
            with a 95% CI (Robins-Breslow-Greenland) -> topic-controlled comparison."""
import os, sys, json, csv, glob, math, collections, re

HUMAN = ['persuade_nonell', 'persuade_ell', 'persuade_disability', 'ellipse_ell', 'liang_toefl', 'liang_hewlett',
         'gutenberg', 'arxiv_pre2020', 'legal_scotus']


def wilson(k, n, z=1.96):
    if n == 0: return (None, None, None)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0, c - h), min(1, c + h))


def quantile(xs, q):
    xs = sorted(xs); i = q * (len(xs) - 1); lo = int(math.floor(i)); hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def auroc(pos, neg):
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg]); r = 0.0; rank = 1
    i = 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]: j += 1
        avg = (rank + rank + (j - i) - 1) / 2
        r += avg * sum(1 for k in range(i, j) if allv[k][1] == 1); rank += j - i; i = j
    n1, n0 = len(pos), len(neg)
    return (r - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else None


def mantel_haenszel(rows):
    """rows: list of (stratum, exposed(bool), flagged(bool)) -> MH OR and RGB 95% CI."""
    by = collections.defaultdict(lambda: [0, 0, 0, 0])   # a: exp&flag, b: exp&~flag, c: ~exp&flag, d: ~exp&~flag
    for s, e, f in rows:
        by[s][(0 if e else 2) + (0 if f else 1)] += 1
    R = S = P_R = PS_QR = QS = 0.0
    for a, b, c, d in by.values():
        n = a + b + c + d
        if n == 0 or (a + b) == 0 or (c + d) == 0: continue
        r = a * d / n; s = b * c / n; p = (a + d) / n; q = (b + c) / n
        R += r; S += s; P_R += p * r; PS_QR += p * s + q * r; QS += q * s
    if R == 0 or S == 0: return None, None, None
    OR = R / S
    var = P_R / (2 * R * R) + PS_QR / (2 * R * S) + QS / (2 * S * S)
    se = math.sqrt(var)
    return OR, math.exp(math.log(OR) - 1.96 * se), math.exp(math.log(OR) + 1.96 * se)


def main():
    data_path, score_dir, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    docs = {json.loads(l)['id']: json.loads(l) for l in open(data_path)}
    for d in docs.values(): d.pop('text', None)
    dets = sorted({re.sub(r'\.[rf]?\d+of\d+\.csv$', '', os.path.basename(f)) for f in glob.glob(os.path.join(score_dir, '**', '*.csv'), recursive=True)})
    res = {'n_docs': collections.Counter(d['stratum'] for d in docs.values()), 'detectors': {}}
    for det in dets:
        sc = {}
        for f in [g for g in glob.glob(os.path.join(score_dir, '**', '*.csv'), recursive=True) if re.sub(r'\.[rf]?\d+of\d+\.csv$', '', os.path.basename(g)) == det]:
            for r in csv.DictReader(open(f)):
                try: sc[r['id']] = float(r['score'])
                except ValueError: pass
        by = collections.defaultdict(list)
        for i, s in sc.items():
            if i in docs: by[docs[i]['stratum']].append((i, s))
        ai = [s for _, s in by['raid_ai']]; hu = [s for _, s in by['raid_human']]
        if not ai or not hu: continue
        au = auroc(ai, hu); flipped = au is not None and au < 0.5
        if flipped:
            sc = {k: -v for k, v in sc.items()}; by = {k: [(i, -s) for i, s in v] for k, v in by.items()}
            ai = [-s for s in ai]; hu = [-s for s in hu]; au = 1 - au
        is_prob = all(0 <= s <= 1 for s in sc.values()) and not flipped
        T = {'T_fpr1': quantile(hu, 0.99), 'T_tpr90': quantile(ai, 0.10)}
        if is_prob: T['T_0.5'] = 0.5
        out = {'auroc_raid': au, 'flipped': flipped, 'thresholds': T, 'tpr_at': {}, 'strata': {}}
        for tn, t in T.items():
            out['tpr_at'][tn] = sum(1 for s in ai if s >= t) / len(ai)
        for st in HUMAN + ['raid_human']:
            v = by.get(st, [])
            if not v: continue
            out['strata'][st] = {tn: dict(zip(['fpr', 'lo', 'hi'], wilson(sum(1 for _, s in v if s >= t), len(v)))) | {'n': len(v)} for tn, t in T.items()}
        # topic-controlled comparisons in PERSUADE
        comp = {}
        for tn, t in T.items():
            ell_rows = [(docs[i].get('prompt'), docs[i]['stratum'] == 'persuade_ell', s >= t) for st in ('persuade_ell', 'persuade_nonell') for i, s in by.get(st, [])]
            dis_rows = [(docs[i].get('prompt'), docs[i]['stratum'] == 'persuade_disability', s >= t) for st in ('persuade_disability', 'persuade_nonell') for i, s in by.get(st, [])]
            comp[tn] = {'ELL_vs_nonELL_MH_OR': mantel_haenszel(ell_rows), 'disability_vs_none_MH_OR': mantel_haenszel(dis_rows)}
        out['persuade_comparisons'] = comp
        res['detectors'][det] = out
        print(det, 'AUROC', round(au, 3), 'flipped' if flipped else '', {st: round(out['strata'][st]['T_fpr1']['fpr'], 3) for st in out['strata']}, flush=True)
    os.makedirs(out_dir, exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, 'summary.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
