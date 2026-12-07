"""Render results/summary.json as results/RESULTS.md (tables of false-positive rates with Wilson 95% CIs)."""
import json, sys

LABEL = {'raid_human': 'RAID human web text (calibration set)', 'persuade_nonell': 'PERSUADE US students, not ELL',
         'persuade_ell': 'PERSUADE US students, English learners', 'persuade_disability': 'PERSUADE students with disability (not ELL)',
         'ellipse_ell': 'ELLIPSE English learners', 'liang_toefl': 'Liang et al. TOEFL essays', 'liang_hewlett': 'Liang et al. US 8th-grade essays',
         'gutenberg': 'Project Gutenberg books', 'arxiv_pre2020': 'arXiv abstracts (pre-2020)', 'legal_scotus': 'US Supreme Court opinions'}
TN = {'T_fpr1': 'threshold = 1% false positives on RAID human text', 'T_tpr90': 'threshold = catches 90% of RAID AI text',
      'T_0.5': "model's default 0.5 cut-off"}


def pct(c):
    return '–' if c['fpr'] is None else f"{100 * c['fpr']:.1f} ({100 * c['lo']:.1f}–{100 * c['hi']:.1f})"


def main(src, dst):
    r = json.load(open(src)); D = r['detectors']
    ok = {d: v for d, v in D.items() if v['auroc_raid'] >= 0.9}
    bad = {d: v for d, v in D.items() if v['auroc_raid'] < 0.9}
    L = ['# Results', '', f"Documents per group: " + ', '.join(f'{k} {v}' for k, v in r['n_docs'].items()), '',
         'Cells: % of genuine human documents flagged as AI, with Wilson 95% interval. Every text is the first 250 words.', '']
    strata = [s for s in LABEL if any(s in v['strata'] for v in D.values())]
    for tn in ['T_fpr1', 'T_0.5', 'T_tpr90']:
        dets = [d for d in ok if tn in ok[d]['thresholds']]
        if not dets: continue
        L += [f'## {TN[tn]}', '', '| Human text | ' + ' | '.join(dets) + ' |', '|---|' + '---|' * len(dets)]
        L.append('| *AI text caught (RAID)* | ' + ' | '.join(f"{100 * ok[d]['tpr_at'][tn]:.0f}" for d in dets) + ' |')
        for s in strata:
            L.append(f'| {LABEL[s]} | ' + ' | '.join(pct(ok[d]['strata'][s][tn]) if s in ok[d]['strata'] else '–' for d in dets) + ' |')
        L.append('')
    L += ['## English learners and students with disabilities vs other PERSUADE students (same prompts)', '',
          'Mantel–Haenszel odds ratio of being flagged, stratified by essay prompt, at the 1%-FPR threshold. OR > 1 means the group is flagged more.', '',
          '| Detector | ELL vs not ELL | disability vs none |', '|---|---|---|']
    f = lambda t: '–' if not t or t[0] is None else f'{t[0]:.2f} ({t[1]:.2f}–{t[2]:.2f})'
    for d in ok:
        c = ok[d]['persuade_comparisons']['T_fpr1']
        L.append(f"| {d} | {f(c['ELL_vs_nonELL_MH_OR'])} | {f(c['disability_vs_none_MH_OR'])} |")
    L += ['', '## Detectors excluded (failed the sanity check: AUROC < 0.9 separating RAID AI from RAID human text)', '']
    for d, v in bad.items(): L.append(f"- {d}: AUROC {v['auroc_raid']:.3f}{' (scores inverted)' if v['flipped'] else ''}")
    L += ['', 'AUROC on RAID for included detectors: ' + ', '.join(f"{d} {v['auroc_raid']:.3f}" for d, v in ok.items())]
    open(dst, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
