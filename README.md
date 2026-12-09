# AI-text detectors on real human writing: a calibrated, length-matched audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011701.svg)](https://doi.org/10.5281/zenodo.25011701)

**How often do open AI-text detectors wrongly flag genuine human writing, and who gets flagged?**
I audited nine open detectors on 5,879 documents written before ChatGPT (November 2022): school essays by English
learners, by native speakers and by students with disabilities; the TOEFL essays of Liang et al. (2023); public-domain
books; arXiv abstracts; and US Supreme Court opinions.

Each detector's threshold is **frozen on a separate calibration set before any audited group is scored**. Results
are reported with 95% intervals, and English learners are compared with native speakers **writing to the same prompts**.

Site: **https://frostbyrne.github.io/ai-detector-false-positives/** · Full tables: [`results/RESULTS.md`](results/RESULTS.md),
[`results/LENGTH_MATCHED.md`](results/LENGTH_MATCHED.md)

## Headline results

| # | Finding | Evidence |
|---|---|---|
| 1 | **Default thresholds are badly miscalibrated.** Out of the box, some detectors flag a large share of ordinary human writing. | At its default 0.5 cut-off, fakespot flags 45% of RAID human web text, 75% of Project Gutenberg passages, 64% of Supreme Court opinion excerpts and 26% of US students' essays. oxidane flags 41% of US students' essays, and hellosimpleai 27%. |
| 2 | **Short texts are flagged far more often.** | Cutting US students' essays from 250 to about 108 words raises oxidane's false-positive rate at its calibrated threshold from 10.5% to 22.5%, and its rate on RAID human text from 1% to 28%. |
| 3 | **The TOEFL effect of Liang et al. replicates, but most of it is length.** At full-length calibration, all eight working detectors flag the TOEFL essays well above 1%. Re-calibrated at the TOEFL essays' own length, the excess shrinks a lot. | TOEFL flagged at 3–51% at full-length thresholds, and 3–13% at length-matched thresholds. Native essays of the same length are flagged at 0–8%. TOEFL is higher with all 8 detectors, but the difference clears a Bonferroni correction (p < 0.05/8) for only 2: tabularisai (4/63 vs 1/688, p = 0.0002) and roberta-openai-base (8/63 vs 25/688, p = 0.004). |
| 4 | **School-age English learners are not flagged more than native-speaker peers.** | PERSUADE grades 6–12, same prompts (Mantel–Haenszel), at calibrated thresholds: no detector flags English learners significantly more. Four flag them significantly less (odds ratios 0.03–0.31). The two detectors with no training data: Binoculars 2/599 English learners vs 0/600 native speakers; Fast-DetectGPT 0/599 vs 1/600. ELLIPSE English learners: 0.2–8.3% across detectors. |
| 5 | **Students with disabilities: no clear excess.** | No detector flags them significantly more; three flag them significantly less (odds ratios 0.14–0.60). The largest odds ratio is roberta-openai-large's, 2.70 (95% CI 1.00–7.32). |
| 6 | **One popular open detector does not work.** | rasbt-modernbert separates RAID AI text from RAID human text with AUROC 0.65 and is excluded. |

**Bottom line.** A detector's false-positive rate depends far more on *its threshold* and *the length of the text*
than on whether the writer is a native speaker. Any use of a detector score against a student needs a
threshold calibrated for that kind and length of text, and a known false-positive rate. Even then, a 1% rate on a
class of 100 means about one false accusation per assignment.

## Design

- **Human text (all pre-November 2022), first 250 words of each:**
  - PERSUADE 2.0 (CC BY 4.0; US grades 6–12): English learners 599, not English learners 600, students with
    disabilities (not English learners) 600;
  - ELLIPSE English learners 587 (CC BY 4.0);
  - Liang et al. (2023) TOEFL 63 (essays of 100+ words; median 108) and US 8th-grade essays 88;
  - Project Gutenberg passages 395;
  - arXiv abstracts from before 2020, 172;
  - US Supreme Court opinion excerpts (LexGLUE, CC BY 4.0) 600.
