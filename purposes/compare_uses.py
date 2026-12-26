"""Reproduce all comparisons from the two included Eurostat tables, offline."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
import gzip
import hashlib
import io
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
DIGESTS = {
    'isoc_e_aips': '54b0495be1016322bd4b51b69428accdbec02755b1fb9cf8f0444b1071c76a02',
    'isoc_e_aipn': '31add93b72a17353dd459c9917e261bde9cf68c19113bdff541d4065b2a046c2',
}
EU = 'EU27_2020'
MEMBERS = 'AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split()
AREAS = [EU, *MEMBERS]
TASKS = ['MKTG_SLS','ORG_BAM','FIN','PRD','ICT_SECU','LOG','RND_INN_ACT']
SECTORS = {'M':'MKTG_SLS', 'F':'ORG_BAM', 'H':'LOG'}
BASES = ('PC_ENT','PC_ENT_AI_TANY')
BROAD = 'C10-T951_X_L'
YEARS = (2026, 2025)


def read_table(name):
    raw = (ROOT / 'source' / (name + '.tsv.gz')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(f'Check release and checksum for {name}')
    reader = csv.reader(io.StringIO(gzip.decompress(raw).decode('utf8')), delimiter='\t')
    header = next(reader)
    if header[0] != 'freq,sizeclas,nace_r2_1,purpose,unit,geo\\TIME_PERIOD':
        raise ValueError('Different source dimensions')
    years = list(map(int, header[1:]))
    if len(set(years)) != len(years) or not set(YEARS) <= set(years):
        raise ValueError('Missing or repeated year')
    data = {}
    for row in reader:
        key = tuple(row[0].split(','))
        if len(key) != 6 or key in data or len(row) != len(header):
            raise ValueError(f'Incomplete or ambiguous source row {key}')
        data[key] = dict(zip(years, (x.strip() for x in row[1:])))
    return data


def decode(token):
    parts = token.split()
    if not parts or parts[0] == ':':
        return None, 'missing' + (' ' + ' '.join(parts[1:]) if len(parts) > 1 else '')
    if not re.fullmatch(r'\d{1,3}\.\d', parts[0]) or Decimal(parts[0]) > 100:
        raise ValueError(f'Check percentage precision or range: {token}')
    return Decimal(parts[0]), ' '.join(parts[1:])


def compare(cells):
    """Order: small/all, large/all, small/users, large/users."""
    if len(cells) != 4:
        raise ValueError('Four cells required')
    parsed = [decode(x) for x in cells]
    flags = [code for _, code in parsed]
    if any(flags):
        return '', '', 'excluded', ''
    a,b,c,d = [v for v,_ in parsed]
    one, two = a-b, c-d
    outcome = ('tie' if one*two == 0 else
               'reversal' if one*two < 0 else 'same')
    # ±0.05 for each published observation, so ±0.1 for each difference.
    clear = 'yes' if min(abs(one),abs(two)) > Decimal('0.1') else 'no'
    return str(one), str(two), outcome, clear


def analyze():
    size = read_table('isoc_e_aips')
    sector = read_table('isoc_e_aipn')
    observations, comparisons, examples = [], [], []

    def observation(year, code, size_code, industry, task, unit):
        by_size = industry == BROAD and size_code != 'GE10'
        source = 'isoc_e_aips' if by_size else 'isoc_e_aipn'
        table = size if by_size else sector
        key = ('A',size_code,industry,task,unit,code)
        raw = table.get(key, {}).get(year, ':')
        value, flag = decode(raw)
        observations.append(dict(table=source,year=year,geo=code,sizeclas=size_code,
                                 nace_r2_1=industry,purpose=task,unit=unit,
                                 percent='' if value is None else str(value),status=flag))
        return raw

    for year in YEARS:
        for code in AREAS:
            for task in TASKS:
                cells = [observation(year,code,s,BROAD,task,unit)
                         for unit in BASES for s in ('10-49','GE250')]
                a,b,outcome,clear = compare(cells)
                values = [v if outcome!='excluded' else '' for v in cells]
                comparisons.append(dict(year=year,geo=code,scope='aggregate' if code==EU else 'country',
                     purpose=task,small_all=values[0],large_all=values[1],small_users=values[2],
                     large_users=values[3],small_minus_large_all_pp=a,small_minus_large_users_pp=b,
                     result=outcome,both_gaps_over_0_1_pp=clear))
    for industry, task in SECTORS.items():
        cells = [observation(2026,EU,'GE10',n,task,unit)
                 for unit in BASES for n in (industry,BROAD)]
        a,b,outcome,clear = compare(cells)
        if outcome == 'excluded':
            raise ValueError('Recheck sector examples')
        examples.append(dict(year=2026,geo=EU,sector=industry,purpose=task,
            sector_all=cells[0],benchmark_all=cells[1],sector_users=cells[2],benchmark_users=cells[3],
            sector_minus_benchmark_all_pp=a,sector_minus_benchmark_users_pp=b,
            result=outcome,both_gaps_over_0_1_pp=clear))
    return {'observations.csv': observations, 'comparisons.csv': comparisons, 'sectors.csv': examples}


def summarize(rows,year):
    national = [r for r in rows if r['scope']=='country' and r['year']==year]
    flips = [r for r in national if r['result']=='reversal']
    sensitive = [r for r in flips if r['both_gaps_over_0_1_pp']=='yes']
    return dict(year=year,eligible=sum(r['result']!='excluded' for r in national),
                excluded=sum(r['result']=='excluded' for r in national),
                ties=sum(r['result']=='tie' for r in national),
                reversals=len(flips),countries_with_reversal=len({r['geo'] for r in flips}),
                reversals_over_rounding_margin=len(sensitive),
                by_purpose=dict(Counter(r['purpose'] for r in flips)))


def encode(items):
    s = io.StringIO()
    writer = csv.DictWriter(s, fieldnames=items[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(items)
    return s.getvalue().encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Rebuild the three derived CSV files')
    parser.add_argument('--geo',choices=AREAS)
    parser.add_argument('--purpose',choices=TASKS)
    args = parser.parse_args()
    outputs = analyze()
    for name, items in outputs.items():
        target = ROOT / name
        content = encode(items)
        if args.write:
            target.write_bytes(content)
        elif target.read_bytes() != content:
            raise SystemExit('Mismatch in ' + name)
    rows = outputs['comparisons.csv']
    if args.geo or args.purpose:
        print(encode([r for r in rows if (not args.geo or r['geo']==args.geo)
                     and (not args.purpose or r['purpose']==args.purpose)]).decode(),end='')
    else:
        for year in YEARS:
            print(summarize(rows,year))


if __name__ == '__main__':
    main()
