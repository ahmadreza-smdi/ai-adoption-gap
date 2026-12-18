"""Reproduce the AI adoption comparisons offline. Python 3.10+ and standard library.
Source data © European Union, Eurostat. Independent analysis for Ahmadreza Samadi, 17 Dec 2026.
Run python3 recalculate.py to check the attached files, or add --source /path/to/reproduce.zip
for the original study archive. No network, no execution of software in the archive.
"""
from pathlib import Path
from decimal import Decimal as D,ROUND_HALF_UP
from hashlib import sha256
import itertools,math,json,csv,gzip,io,zipfile,argparse
HERE=Path(__file__).resolve().parent
ARCHIVE='b0c8f9a7c375fbccf2550ee793c48c8573878985fbc5178e30adcb930cbd6ae5'
JSON='b810a06c864778a21249cf210d272bfe42393ce919aca86f4a527ca768441ed9'
TSV='887bfabb88a3e2f2923c9090ed5ae16e96064f8c2796c5c137baf4792104ab35'
EU='EU27_2020'
GEO=[EU]+sorted("BE BG CZ DK DE EE IE EL ES FR HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE".split())
BANDS=('10-49','GE250')
UNITS=('PC_ENT','PC_ENT_IUSE')
YEARS=('2021','2023','2024','2025','2026')
def need(v,msg):
    if not v:raise ValueError(msg)
