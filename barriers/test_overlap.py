import csv
from fractions import Fraction
from itertools import product
import unittest

from source import HERE, REASONS
from overlap import compare, cutoff, shared_floor


def read(name):
    with (HERE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class Overlap(unittest.TestCase):
    def test_exact_spain(self):
        fixed, stress = cutoff(469, 796)
        self.assertEqual(fixed, Fraction(265, 469))
        self.assertEqual(stress, Fraction(528, 937))
        self.assertGreater(stress, Fraction(56, 100))
        self.assertLess(stress, fixed)
        self.assertEqual(cutoff(402, 674)[0], Fraction(76, 402))

    def test_compare_to_examples(self):
        self.assertEqual(compare(), (HERE / 'cost-follow-up.csv').read_bytes())
        scenarios = read('cost-follow-up.csv')
        self.assertEqual(len(scenarios), 20)
        patterns = read('cost-patterns.csv')
        for r in scenarios:
            group = r['group']
            subset = [p for p in patterns if p['group'] == group and p['case'] == 'upper']
            self.assertEqual(sum(int(p['fictional_units']) for p in subset), 1000)
            hits = [p for p in subset if p['HCOST'] == '1']
            weights = [int(p['fictional_units']) for p in hits]
            joint = sum(int(p['fictional_units']) for p in hits
                        if any(p[k] == '1' for k in REASONS[1:]))
            self.assertEqual(int(r['cost_weight']), sum(weights))
            self.assertEqual(int(r['minimum_with_another']), joint)
            self.assertEqual(int(r['maximum_cost_alone']), sum(weights) - joint)
            self.assertEqual(int(r['majority_forced']), int(joint * 2 > sum(weights)))
        for flag in ['majority_forced', 'majority_forced_after_rounding']:
            self.assertEqual([r['group'] for r in scenarios if r[flag] == '1'], ['ES'])

    def test_ties_and_invalid_inputs(self):
        self.assertEqual(cutoff(400, 800)[0], Fraction(1, 2))
        self.assertLess(cutoff(400, 800)[1], Fraction(1, 2))
        self.assertEqual(cutoff(100, 0), (0, 0))
        for a, b in [(0, 500), (10.0, 500), (40, -1), (1001, 500), (500, 1010), (True, 1)]:
            with self.assertRaises(ValueError):
                cutoff(a, b)

    def test_rounding_edges(self):
        from model import load
        for counts in load().values():
            if None in counts:
                continue
            c, o = counts[1], max(counts[2:])
            _, bound = cutoff(c, o)
            grid = [shared_floor(10*c+i, 10*o+j, 10000)
                    for i, j in product(range(-5, 6), repeat=2)]
            self.assertEqual(bound, min(grid))

    def test_all_two_reason_patterns(self):
        # Exhaustively form all two-answer sets over six units, including
        # empty responses. Collect the lowest attainable overlap by counts.
        slots = range(6)
        subsets = [{i for i in slots if mask & (1 << i)} for mask in range(64)]
        possible = {}
        for a, b in product(subsets[1:], subsets):
            possible.setdefault((len(a), len(b)), []).append(Fraction(len(a & b), len(a)))
        for (c, e), ratios in possible.items():
            self.assertEqual(shared_floor(c, e, 6), min(ratios))


if __name__ == '__main__':
    unittest.main()
