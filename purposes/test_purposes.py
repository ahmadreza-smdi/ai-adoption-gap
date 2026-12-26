"""Offline checks for the business AI purpose comparison."""
import csv
from collections import Counter
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import compare_uses as study
import build_reader as reader


class Purposes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = study.analyze()
        cls.rows = cls.all['comparisons.csv']
        cls.index = {(r['geo'],r['year'],r['purpose']):r for r in cls.rows}

    def test_published(self):
        for name,rows in self.all.items():
            self.assertEqual(study.encode(rows),(study.ROOT / name).read_bytes())
        self.assertEqual(reader.generate(),reader.OUTPUT.read_bytes())

    def test_cartesian(self):
        self.assertEqual(len(self.rows),392)
        self.assertEqual(set(self.index),set(itertools.product(study.AREAS,study.YEARS,study.TASKS)))
        self.assertEqual(len(self.all['observations.csv']),1580)
        self.assertEqual(len(self.all['sectors.csv']),3)

    def test_coverage(self):
        self.assertEqual(Counter(r['status'] for r in self.all['observations.csv']),
                         {'':1326,'b':2,'missing':252})
        self.assertEqual({r['geo'] for r in self.rows if r['year']==2026 and r['result']=='excluded'},
                         set('CZ DK EE FR IT LT LV MT RO'.split()))
        self.assertEqual([k for k,r in self.index.items() if k[1]==2025 and r['result']=='excluded'],
                         [('NL',2025,'MKTG_SLS')])

    def test_poland(self):
        r=self.index['PL',2026,'MKTG_SLS']
        self.assertEqual(list(r.values())[4:],
                         ['8.9','35.8','66.8','57.2','-26.9','9.6','reversal','yes'])

    def test_all_signs(self):
        for r in self.rows:
            if r['result']=='excluded':
                self.assertEqual(list(r.values())[4:10],['']*6)
                continue
            a,b,c,d,p,q=map(Fraction,list(r.values())[4:10])
            self.assertEqual((a-b,c-d),(p,q))
            self.assertEqual(r['result']=='tie',a==b or c==d)
            self.assertEqual(r['result']=='reversal',(a<b and c>d) or (a>b and c<d))
            self.assertTrue(all(0<=v<=100 for v in (a,b,c,d)))
            if r['result']=='reversal':
                self.assertGreater(b,a)
                self.assertGreater(c,d)

    def test_size_not_sector(self):
        s=self.all['sectors.csv']
        self.assertEqual([(i['sector'],i['purpose'],i['sector_minus_benchmark_all_pp'],
                           i['sector_minus_benchmark_users_pp'])for i in s],
                          [('M','MKTG_SLS','-0.3','-4.5'),('F','ORG_BAM','-4.8','-3.4'),
                           ('H','LOG','1.3','10.2')])
        self.assertTrue(all(i['sizeclas']=='GE10' for i in self.all['observations.csv']
                             if i['table']=='isoc_e_aipn'))

    def test_aggregate(self):
        eu=[r for r in self.rows if r['scope']=='aggregate']
        self.assertEqual(len(eu),14)
        self.assertTrue(all(r['result']=='same' and Fraction(r['small_all'])<Fraction(r['large_all'])
                            and Fraction(r['small_users'])<Fraction(r['large_users'])for r in eu))

    def test_year_summaries(self):
        a,b=[study.summarize(self.rows,y)for y in study.YEARS]
        self.assertEqual((a['eligible'],a['reversals'],a['countries_with_reversal'],a['reversals_over_rounding_margin']),
                         (126,11,9,10))
        self.assertEqual(a['by_purpose'],{'MKTG_SLS':8,'RND_INN_ACT':2,'FIN':1})
        self.assertEqual((b['eligible'],b['reversals'],b['ties']),(188,31,1))

    def test_common_support(self):
        groups=[{(r['geo'],r['purpose']):r['result'] for r in self.rows if
                 r['year']==y and r['result']!='excluded' and r['scope']=='country'}for y in study.YEARS]
        common=groups[0].keys() & groups[1].keys()
        self.assertEqual(len(common),125)
        self.assertEqual([sum(group[k]=='reversal'for k in common)for group in groups],[11,18])

    def test_close_and_tie(self):
        self.assertEqual(self.index['AT',2026,'MKTG_SLS']['both_gaps_over_0_1_pp'],'no')
        self.assertEqual(self.index['EL',2025,'RND_INN_ACT']['result'],'tie')
        self.assertEqual(study.compare(['0.0','0.2','0.1','0.0']),('-0.2','0.1','reversal','no'))
        self.assertEqual(study.compare(['0.2','0.0','0.0','0.2']),('0.2','-0.2','reversal','yes'))

    def test_unavailable(self):
        for cell in ('','0.0 b',':',': |C','0.1 u','7.0 e'):
            for idx in range(4):
                values=['0.0','1.0','2.0','0.0']
                values[idx]=cell
                self.assertEqual(study.compare(values),('','','excluded',''))
        for cell in ('-1.0','2','100.1','nan','1.20'):
            with self.assertRaises(ValueError):
                study.decode(cell)
        with self.assertRaises(ValueError):
            study.compare(['0.0','1.0'])

    def test_markdown_table(self):
        text=(study.ROOT/'README.md').read_text(encoding='utf-8')
        table=re.findall(r'^\| ([^|]+) \| ([^|]+) \| (\d+\.\d) / (\d+\.\d) \| (\d+\.\d) / (\d+\.\d) \|$',text,re.M)
        self.assertEqual(len(table),11)
        labels=json.loads((study.ROOT/'words.json').read_text(encoding='utf-8'))['en']
        for country,task,*shares in table:
            code=study.AREAS[labels['areas'].index(country)]
            usage=study.TASKS[labels['tasks'].index(task)]
            r=self.index[code,2026,usage]
            self.assertEqual(r['result'],'reversal')
            self.assertEqual(shares,list(r.values())[4:8])

    def test_source_pins(self):
        raw=study.ROOT/'source'
        docs=json.loads((raw/'origin.json').read_bytes())
        for tbl,pin in study.DIGESTS.items():
            n=tbl+'.tsv.gz'
            self.assertEqual(docs[n]['sha256'],pin)
            self.assertEqual(hashlib.sha256((raw/n).read_bytes()).hexdigest(),pin)

if __name__=='__main__':
    unittest.main()
