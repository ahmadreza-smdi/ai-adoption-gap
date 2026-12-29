"""Build the offline EU AI adoption reader from the source TSV and local fonts."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import peers

ROOT = Path(__file__).resolve().parent
FILE = 'Samadi-AI-Peers.html'


def build():
    cells = peers.load()
    words = json.loads((ROOT / 'words.json').read_text(encoding='utf-8'))
    js = (ROOT / 'reader.js').read_text(encoding='utf-8')
    css = (ROOT / 'reader.css').read_text(encoding='utf-8')
    for family, stem in [('Sora', 'sora-latin-wght'), ('Vazir', 'vazirmatn-arabic-wght')]:
        font = base64.b64encode((ROOT / 'fonts' / (stem + '.woff2')).read_bytes()).decode()
        css += ('@font-face{font-family:' + family + ';src:url(data:font/woff2;base64,' + font +
                ') format("woff2");font-weight:100 800;font-display:swap}\n')
    license_text = (ROOT / 'fonts/OFL.txt').read_text(encoding='utf-8')
    source = ('https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits'
              '?format=JSON&lang=EN&freq=A&nace_r2_1=C10-T951_X_L&ai_tech=ANY&unit=PC_ENT'
              '&sinceTimePeriod=2024&untilTimePeriod=2026&geo=')
    subset = {geo: {year: [cells[geo, year, band] for band in peers.BANDS]
                    for year in peers.YEARS} for geo in peers.GEOS}
    body = json.dumps(dict(words=words, cells=subset, sources={g: source+g for g in peers.GEOS}),
                      ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

    def pin(s):
        return "'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'"

    def label(k):
        return f'<span data-k="{k}">{words["en"][k]}</span>'

    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {pin(js)}; style-src {pin(css)}; font-src data:; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>EU AI adoption by firm size | Ahmadreza Samadi</title><style>{css}</style></head>
<body><main><header><strong>{label("name")}</strong><select id="lang" aria-label="Language · Idioma · زبان · اللغة">
<option value="en" lang="en">English</option><option value="es" lang="es">Español</option>
<option value="fa" lang="fa">فارسی</option><option value="ar" lang="ar">العربية</option></select></header>
<h1>{label('title')}</h1><p>{label('intro')}</p>
<noscript>Read observations.csv / consulta observations.csv / پروندهٔ observations.csv را باز کنید / افتح ملف observations.csv</noscript>
<div hidden id="app">
<div class="inputs">
<label>{label("geo")}<select id="geo"></select></label>
<label>{label("year")}<select id="year"></select></label>
<label>{label("people")}<input dir="ltr" id="people" value="80" inputmode="numeric" autocomplete="off"></label>
</div>
<div class="pair"><section id="answer" aria-live="polite" aria-atomic="true"></section>
<article><table><caption>{label("survey")}</caption><tbody id="rows"></tbody></table></article></div>
<p id="alert"></p><p id="mean"></p><p>{label("caution")}</p>
<nav><a id="source">{label("source")}</a><a id="study">{label("country")}</a></nav></div>
<footer><span>{label("scope")}</span><span lang="en" dir="ltr">Data © European Union, Eurostat · isoc_e_aits · December 2026</span>
<span dir="ltr" lang="en">Analysis by Ahmadreza Samadi · AI-assisted · v1.0.0 · No endorsement by Eurostat.</span>
<details lang="en" dir="ltr"><summary>Font licences · SIL OFL</summary>{license_text}</details></footer></main>
<script type="application/json" id="data">{body}</script>
<script>{js}</script></body></html>
""".encode()


if __name__ == '__main__':
    data = build()
    if sys.argv[1:] == ['--write']:
        (ROOT / FILE).write_bytes(data)
    elif sys.argv[1:] == ['--check']:
        peers.require((ROOT / FILE).read_bytes() == data, 'Check the bundled reader')
    else:
        raise SystemExit('Specify --check or --write')
    print(FILE, len(data))
