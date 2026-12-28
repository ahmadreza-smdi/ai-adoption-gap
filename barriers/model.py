"""Construct feasible joint answers without estimating anyone's response."""
from decimal import Decimal
from collections import Counter
import csv
from source import HERE, REASONS, layout, require, table

N = 1000


def limits(values, selected=0, n=N):
    require(type(n) is int and n>0 and len(values)>=2, 'Invalid population')
    require(type(selected) is int and 0<=selected<len(values), 'Unknown reason')
    require(all(type(v) is int and 0<=v<=n for v in values),'Invalid marginal')
    require(sum(values)>=n,'Cannot assign a reason to every unit')
    others = [v for i,v in enumerate(values) if i!=selected]
    return max(0, n-sum(others)), min(values[selected], n-max(others))


def allocate(values, selected, alone, n=N):
    low, high = limits(values, selected, n)
    require(type(alone) is int and low<=alone<=high, 'Outside the feasible range')
    flags = [1 << selected if j<values[selected] else 0 for j in range(n)]
    position = 0
    for i, size in enumerate(values):
        if i==selected:
            continue
        for j in range(size):
            flags[alone + (position % (n-alone))] |= 1 << i
            position += 1
    return Counter(flags)


def verify(values, selected, alone, distribution, n=N):
    require(all(type(m) is int and 0<m<2**len(values) and type(w) is int and w>0
                for m,w in distribution.items()),'Invalid answer pattern')
    require(sum(distribution.values())==n, 'Wrong population')
    require(distribution.get(1<<selected,0)==alone, 'Wrong exclusive count')
    for i,v in enumerate(values):
        require(sum(w for m,w in distribution.items() if m & (1<<i))==v, 'Changed marginal')


def load(path=HERE/'cells.csv'):
    with path.open(encoding='utf-8',newline='') as h:
        records = list(csv.DictReader(h))
    require(len(records)==9*len(list(layout())), 'Missing rows or extra rows')
    data = {}
    for group, source, geo, size, activity in layout():
        values = []
        for reason in ['TOTAL']+REASONS:
            hits = [x for x in records if x['group']==group and x['reason']==reason]
            require(len(hits)==1,'Expected one position for '+group+' '+reason)
            r, = hits
            unit = 'PC_ENT' if reason=='TOTAL' else 'PC_ENT_AI_EC'
            require((r['table'],r['year'],r['geo'],r['size'],r['activity'],r['unit'])==
                    ('isoc_e_'+source,'2026',geo,size,activity,unit),'Wrong population or unit')
            if r['status'] or not r['percent']:
                values.append(None)
            else:
                value = Decimal(r['percent'])*10
                require(value.is_finite() and 0<=value<=1000 and value==int(value),'Bad percentage')
                values.append(int(value))
        data[group] = values
    return data


def pct(v):
    return f'{v/10:.1f}'


def build():
    out, patterns, coverage = [], [], []
    for group, values in load().items():
        missing = [k for k,x in zip(['TOTAL']+REASONS,values) if x is None]
        coverage.append(dict(group=group,modeled='no' if missing else 'yes',
                             excluded_cells=' '.join(missing)))
        if missing:
            continue
        considered, *v = values
        for i, reason in enumerate(REASONS):
            low,high = limits(v,i)
            other = max(x for j,x in enumerate(v) if j!=i)
            largest = ' '.join(s for j,s in enumerate(REASONS) if j!=i and v[j]==other)
            out.append(dict(group=group,reason=reason,considered_nonuser_pct_all=pct(considered),
                            cited_pct=pct(v[i]),other_largest=largest,other_pct=pct(other),
                            alone_min_pct=pct(low),alone_max_pct=pct(high),
                            overlap_min_pct=pct(v[i]-high),overlap_max_pct=pct(v[i]-low)))
            for key, only in [('lower',low),('upper',high)]:
                distribution = allocate(v,i,only)
                verify(v,i,only,distribution)
                if i==0:
                    for mask,count in sorted(distribution.items()):
                        flags={name:int(bool(mask & (1<<j))) for j,name in enumerate(REASONS)}
                        patterns.append(dict(group=group,case=key,fictional_units=count,**flags))
    return {'scenarios.csv':table(out),'cost-patterns.csv':table(patterns),'coverage.csv':table(coverage)}


if __name__=='__main__':
    for name,payload in build().items():
        require(payload==(HERE/name).read_bytes(),'Mismatch in '+name)
    print('Recorded scenarios, cost patterns and coverage reproduced.')
