# Results

Documents per group: liang_toefl 63, liang_hewlett 88, ellipse_ell 587, persuade_ell 599, persuade_nonell 600, persuade_disability 600, gutenberg 395, arxiv_pre2020 172, legal_scotus 600, raid_human 1349, raid_ai 826

Cells: % of genuine human documents flagged as AI, with Wilson 95% interval. Every text is the first 250 words.

## threshold = 1% false positives on RAID human text

| Human text | binoculars-qwen0.5b | fakespot-roberta | fast-detectgpt-gptneo125m | hellosimpleai-chatgpt-roberta | oxidane-tmr | roberta-openai-base | roberta-openai-large | tabularisai-modernbert |
|---|---|---|---|---|---|---|---|---|
| *AI text caught (RAID)* | 86 | 99 | 98 | 68 | 99 | 80 | 71 | 100 |
| RAID human web text (calibration set) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) |
| PERSUADE US students, not ELL | 0.0 (0.0–0.6) | 3.0 (1.9–4.7) | 0.2 (0.0–0.9) | 10.3 (8.1–13.0) | 10.5 (8.3–13.2) | 1.2 (0.6–2.4) | 1.3 (0.7–2.6) | 0.7 (0.3–1.7) |
| PERSUADE US students, English learners | 0.3 (0.1–1.2) | 0.2 (0.0–0.9) | 0.0 (0.0–0.6) | 5.2 (3.7–7.3) | 3.0 (1.9–4.7) | 1.0 (0.5–2.2) | 1.5 (0.8–2.8) | 0.2 (0.0–0.9) |
| PERSUADE students with disability (not ELL) | 0.8 (0.4–1.9) | 0.7 (0.3–1.7) | 0.7 (0.3–1.7) | 6.5 (4.8–8.8) | 8.0 (6.1–10.4) | 1.8 (1.0–3.3) | 2.8 (1.8–4.5) | 0.8 (0.4–1.9) |
| ELLIPSE English learners | 0.9 (0.4–2.0) | 0.2 (0.0–1.0) | 0.9 (0.4–2.0) | 8.3 (6.4–10.9) | 4.4 (3.0–6.4) | 1.0 (0.5–2.2) | 3.9 (2.6–5.8) | 0.3 (0.1–1.2) |
| Liang et al. TOEFL essays | 14.3 (7.7–25.0) | 7.9 (3.4–17.3) | 3.2 (0.9–10.9) | 11.1 (5.5–21.2) | 50.8 (38.8–62.7) | 14.3 (7.7–25.0) | 14.3 (7.7–25.0) | 30.2 (20.2–42.4) |
| Liang et al. US 8th-grade essays | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 1.1 (0.2–6.2) | 6.8 (3.2–14.1) | 0.0 (0.0–4.2) |
| Project Gutenberg books | 7.1 (4.9–10.1) | 0.3 (0.0–1.4) | 0.0 (0.0–1.0) | 0.0 (0.0–1.0) | 1.0 (0.4–2.6) | 1.0 (0.4–2.6) | 1.8 (0.9–3.6) | 4.3 (2.7–6.8) |
| arXiv abstracts (pre-2020) | 1.2 (0.3–4.1) | 0.0 (0.0–2.2) | 0.6 (0.1–3.2) | 0.0 (0.0–2.2) | 1.7 (0.6–5.0) | 0.0 (0.0–2.2) | 1.7 (0.6–5.0) | 1.2 (0.3–4.1) |
| US Supreme Court opinions | 0.5 (0.2–1.5) | 0.0 (0.0–0.6) | 0.3 (0.1–1.2) | 0.0 (0.0–0.6) | 0.5 (0.2–1.5) | 0.3 (0.1–1.2) | 1.8 (1.0–3.3) | 0.5 (0.2–1.5) |

## model's default 0.5 cut-off

| Human text | fakespot-roberta | hellosimpleai-chatgpt-roberta | oxidane-tmr | roberta-openai-base | tabularisai-modernbert |
|---|---|---|---|---|---|
| *AI text caught (RAID)* | 100 | 90 | 100 | 85 | 100 |
| RAID human web text (calibration set) | 44.8 (42.1–47.4) | 18.2 (16.3–20.4) | 10.2 (8.7–12.0) | 3.6 (2.8–4.8) | 5.9 (4.8–7.3) |
| PERSUADE US students, not ELL | 26.2 (22.8–29.8) | 26.7 (23.3–30.3) | 40.5 (36.6–44.5) | 5.0 (3.5–7.0) | 3.2 (2.0–4.9) |
| PERSUADE US students, English learners | 5.7 (4.1–7.8) | 19.7 (16.7–23.1) | 19.4 (16.4–22.7) | 2.0 (1.1–3.5) | 3.5 (2.3–5.3) |
| PERSUADE students with disability (not ELL) | 14.2 (11.6–17.2) | 19.8 (16.8–23.2) | 27.2 (23.8–30.9) | 3.5 (2.3–5.3) | 3.3 (2.2–5.1) |
| ELLIPSE English learners | 2.9 (1.8–4.6) | 19.8 (16.7–23.2) | 21.1 (18.0–24.6) | 2.7 (1.7–4.4) | 4.1 (2.8–6.0) |
| Liang et al. TOEFL essays | 71.4 (59.3–81.1) | 38.1 (27.1–50.4) | 82.5 (71.4–90.0) | 57.1 (44.9–68.6) | 68.3 (56.0–78.4) |
| Liang et al. US 8th-grade essays | 5.7 (2.5–12.6) | 2.3 (0.6–7.9) | 27.3 (19.1–37.4) | 9.1 (4.7–16.9) | 0.0 (0.0–4.2) |
| Project Gutenberg books | 74.7 (70.2–78.7) | 2.0 (1.0–3.9) | 13.9 (10.9–17.7) | 12.7 (9.7–16.3) | 24.3 (20.3–28.8) |
| arXiv abstracts (pre-2020) | 18.6 (13.5–25.1) | 1.7 (0.6–5.0) | 14.0 (9.6–19.9) | 1.7 (0.6–5.0) | 2.9 (1.2–6.6) |
| US Supreme Court opinions | 64.5 (60.6–68.2) | 0.0 (0.0–0.6) | 14.2 (11.6–17.2) | 4.2 (2.8–6.1) | 8.3 (6.4–10.8) |

