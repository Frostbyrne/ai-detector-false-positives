"""Build docs/index.html from README.md, results/RESULTS.md and results/LENGTH_MATCHED.md."""
import markdown, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
md = markdown.Markdown(extensions=['tables', 'fenced_code'])
body = md.convert(R('README.md').replace('Site: **https://frostbyrne.github.io/ai-detector-false-positives/** · ', ''))
body += '<hr><h1 id="tables">Full tables</h1>' + markdown.markdown(R('results/RESULTS.md').replace('# Results', '', 1), extensions=['tables'])
body += markdown.markdown(R('results/LENGTH_MATCHED.md'), extensions=['tables'])
html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI-text detectors on real human writing: a calibrated, length-matched audit</title>
<meta name="description" content="False-positive rates of nine open AI-text detectors on pre-ChatGPT human writing: English learners, TOEFL essays, students with disabilities, books, abstracts and court opinions, at calibrated and length-matched thresholds.">
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1d1d1f}}
table{{border-collapse:collapse;font-size:.82rem;margin:1rem 0;display:block;overflow-x:auto}}th,td{{border:1px solid #ddd;padding:.3rem .45rem;vertical-align:top}}
th{{background:#f4f4f6}}code{{background:#f4f4f6;padding:0 .2rem}}pre{{background:#f4f4f6;padding:.6rem;overflow-x:auto}}h1{{font-size:1.6rem}}h2{{font-size:1.25rem;margin-top:2rem}}
a{{color:#0a58ca}}</style></head><body>{body}
<p style="color:#666;font-size:.85rem">Source and per-document scores: <a href="https://github.com/Frostbyrne/ai-detector-false-positives">github.com/Frostbyrne/ai-detector-false-positives</a>. Built with AI assistance (Claude).</p></body></html>'''
os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
open(os.path.join(ROOT, 'docs', 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote docs/index.html', len(html))
