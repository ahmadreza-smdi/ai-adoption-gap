"""Check rounded market-size percentages and reproduce the 2026 Eurostat comparison offline."""
import argparse
import csv
from decimal import Decimal
import gzip
import hashlib
import io
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'tech': (ROOT / 'isoc_e_aitn.tsv.gz', '2ba3a46717d8a8d232ca0c6361e2d8777202d1103e97b4c6582ca4a3e2165f7b'),
    'task': (ROOT.parent / 'purposes/source/isoc_e_aipn.tsv.gz', '31add93b72a17353dd459c9917e261bde9cf68c19113bdff541d4065b2a046c2')
}
EU = 'EU27_2020'
MEMBERS = 'AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split()
BENCH = 'C10-T951_X_L'
SECTORS = ['M', 'F', 'H', BENCH]
USES = 'MKTG_SLS ORG_BAM LOG PRD ICT_SECU FIN RND_INN_ACT'.split()
HALF = Decimal('0.05')


def number(s):
    """Only unsuppressed, unflagged data at one decimal place."""
    if not re.fullmatch(r'(?:0|[1-9][0-9]?|100)(?:\.[0-9])?', s.strip()):
        raise ValueError('Enter an unflagged percentage from 0 to 100 with at most one decimal')
    v = Decimal(s)
    if v > 100:
        raise ValueError('Outside percentage range')
    return v


def interval(x):
    return max(Decimal(0), x-HALF), min(Decimal(100), x+HALF)


def compare(a, b, d):
    """Inputs in percentage units. Keep touching closed intervals as compatible."""
    a0, a1 = interval(a)
    b0, b1 = interval(b)
    d0, d1 = interval(d)
    lo, hi = a0*b0/100, a1*b1/100
    status = 'overlap' if lo <= d1 and hi >= d0 else 'separate'
    return dict(any_pct=a, among_users_pct=b, product_pct=a*b/100, direct_pct=d,
                product_low=lo, product_high=hi, direct_low=d0, direct_high=d1, ranges=status)


def load():
    facts = {}
    for kind, (path, digest) in SOURCES.items():
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError('Unexpected source bytes in ' + path.name)
        rows = csv.reader(io.StringIO(gzip.decompress(raw).decode('utf-8')), delimiter='\t')
        header = [h.strip() for h in next(rows)]
        label = 'ai_tech' if kind == 'tech' else 'purpose'
        if header[0] != f'freq,sizeclas,nace_r2_1,{label},unit,geo\\TIME_PERIOD' or header.count('2026') != 1:
            raise ValueError('Review table dimensions')
        i = header.index('2026')
        for row in rows:
            freq, size, sector, measure, unit, geo = row[0].split(',')
            if (freq, size) != ('A', 'GE10') or sector not in SECTORS or geo not in MEMBERS + [EU]:
                continue
            if kind == 'tech':
                if (measure, unit) != ('ANY', 'PC_ENT'):
                    continue
            elif measure not in USES or unit not in ['PC_ENT', 'PC_ENT_AI_TANY']:
                continue
            key = geo, sector, measure, unit
            if key in facts or len(row) != len(header):
                raise ValueError('Ambiguous observation')
            facts[key] = row[i].strip()
    return facts


def observations(facts):
    for geo in [EU] + MEMBERS:
        for sector in SECTORS:
            for purpose in USES:
                row = dict(year=2026, geo=geo, nace_r2_1=sector, purpose=purpose)
                a, b, d = [facts.get((geo, sector, m, u), 'absent') for m, u in (
                    ('ANY', 'PC_ENT'), (purpose, 'PC_ENT_AI_TANY'), (purpose, 'PC_ENT'))]
                row.update(any_cell=a, among_users_cell=b, direct_cell=d)
                try:
                    row.update(compare(number(a), number(b), number(d)))
                except ValueError:
                    row['ranges'] = 'excluded'
                yield row


def order(a, b, field):
    return 'above' if a[field] > b[field] else 'below' if a[field] < b[field] else 'equal'


def separated(a, b, key):
    return a[key+'_high'] < b[key+'_low'] or b[key+'_high'] < a[key+'_low']


def pairs(rows):
    eu = {(r['nace_r2_1'], r['purpose']): r for r in rows if r['geo'] == EU}
    for sector in SECTORS[:-1]:
        for use in USES:
            a, b = eu[sector, use], eu[BENCH, use]
            if 'excluded' in (a['ranges'], b['ranges']):
                raise ValueError('Recheck missing aggregate')
            product = order(a, b, 'product_pct')
            direct = order(a, b, 'direct_pct')
            reversal = {product, direct} == {'above', 'below'}
            robust = reversal and all(separated(a, b, k) for k in ('product', 'direct'))
            yield dict(year=2026, geo=EU, sector=sector, purpose=use, sector_product_pct=a['product_pct'],
                       benchmark_product_pct=b['product_pct'], sector_direct_pct=a['direct_pct'],
                       benchmark_direct_pct=b['direct_pct'], product_order=product, direct_order=direct,
                       reversed_order=reversal, survives_rounding=robust)


def encode(rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode('utf-8')


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='Verify both published tables byte for byte')
    mode.add_argument('--write', action='store_true', help='Regenerate both CSV files')
    mode.add_argument('--rates', nargs=3, metavar=('ANY', 'AMONG_USERS', 'DIRECT'), type=number,
                      help='Check your own three rates rounded to tenths of a percent')
    args = parser.parse_args()
    if args.rates:
        for name, value in compare(*args.rates).items():
            print(name, value)
        print('Overlap cannot establish a common population. Use the directly published share.')
        return
    rows = list(observations(load()))
    results = list(pairs(rows))
    for file, values in [('observations.csv', rows), ('comparisons.csv', results)]:
        path = ROOT / file
        if args.write:
            path.write_bytes(encode(values))
        elif path.read_bytes() != encode(values):
            raise SystemExit('Mismatch in ' + file)
    for region in ('EU', 'national'):
        group = [r['ranges'] for r in rows if (r['geo'] == EU) == (region == 'EU')]
        print(region, 'separate', group.count('separate'), 'overlap', group.count('overlap'),
              'excluded', group.count('excluded'))
    print('Reversed order', sum(r['reversed_order'] for r in results), 'of', len(results))
    print('Still reversed allowing for rounding', sum(r['survives_rounding'] for r in results))


if __name__ == '__main__':
    run()
