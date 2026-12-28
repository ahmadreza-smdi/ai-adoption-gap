"""Independent enumeration, table integrity and adversarial checks using only Python."""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from pathlib import Path
import tempfile, csv, unittest
import model
from source import HERE, REASONS, table


class TestModel(unittest.TestCase):
    def test_eu(self):
        audience,*v=model.load()['EU']
        self.assertEqual((audience,v),(99,[402,674,550,544,426,405,279,207]))
        self.assertEqual(model.limits(v),(0,326))
        self.assertEqual(sum(v),3487)

    def test_construction_and_transport(self):
        d=model.load()
        self.assertEqual(d['EU-F'][1],d['EU'][1])
        self.assertEqual(model.limits(d['EU-F'][1:]),(0,300))
        self.assertEqual(model.limits(d['EU-H'][1:]),(0,343))

    def test_absence(self):
        d=model.load()
        self.assertEqual(sum(None not in v for v in d.values()),20)
        self.assertEqual(d['EU-M'].count(None),3)
        self.assertNotIn(b'EU-M,',model.build()['scenarios.csv'])

    def test_all_admissible_small_tables(self):
        # Determine all attainable counts by direct enumeration, without calling the constructor.
        total=0
        for n,k in [(5,2),(6,3),(4,4),(3,5)]:
            patterns=[p for p in range(1,2**k)]
            found=defaultdict(set)
            for batch in combinations_with_replacement(patterns,n):
                margins=tuple(sum((p>>i)&1 for p in batch) for i in range(k))
                found[margins].add(batch.count(1))
            for v,attainable in found.items():
                lo,hi=model.limits(v,0,n)
                self.assertEqual(set(range(lo,hi+1)),attainable)
                for q in attainable:
                    model.verify(v,0,q,model.allocate(v,0,q,n),n)
                total+=1
        print('Exhaustive sets of margins',total)
        self.assertGreater(total,1000)

    def test_full_range(self):
        checked=0
        for data in model.load().values():
            if None in data:
                continue
            v=data[1:]
            for i in range(8):
                lo,hi=model.limits(v,i)
                for q in range(lo,hi+1):
                    model.verify(v,i,q,model.allocate(v,i,q))
                    checked+=1
        print('All attainable settings checked',checked)

    def test_weights(self):
        cases=defaultdict(list)
        with (HERE/'cost-patterns.csv').open(encoding='utf-8') as f:
            for r in csv.DictReader(f):
                cases[r['group'],r['case']].append(r)
        self.assertEqual(len(cases),40)
        actual=model.load()
        for (group,case),rows in cases.items():
            n=0
            totals=Counter()
            for row in rows:
                chosen=[key for key in REASONS if row[key]=='1']
                self.assertTrue(chosen)
                w=int(row['fictional_units'])
                n+=w
                for item in chosen: totals[item]+=w
                if chosen==['HCOST']:totals['single']+=w
            self.assertEqual(n,1000)
            self.assertEqual([totals[k] for k in REASONS],actual[group][1:])
            if case=='upper':
                self.assertEqual(totals['single'],min([totals['HCOST']]+[1000-totals[k] for k in REASONS[1:]]))
            else:self.assertEqual(totals['single'],0)

    def test_invalid(self):
        for v in [[0,0],[1001,4],[1000,-1],[True,999],[999.5,500],[1000]]:
            self.assertRaises(ValueError,model.limits,v)
        v=model.load()['EU'][1:]
        for j in [-1,8]:self.assertRaises(ValueError,model.limits,v,j)
        for q in [-1,327,1.1]:self.assertRaises(ValueError,model.allocate,v,0,q)
        fake=model.allocate(v,0,326)
        self.assertRaises(ValueError,model.verify,v,0,0,fake)
        fake[0]=1
        self.assertRaises(ValueError,model.verify,v,0,326,fake)

    def test_context_and_missingness(self):
        with (HERE/'cells.csv').open(encoding='utf-8') as f:raw=list(csv.DictReader(f))
        with tempfile.TemporaryDirectory() as tmp:
            dst=Path(tmp)/'case.csv'
            for key,err in [('year','2025'),('unit','PC_ENT'),('geo','EA'),('percent','-1.0'),('activity','M'),('size','GE250'),('reason','ETH')]:
                rows=[dict(r) for r in raw]
                rows[1][key]=err
                dst.write_bytes(table(rows))
                self.assertRaises(ValueError,model.load,dst)
            for key,value in [('status','u'),('percent','')]:
                rows=[dict(r) for r in raw]
                rows[1][key]=value
                dst.write_bytes(table(rows))
                self.assertIn(None,model.load(dst)['EU'])

    def test_replay(self):
        for name,value in model.build().items():
            self.assertEqual(value,(HERE/name).read_bytes())


if __name__=='__main__':
    unittest.main(verbosity=2)
