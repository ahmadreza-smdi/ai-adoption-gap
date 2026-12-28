from collections import Counter
import csv
from decimal import Decimal as D
from fractions import Fraction
import unittest

import rates as r


class RateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = r.load()
        cls.rows = list(r.observations(cls.src))
        cls.pairs = list(r.pairs(cls.rows))

    def test_denominators(self):
        for unit, expected in [('PC_ENT', '13.9'), ('PC_ENT_AI_TANY', '41.2')]:
            self.assertEqual(self.src[r.EU, r.BENCH, 'MKTG_SLS', unit], expected)
        self.assertEqual(self.src[r.EU, r.BENCH, 'ANY', 'PC_ENT'], '32.5')

    def test_endpoints(self):
        for s in ('-1', '3.55', '25 b', 'NaN', 'Infinity', ':', ': u', ': @C', '100.1', '+0', ''):
            with self.assertRaises(ValueError):
                r.number(s)
        self.assertEqual(r.interval(r.number('100')), (D('99.95'), 100))
        self.assertEqual(r.interval(r.number('0.0')), (0, D('0.05')))
        self.assertEqual(r.compare(D('100'), D('0'), D('0.1'))['ranges'], 'overlap')

    def test_counts(self):
        self.assertEqual(len({(v['geo'], v['nace_r2_1'], v['purpose']) for v in self.rows}), 784)
        self.assertEqual(len(self.rows), 28 * 4 * 7)
        self.assertEqual(Counter(v['ranges'] for v in self.rows if v['geo'] == r.EU),
                         {'separate': 20, 'overlap': 8})
        self.assertEqual(Counter(v['ranges'] for v in self.rows if v['geo'] != r.EU),
                         {'excluded': 305, 'overlap': 451})

    def test_two_reversals(self):
        self.assertEqual(len(self.pairs), 21)
        for key in ('reversed_order', 'survives_rounding'):
            self.assertEqual([(x['sector'], x['purpose']) for x in self.pairs if x[key]],
                             [('M', 'MKTG_SLS'), ('M', 'PRD')])
        self.assertEqual([x['direct_order'] for x in self.pairs if x['reversed_order']], ['below']*2)

    def test_uncertain_order_and_tie(self):
        self.assertFalse(r.separated({'x_high': 3, 'x_low': 1}, {'x_low': 3, 'x_high': 4}, 'x'))
        self.assertEqual(r.order({'x': 3}, {'x': 3}, 'x'), 'equal')

    def test_exact_bounds(self):
        for v in self.rows:
            if v['ranges'] == 'excluded':
                self.assertNotIn('product_pct', v)
                continue
            x, y, d = (Fraction(v[k])*20 for k in ['any_cell', 'among_users_cell', 'direct_cell'])
            lo, hi = max(0, x-1)*max(0, y-1), min(2000, x+1)*min(2000, y+1)
            self.assertEqual(Fraction(v['product_low'])*40000, lo)
            self.assertEqual(Fraction(v['product_high'])*40000, hi)
            self.assertEqual(v['ranges'] == 'separate', hi < (d-1)*2000 or lo > (d+1)*2000)

    def test_bad_aggregate(self):
        for bad in [': u', '2.1 b', 'absent']:
            changed = dict(self.src)
            changed[r.EU, 'M', 'MKTG_SLS', 'PC_ENT'] = bad
            with self.assertRaises(ValueError):
                list(r.pairs(r.observations(changed)))

    def test_stored_data(self):
        for file, values in [('observations.csv', self.rows), ('comparisons.csv', self.pairs)]:
            payload = (r.ROOT / file).read_bytes()
            self.assertEqual(payload, r.encode(values))
            self.assertEqual(len(list(csv.DictReader(payload.decode().splitlines()))), len(values))


if __name__ == '__main__':
    unittest.main()