def digest(x):return sha256(x).hexdigest()
def fmt(x):return str(x.quantize(D('0.1'),rounding=ROUND_HALF_UP))
def parse(data,sep=','):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig')),delimiter=sep))
def table(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()
def from_archive(path):
    raw=path.read_bytes()
    need(digest(raw)==ARCHIVE,'Expected the 16 Dec 2026 archive of Business AI in Europe, version 2.0.0')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        report=json.loads(z.read('sources.json'))
        js=gzip.decompress(z.read('raw/isoc_e_aits.json.gz'))
        tsv=z.read('raw/isoc_e_aits.tsv.gz')
        groups={r['group']:r for r in parse(z.read('data/groups.csv'))}
        flags={(r['group'],r['column']):r['status'] for r in parse(z.read('data/flags.csv'))}
    need(digest(js)==JSON==report['isoc_e_aits.json']['sha256'],'Eurostat JSON changed')
    need(digest(tsv)==TSV==report['isoc_e_aits.tsv.gz']['sha256'],'Eurostat TSV changed')
    doc=json.loads(js,parse_float=D)
    need(doc['updated']=='2026-12-15T11:00:00+0100','Wrong table vintage')
    need(doc['id']==['freq','sizeclas','nace_r2_1','ai_tech','unit','geo','time'],'Unexpected dimensions')
    dims=[doc['dimension'][axis]['category']['index'] for axis in doc['id']]
    data={}
    for row in parse(gzip.decompress(tsv),'\t'):
        code,*obs=row.values()
        freq,size,nace,tech,unit,geo=code.split(',')
        if (freq,nace,tech)!=('A','C10-T951_X_L','ANY') or geo not in GEO or size not in BANDS or unit not in UNITS:continue
        for year,raw_cell in list(row.items())[1:]:
            parts=raw_cell.strip().split()
            need(parts and parts[0]!=':',f'Missing {code} {year}')
            key=(geo,unit,size,year.strip())
            need(key not in data,'Duplicate TSV entry')
            data[key]=(D(parts[0]),''.join(parts[1:]))
    expected=list(itertools.product(GEO,UNITS,BANDS,YEARS))
    need(set(expected)==set(data),'TSV coverage')
    out=[]
    for geo,unit,size,year in expected:
        labels=['A',size,'C10-T951_X_L','ANY',unit,geo,year]
        flat=sum(dim[value]*math.prod(doc['size'][i+1:]) for i,(dim,value) in enumerate(zip(dims,labels)))
        number=D(doc['value'][str(flat)])
        flag=doc['status'].get(str(flat),'')
        need((number,flag)==data[(geo,unit,size,year)],'JSON and TSV disagree')
        if unit=='PC_ENT':
            group='size.'+geo+'.'+size
            yearcol='TANY' if year=='2026' else year
            need(D(groups[group][yearcol])==number and flags.get((group,yearcol),'')==flag,'Study CSV mismatch')
        name=doc['dimension']['geo']['category']['label'][geo]
        out.append(dict(geo=geo,name=name,unit=unit,size=size,year=year,percent=fmt(number),status=flag))
    return out
def check_input(rows):
    rates={};names={}
    for r in rows:
        geo=r['geo']
        k=tuple(r[f] for f in ('geo','unit','size','year'))
        x=D(r['percent'])
        need(0<x<=100 and x==D(fmt(x)),'Out of range or extra precision')
        need(k not in rates and r['status'] in ('','b','e','u','n'),'Duplicate or unexpected flag')
        need(r['name'] and names.setdefault(geo,r['name'])==r['name'],'Inconsistent name')
        rates[k]=(x,r['status'])
    need(set(rates)==set(itertools.product(GEO,UNITS,BANDS,YEARS)),'Missing or unexpected source row')
    return rates,names
def calculate(rows):
    rates,names=check_input(rows)
    items=[];summary=[];shifts=[]
    for unit in UNITS:
        for before,after in itertools.combinations(YEARS,2):
            group=[]
            for g in GEO:
                keys=[(g,unit,size,yr) for size in BANDS for yr in (before,after)]
                a,b,c,d=[rates[k][0] for k in keys]
                status=' | '.join(f'{k[2]} {k[3]} {rates[k][1]}' for k in keys if rates[k][1])
                start=c-a;end=d-b;diff=end-start
                ratio=b*c-d*a
                role='EU' if g==EU else 'flagged' if status else 'country'
                rec=dict(geo=g,name=names[g],unit=unit,first=before,last=after,role=role,flags=status,
                         small_start=fmt(a),small_end=fmt(b),large_start=fmt(c),large_end=fmt(d),
                         small_points=fmt(b-a),large_points=fmt(d-c),
                         small_growth_pct=fmt(100*(b-a)/a),large_growth_pct=fmt(100*(d-c)/c),
                         gap_start=fmt(start),gap_end=fmt(end),gap_change=fmt(diff),
                         faster='small' if ratio>0 else 'large' if ratio<0 else 'equal',
                         direction='wider' if diff>0 else 'narrower' if diff<0 else 'same')
                group.append(rec);items.append(rec)
            for sample in ('unflagged','all'):
                subset=[x for x in group if x['role']=='country' or (sample=='all' and x['role']=='flagged')]
                def count(k,v):return sum(x[k]==v for x in subset)
                summary.append(dict(unit=unit,first=before,last=after,sample=sample,countries=len(subset),
                    faster_small=count('faster','small'),faster_large=count('faster','large'),same_growth=count('faster','equal'),
                    wider=count('direction','wider'),narrower=count('direction','narrower'),same=count('direction','same'),
                    faster_and_wider=sum(x['faster']=='small' and x['direction']=='wider' for x in subset)))
            # Worst direction for each comparison separately. These are not standard errors.
            if (unit,before,after)==('PC_ENT','2025','2026'):
                for delta in map(D,('0','0.05','0.5','1','2','5')):
                    robust=fewer=relative=n=0
                    for r in group:
                        if r['role']!='country':continue
                        a,b,c,d=[D(r[k]) for k in ('small_start','small_end','large_start','large_end')]
                        n+=1
                        relative+=int(max(0,b-delta)*max(0,c-delta)>min(100,d+delta)*min(100,a+delta))
                        robust+=int(max(0,d-delta)-min(100,b+delta)>min(100,c+delta)-max(0,a-delta))
                        fewer+=int(min(100,d+delta)-max(0,b-delta)<max(0,c-delta)-min(100,a+delta))
                    shifts.append(dict(shift_points=str(delta),n=n,small_faster=relative,wider=robust,narrower=fewer,ambiguous_gap=n-robust-fewer))
    headline=[r for r in items if (r['unit'],r['first'],r['last'])==('PC_ENT','2025','2026')]
    return {'countries.csv':table(headline),'all-periods.csv':table(items),'comparisons.csv':table(summary),'sensitivity.csv':table(shifts)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,help='Saved original study reproduction archive')
    p.add_argument('--out',type=Path,help='Write rebuilt results to a new directory, without replacing files')
    a=p.parse_args()
    rows=from_archive(a.source) if a.source else parse((HERE/'rates.csv').read_bytes())
    outputs={'rates.csv':table(rows),**calculate(rows)}
    if a.out:a.out.mkdir(exist_ok=False)
    for name,data in outputs.items():
        if a.out:(a.out/name).write_bytes(data)
        else:need((HERE/name).read_bytes()==data,'Results differ in '+name)
        print(digest(data),name)
    print('All five tables rebuilt.' if a.out else 'All five tables matched.')
if __name__=='__main__':main()
