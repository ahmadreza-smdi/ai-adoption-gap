"""Build the single-file reader with no external scripts, fonts or data requests."""
import argparse
import json
from compare_uses import ROOT, AREAS, TASKS, analyze, encode, summarize

OUTPUT = ROOT / 'Samadi-AI-Use.html'


def generate():
    data = analyze()
    for path, rows in data.items():
        if (ROOT / path).read_bytes() != encode(rows):
            raise ValueError(f'Check {path} before rebuilding')
    comparisons = data['comparisons.csv']
    for year,counts in [(2026,(126,11,10)),(2025,(188,31,31))]:
        audit = summarize(comparisons,year)
        if tuple(audit[k] for k in ('eligible','reversals','reversals_over_rounding_margin')) != counts:
            raise ValueError('Review the explanatory copy')
    text = json.loads((ROOT / 'words.json').read_text(encoding='utf-8'))
    if list(text) != ['en','fa','ar']:
        raise ValueError('Missing language edition')
    for lang in text.values():
        for key,n in [('areas',28),('tasks',7),('labels',17),('buttons',11),('links',5),('sectors',3)]:
            if len(lang[key]) != n or not all(lang[key]):
                raise ValueError(f'Check {key}')
    keys = ('small_all','large_all','small_users','large_users','small_minus_large_all_pp',
            'small_minus_large_users_pp','result','both_gaps_over_0_1_pp')
    rows = {f"{r['year']}/{r['geo']}/{r['purpose']}":[r[k] for k in keys] for r in comparisons}
    if len(rows) != 392:
        raise ValueError('Unexpected number of comparisons')
    bundle = dict(words=text,geo=AREAS,purpose=TASKS,rows=rows)
    payload = json.dumps(bundle,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    template = (ROOT / 'reader.template').read_text(encoding='utf-8')
    logic = (ROOT / 'reader.js').read_text(encoding='utf-8')
    if template.count('__PAYLOAD__') != 1:
        raise ValueError('Check template')
    return (template.replace('__PAYLOAD__',payload) + '\n\n' + logic + '</script></html>').encode('utf-8')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true')
    if args.parse_args().write:
        OUTPUT.write_bytes(generate())
    elif OUTPUT.read_bytes() != generate():
        raise SystemExit('Reader differs from source')
    print('Checked three languages and 392 comparisons.')
