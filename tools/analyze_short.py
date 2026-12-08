"""Length-matched control analysis.  Compares Liang TOEFL essays (median 108 words) with native and English-learner
essays cut to the same word counts (tools/length_matched.py), at two thresholds per detector:
  frozen : the 1%-FPR threshold from the main audit (RAID human text up to 250 words)
  short  : a 1%-FPR threshold re-fitted on RAID human text cut to the TOEFL lengths
Usage: python -I tools/analyze_short.py eval_set.jsonl results/scores results/scores_short results/summary.json results"""
import sys, os, json, csv, glob, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import wilson, quantile, auroc

GROUPS = ['liang_toefl', 'liang_hewlett_short', 'persuade_nonell_short', 'persuade_ell_short', 'ellipse_ell_short']
LABEL = {'liang_toefl': 'Liang et al. TOEFL essays (as published)', 'liang_hewlett_short': 'Liang et al. US 8th-grade essays',
         'persuade_nonell_short': 'PERSUADE US students, not ELL', 'persuade_ell_short': 'PERSUADE English learners',
         'ellipse_ell_short': 'ELLIPSE English learners', 'raid_human_short': 'RAID human web text'}


def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for [[a, b], [c, d]]: P(first row has >= a successes)."""
    from math import comb
    n1, n2, k = a + b, c + d, a + c
    tot = comb(n1 + n2, k)
    return sum(comb(n1, x) * comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / tot


def load(dirpath, det):
    sc = {}
    for f in glob.glob(os.path.join(dirpath, det, '*.csv')):
        for r in csv.reader(open(f)):
            if len(r) == 2 and r[0] != 'id' and r[1]:
                sc[r[0]] = float(r[1])
    return sc


def main(eval_path, main_dir, short_dir, summary_path, out_dir):
    strata = {json.loads(l)['id']: json.loads(l)['stratum'] for l in open(eval_path)}
    summ = json.load(open(summary_path))['detectors']
    out = {}
    for det, v in summ.items():
        if v['auroc_raid'] < 0.9: continue
        sign = -1 if v['flipped'] else 1
        main_sc = {k: sign * s for k, s in load(main_dir, det).items()}
        short = {k: sign * s for k, s in load(short_dir, det).items()}
        if not short: continue
        by = collections.defaultdict(list)
        for k, s in short.items():
            st = 'liang_toefl' if not k.endswith(':short') else strata.get(k[:-6], '?') + '_short'
            by[st].append(s)
        for k, s in main_sc.items():                  # TOEFL scores come from the main run (texts unchanged)
            if strata.get(k) == 'liang_toefl' and k not in short: by['liang_toefl'].append(s)
        if len(by['raid_human_short']) < 500: continue
        T = {'frozen': v['thresholds']['T_fpr1'], 'short': quantile(by['raid_human_short'], 0.99)}
        res = {'auroc_short': auroc(by['raid_ai_short'], by['raid_human_short']), 'thresholds': T, 'groups': {}}
        res['tpr'] = {t: sum(1 for s in by['raid_ai_short'] if s >= x) / max(1, len(by['raid_ai_short'])) for t, x in T.items()}
        for g in GROUPS + ['raid_human_short']:
            xs = by.get(g, [])
            res['groups'][g] = {t: dict(zip(['fpr', 'lo', 'hi'], wilson(sum(1 for s in xs if s >= x), len(xs)))) | {'n': len(xs)}
                                for t, x in T.items()}
        # exact test: TOEFL vs length-matched native essays (PERSUADE not ELL + Liang US 8th grade), short threshold
        t = T['short']
        a = sum(1 for x in by['liang_toefl'] if x >= t); n1 = len(by['liang_toefl'])
        nat = by['persuade_nonell_short'] + by['liang_hewlett_short']
        c = sum(1 for x in nat if x >= t); n2 = len(nat)
        res['toefl_vs_native_short'] = {'toefl': [a, n1], 'native': [c, n2], 'p_fisher_one_sided': fisher_greater(a, n1 - a, c, n2 - c)}
        out[det] = res
    os.makedirs(out_dir, exist_ok=True)
    json.dump(out, open(os.path.join(out_dir, 'length_matched.json'), 'w'), indent=1)
    pct = lambda c: '–' if c['fpr'] is None else f"{100 * c['fpr']:.1f} ({100 * c['lo']:.1f}–{100 * c['hi']:.1f})"
    L = ['# Length-matched control', '', 'Comparison essays cut to word counts drawn from the TOEFL essays (median 108 words). '
         'Cells: % flagged as AI, Wilson 95% interval.', '']
    dets = list(out)
    for t, title in [('short', '1%-FPR threshold re-fitted on RAID human text of the same lengths'),
                     ('frozen', 'main-audit 1%-FPR threshold (fitted on texts up to 250 words)')]:
        L += [f'## {title}', '', '| Human text (≈108 words) | ' + ' | '.join(dets) + ' |', '|---|' + '---|' * len(dets),
              '| *AI text caught (RAID, same lengths)* | ' + ' | '.join(f"{100 * out[d]['tpr'][t]:.0f}" for d in dets) + ' |']
        for g in ['raid_human_short'] + GROUPS:
            L.append(f'| {LABEL[g]} | ' + ' | '.join(pct(out[d]['groups'][g][t]) for d in dets) + ' |')
        L.append('')
    L += ['## TOEFL vs length-matched native essays (PERSUADE not ELL + US 8th grade), re-fitted threshold', '',
          '| Detector | TOEFL flagged | native flagged | one-sided Fisher p |', '|---|---|---|---|']
    for d in dets:
        r = out[d]['toefl_vs_native_short']
        L.append(f"| {d} | {r['toefl'][0]}/{r['toefl'][1]} | {r['native'][0]}/{r['native'][1]} | {r['p_fisher_one_sided']:.3g} |")
    L.append('')
    open(os.path.join(out_dir, 'LENGTH_MATCHED.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main(*sys.argv[1:6])
