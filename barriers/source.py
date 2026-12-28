"""Read the preserved 2026 Eurostat tables, without network access."""
from pathlib import Path
from decimal import Decimal
import gzip, zipfile, hashlib, csv, io, json, sys

ARCHIVE = 'b0c8f9a7c375fbccf2550ee793c48c8573878985fbc5178e30adcb930cbd6ae5'
EU, ALL = 'EU27_2020', 'C10-T951_X_L'
MEMBERS = 'AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split()
REASONS = 'HCOST LEXPT_RLV CNC_VL_DPR LCLRY_LEG INCOMP_ESS DIF_AVL_QUAL ETH NUSE'.split()
DIMS = 'freq sizeclas nace_r2_1 reason unit geo time'.split()
HERE = Path(__file__).resolve().parent


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(s):
    return hashlib.sha256(s).hexdigest()


def table(rows):
    out = io.StringIO()
    w = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode('utf-8')


def layout():
    yield 'EU', 'airnus', EU, 'GE10', ALL
    for band in ['10-49', '50-249', 'GE250']:
        yield band, 'airnus', EU, band, ALL
    for sector in ['F', 'H', 'M']:
        yield 'EU-'+sector, 'airnun', EU, 'GE10', sector
    for country in MEMBERS:
        yield country, 'airnus', country, 'GE10', ALL


def read_files(archive, refs, name):
    key = 'isoc_e_' + name
    raw = gzip.decompress(archive.read('raw/' + key + '.json.gz'))
    packed = archive.read('raw/' + key + '.tsv.gz')
    for ext, b in [('.json',raw),('.tsv.gz',packed)]:
        require(digest(b) == refs[key+ext]['sha256'], 'Source changed '+key+ext)
    data = json.loads(raw, parse_float=Decimal)
    require(data['id']==DIMS and data['updated']=='2026-12-15T11:00:00+0100', 'Different vintage')
    grid = csv.reader(io.StringIO(gzip.decompress(packed).decode()), delimiter='\t')
    head = next(grid)
    require(head[0].replace('\\TIME_PERIOD','').split(',') == DIMS[:-1], 'Unexpected columns')
    j = [a.strip() for a in head].index('2026')
    tsv = {}
    for line in grid:
        route = tuple(line[0].split(','))
        require(route not in tsv, 'Duplicate identity')
        tsv[route] = line[j].split()
    return data, tsv


def checked(data, tsv, key):
    idx = 0
    for axis, width, v in zip(DIMS, data['size'], key + ('2026',)):
        loc = data['dimension'][axis]['category']['index'].get(v)
        if loc is None:
            require(key not in tsv, 'Unexpected TSV cell')
            return '', 'absent'
        idx = idx * width + loc
    a = data['value'].get(str(idx))
    flag = data['status'].get(str(idx), '')
    t = tsv.get(key, [':'])
    b = Decimal(t[0]) if t[0] != ':' else None
    require(a == b, 'Values disagree '+str(key))
    require(''.join(t[1:])==flag, 'Flags disagree '+str(key))
    if a is None:
        return '', flag or 'missing'
    require(0<=a<=100 and int(a*10)==a*10, 'Check precision')
    return f'{a:.1f}', flag


def extract(path):
    raw = Path(path).read_bytes()
    require(digest(raw)==ARCHIVE, 'Use the referenced December archive')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        refs = json.loads(z.read('sources.json'))
        tables = {k:read_files(z,refs,k) for k in ['airnun','airnus']}
    rows = []
    for group, source, geo, size, activity in layout():
        for code in ['TOTAL'] + REASONS:
            unit = 'PC_ENT' if code=='TOTAL' else 'PC_ENT_AI_EC'
            key = ('A',size,activity,code,unit,geo)
            pct, status = checked(*tables[source],key)
            if group=='EU':
                require((pct,status)==checked(*tables['airnun'],key),'EU rollups disagree')
            rows.append(dict(group=group,table='isoc_e_'+source,year=2026,geo=geo,size=size,
                             activity=activity,reason=code,unit=unit,percent=pct,status=status))
    return table(rows)


if __name__ == '__main__':
    require(len(sys.argv)==2,'Supply the saved reproduce.zip path')
    require(extract(sys.argv[1])==(HERE/'cells.csv').read_bytes(), 'Different source rows')
    print('All 306 source positions agree with the archived JSON and TSV tables.')
