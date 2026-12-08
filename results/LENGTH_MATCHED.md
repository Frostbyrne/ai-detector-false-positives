# Length-matched control

Comparison essays cut to word counts drawn from the TOEFL essays (median 108 words). Cells: % flagged as AI, Wilson 95% interval.

## 1%-FPR threshold re-fitted on RAID human text of the same lengths

| Human text (≈108 words) | binoculars-qwen0.5b | fakespot-roberta | fast-detectgpt-gptneo125m | hellosimpleai-chatgpt-roberta | oxidane-tmr | roberta-openai-base | roberta-openai-large | tabularisai-modernbert |
|---|---|---|---|---|---|---|---|---|
| *AI text caught (RAID, same lengths)* | 70 | 98 | 95 | 44 | 69 | 60 | 41 | 58 |
| RAID human web text | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) | 1.0 (0.6–1.7) |
| Liang et al. TOEFL essays (as published) | 3.2 (0.9–10.9) | 6.3 (2.5–15.2) | 3.2 (0.9–10.9) | 12.7 (6.6–23.1) | 3.2 (0.9–10.9) | 12.7 (6.6–23.1) | 7.9 (3.4–17.3) | 6.3 (2.5–15.2) |
| Liang et al. US 8th-grade essays | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 2.3 (0.6–7.9) | 1.1 (0.2–6.2) | 0.0 (0.0–4.2) |
| PERSUADE US students, not ELL | 0.3 (0.1–1.2) | 2.3 (1.4–3.9) | 1.2 (0.6–2.4) | 7.7 (5.8–10.1) | 0.8 (0.4–1.9) | 3.8 (2.6–5.7) | 2.3 (1.4–3.9) | 0.2 (0.0–0.9) |
| PERSUADE English learners | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 0.0 (0.0–0.6) | 3.7 (2.4–5.5) | 0.3 (0.1–1.2) | 1.2 (0.6–2.4) | 2.0 (1.1–3.5) | 0.3 (0.1–1.2) |
| ELLIPSE English learners | 0.9 (0.4–2.0) | 0.3 (0.1–1.2) | 0.7 (0.3–1.7) | 4.9 (3.5–7.0) | 0.3 (0.1–1.2) | 2.0 (1.2–3.5) | 1.5 (0.8–2.9) | 0.7 (0.3–1.7) |

## main-audit 1%-FPR threshold (fitted on texts up to 250 words)

| Human text (≈108 words) | binoculars-qwen0.5b | fakespot-roberta | fast-detectgpt-gptneo125m | hellosimpleai-chatgpt-roberta | oxidane-tmr | roberta-openai-base | roberta-openai-large | tabularisai-modernbert |
|---|---|---|---|---|---|---|---|---|
| *AI text caught (RAID, same lengths)* | 83 | 98 | 93 | 33 | 98 | 64 | 63 | 100 |
| RAID human web text | 3.6 (2.8–4.8) | 2.0 (1.4–2.9) | 0.7 (0.4–1.3) | 0.4 (0.2–0.9) | 27.7 (25.3–30.1) | 1.9 (1.3–2.8) | 3.7 (2.8–4.9) | 8.2 (6.8–9.7) |
| Liang et al. TOEFL essays (as published) | 14.3 (7.7–25.0) | 7.9 (3.4–17.3) | 3.2 (0.9–10.9) | 11.1 (5.5–21.2) | 50.8 (38.8–62.7) | 14.3 (7.7–25.0) | 14.3 (7.7–25.0) | 30.2 (20.2–42.4) |
| Liang et al. US 8th-grade essays | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 0.0 (0.0–4.2) | 8.0 (3.9–15.5) | 4.5 (1.8–11.1) | 6.8 (3.2–14.1) | 0.0 (0.0–4.2) |
| PERSUADE US students, not ELL | 2.2 (1.3–3.7) | 3.2 (2.0–4.9) | 0.7 (0.3–1.7) | 4.7 (3.2–6.7) | 22.5 (19.3–26.0) | 5.2 (3.7–7.2) | 7.5 (5.7–9.9) | 2.2 (1.3–3.7) |
| PERSUADE English learners | 1.0 (0.5–2.2) | 0.2 (0.0–0.9) | 0.0 (0.0–0.6) | 2.0 (1.1–3.5) | 9.2 (7.1–11.8) | 1.7 (0.9–3.0) | 4.3 (3.0–6.3) | 2.7 (1.7–4.3) |
| ELLIPSE English learners | 2.6 (1.6–4.2) | 0.3 (0.1–1.2) | 0.2 (0.0–1.0) | 3.9 (2.6–5.8) | 7.5 (5.6–9.9) | 2.4 (1.4–4.0) | 7.5 (5.6–9.9) | 2.7 (1.7–4.4) |

## TOEFL vs length-matched native essays (PERSUADE not ELL + US 8th grade), re-fitted threshold

| Detector | TOEFL flagged | native flagged | one-sided Fisher p |
|---|---|---|---|
| binoculars-qwen0.5b | 2/63 | 2/688 | 0.0372 |
| fakespot-roberta | 4/63 | 14/688 | 0.0563 |
| fast-detectgpt-gptneo125m | 2/63 | 7/688 | 0.17 |
| hellosimpleai-chatgpt-roberta | 8/63 | 46/688 | 0.0724 |
| oxidane-tmr | 2/63 | 5/688 | 0.111 |
| roberta-openai-base | 8/63 | 25/688 | 0.00404 |
| roberta-openai-large | 5/63 | 15/688 | 0.0205 |
| tabularisai-modernbert | 4/63 | 1/688 | 0.000212 |