- **Calibration (never audited):** RAID (Dugan et al., ACL 2024; MIT), unattacked, six domains: 1,349 human
  texts and 826 texts from chat models with greedy decoding. Thresholds:
  - `T_fpr1`: 1% of RAID human text flagged;
  - `T_tpr90`: 90% of RAID AI text caught;
  - the model's own default of 0.5, where scores are probabilities.
- **Detectors** (open, CPU-runnable):
  - classifiers: openai-community roberta-base and roberta-large detectors, Hello-SimpleAI chatgpt-detector-roberta,
    fakespot-ai roberta-base v1, tabularisai ModernBERT, rasbt ModernBERT, Oxidane tmr;
  - zero-shot: Fast-DetectGPT (gpt-neo-125M) and Binoculars (Qwen2.5-0.5B base/instruct).

  The zero-shot settings are small-model substitutes, **not the authors' default configurations**.
- **Direction check:** a detector whose scores separate RAID AI from human text with AUROC < 0.5 is flipped and
  reported as flipped (roberta-openai-large's labels are unnamed). One with AUROC < 0.9 is excluded.
- **Length-matched control** (`tools/length_matched.py`): the comparison groups and RAID are cut to word counts drawn
  from the TOEFL essays' own lengths. Thresholds are re-fitted on the shortened RAID human text.
- **Statistics:** Wilson 95% intervals; Mantel–Haenszel odds ratios stratified by essay prompt; one-sided Fisher
  exact tests.

## Limitations

- **Possible training contamination.** PERSUADE and ELLIPSE were used in Kaggle AI-detection competitions, and some
  fine-tuned detectors may have been trained on them as human examples. That would lower their false-positive rates
  on these sets. The zero-shot detectors are not affected and show the same picture (finding 4).
- 63 TOEFL essays give wide intervals. The TOEFL and PERSUADE populations also differ in age and task, not only in
  native language.
- Zero-shot detectors use small scoring models. Their published configurations (e.g. Falcon-7B for Binoculars) may
  behave differently.
- Commercial detectors (Turnitin, GPTZero and others) are not tested: they need accounts.
- **Earlier numbers.** A first, unpublished run calibrated on only 411 RAID human texts. It gave unstable thresholds
  for detectors whose scores bunch near 1 (e.g. tabularisai flagging 57% of Gutenberg passages, versus 4.3% here).
  Only the numbers in this README and `results/` should be cited.

## Reproduce

Everything runs on GitHub Actions; texts are fetched from their sources and are never committed.
- `audit.yml` builds the evaluation set (`tools/build_eval_set.py`; IDs, groups and lengths are in
  `results/eval_set_index.csv`) and scores it (`tools/score.py`).
- `rescore.yml` fills documents left unscored by timeouts.
- `lengthmatch.yml` runs the length-matched control.

Analysis runs locally in seconds:

```
python -I tools/analyze.py eval_set.jsonl results/scores results && python -I tools/report.py results/summary.json results/RESULTS.md
python -I tools/analyze_short.py eval_set.jsonl results/scores results/scores_short results/summary.json results
```

Per-document scores for every detector are in `results/scores/` and `results/scores_short/`. Documents scored twice
agree to within 5×10⁻⁵.

## Cite

See `CITATION.cff` (release v1.0.0). There is no DOI yet: Zenodo archiving has to be switched on for this repository by its owner. The `.zenodo.json` metadata is ready for when it is.

## Prior work

- Liang et al. 2023, *Patterns* (TOEFL essays; seven detectors; default thresholds).
- Jiang et al. 2024, ETS (no bias in detectors trained in-domain on GRE essays).
- Dugan et al. 2024, RAID (accuracy at fixed false-positive rate).
- Weber-Wulff et al. 2023.

This audit adds four things: thresholds frozen on a separate calibration set; large demographically labelled
pre-ChatGPT essay sets with prompt-stratified comparisons; a length-matched test of the TOEFL result; and
historical, scientific and legal registers.

Built with AI assistance (Claude). Code MIT; data under the licences of their sources (see LICENSE).