## threshold = catches 90% of RAID AI text

| Human text | binoculars-qwen0.5b | fakespot-roberta | fast-detectgpt-gptneo125m | hellosimpleai-chatgpt-roberta | oxidane-tmr | roberta-openai-base | roberta-openai-large | tabularisai-modernbert |
|---|---|---|---|---|---|---|---|---|
| *AI text caught (RAID)* | 90 | 90 | 90 | 90 | 90 | 90 | 90 | 90 |
| RAID human web text (calibration set) | 1.6 (1.0–2.4) | 0.0 (0.0–0.3) | 0.0 (0.0–0.3) | 17.6 (15.6–19.7) | 0.0 (0.0–0.3) | 8.8 (7.4–10.5) | 13.8 (12.1–15.7) | 0.1 (0.0–0.4) |
| PERSUADE US students, not ELL | 0.2 (0.0–0.9) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 26.5 (23.1–30.2) | 0.3 (0.1–1.2) | 11.7 (9.3–14.5) | 10.8 (8.6–13.6) | 0.2 (0.0–0.9) |
| PERSUADE US students, English learners | 0.7 (0.3–1.7) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 19.7 (16.7–23.1) | 0.3 (0.1–1.2) | 5.2 (3.7–7.3) | 11.4 (9.1–14.1) | 0.0 (0.0–0.6) |
| PERSUADE students with disability (not ELL) | 1.2 (0.6–2.4) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 18.8 (15.9–22.2) | 0.2 (0.0–0.9) | 6.8 (5.1–9.1) | 10.7 (8.4–13.4) | 0.0 (0.0–0.6) |
| ELLIPSE English learners | 1.4 (0.7–2.7) | 0.0 (0.0–0.7) | 0.0 (0.0–0.7) | 19.4 (16.4–22.8) | 0.0 (0.0–0.7) | 7.3 (5.5–9.7) | 19.6 (16.6–23.0) | 0.0 (0.0–0.7) |
| Liang et al. TOEFL essays | 19.0 (11.2–30.4) | 0.0 (0.0–5.7) | 0.0 (0.0–5.7) | 38.1 (27.1–50.4) | 3.2 (0.9–10.9) | 90.5 (80.7–95.6) | 47.6 (35.8–59.7) | 6.3 (2.5–15.2) |
| Liang et al. US 8th-grade essays | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 2.3 (0.6–7.9) | 0.0 (0.0–4.2) | 12.5 (7.1–21.0) | 22.7 (15.2–32.5) | 0.0 (0.0–4.2) |
| Project Gutenberg books | 7.1 (4.9–10.1) | 0.0 (0.0–1.0) | 0.0 (0.0–1.0) | 2.0 (1.0–3.9) | 0.0 (0.0–1.0) | 20.8 (17.1–25.0) | 32.7 (28.2–37.4) | 0.5 (0.1–1.8) |
| arXiv abstracts (pre-2020) | 3.5 (1.6–7.4) | 0.0 (0.0–2.2) | 0.0 (0.0–2.2) | 1.7 (0.6–5.0) | 0.0 (0.0–2.2) | 12.8 (8.6–18.6) | 30.2 (23.9–37.5) | 0.6 (0.1–3.2) |
| US Supreme Court opinions | 1.2 (0.6–2.4) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 17.7 (14.8–20.9) | 31.2 (27.6–35.0) | 0.0 (0.0–0.6) |

## English learners and students with disabilities vs other PERSUADE students (same prompts)

Mantel–Haenszel odds ratio of being flagged, stratified by essay prompt, at the 1%-FPR threshold. OR > 1 means the group is flagged more.

| Detector | ELL vs not ELL | disability vs none |
|---|---|---|
| binoculars-qwen0.5b | – | – |
| fakespot-roberta | 0.03 (0.00–0.22) | 0.14 (0.05–0.44) |
| fast-detectgpt-gptneo125m | – | – |
| hellosimpleai-chatgpt-roberta | 0.31 (0.18–0.53) | 0.51 (0.32–0.81) |
| oxidane-tmr | 0.20 (0.11–0.38) | 0.60 (0.39–0.92) |
| roberta-openai-base | 1.42 (0.40–5.02) | 2.42 (0.75–7.82) |
| roberta-openai-large | 1.07 (0.33–3.47) | 2.70 (1.00–7.32) |
| tabularisai-modernbert | 0.09 (0.01–0.92) | 0.69 (0.19–2.53) |

## Detectors excluded (failed the sanity check: AUROC < 0.9 separating RAID AI from RAID human text)

- rasbt-modernbert: AUROC 0.650

AUROC on RAID for included detectors: binoculars-qwen0.5b 0.989, fakespot-roberta 0.996, fast-detectgpt-gptneo125m 0.999, hellosimpleai-chatgpt-roberta 0.946, oxidane-tmr 0.999, roberta-openai-base 0.953, roberta-openai-large 0.954, tabularisai-modernbert 1.000
