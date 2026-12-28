"""What fraction of cost citations must include another reason?

Use the displayed margins for each complete group. Then stress test a
majority claim using a closed interval of half a tenth of a point on each
side of the two relevant displayed percentages. This is a rounding check
only. It does not account for sampling error or differences in item coverage.
"""
from fractions import Fraction
from decimal import Decimal
from model import load, limits
from source import HERE, REASONS, table, require


def shared_floor(cost, other, scale):
    """Minimum share of cost-citing weight also selecting this other reason."""
    require(0 < cost <= scale and 0 <= other <= scale, 'Invalid margins')
    return Fraction(max(0, cost + other - scale), cost)


def cutoff(cost, other):
    """Inputs count tenths of a percentage point. Outputs are exact fractions."""
    require(type(cost) == type(other) == int and 0 < cost <= 1000 and 0 <= other <= 1000,
            'Supply integer tenths of one percentage point')
    return (shared_floor(cost, other, 1000),
            shared_floor(2 * cost - 1, max(0, 2 * other - 1), 2000))


def percentage(tenths):
    return str(Decimal(tenths) / 10)


def compare():
    results = []
    for group, values in load().items():
        if None in values:
            continue
        _, cost, *other = values
        largest = max(other)
        fixed, stress = cutoff(cost, largest)
        low, high = limits(values[1:])
        require(low == 0 and fixed == Fraction(cost - high, cost),
                'Two-reason floor and eight-reason bound do not match')
        results.append(dict(
            group=group, cost_pct=percentage(cost),
            other_reason=REASONS[1 + other.index(largest)],
            other_pct=percentage(largest), base_weight=1000,
            cost_weight=cost, maximum_cost_alone=high,
            minimum_with_another=cost - high,
            minimum_share_numerator=fixed.numerator,
            minimum_share_denominator=fixed.denominator,
            majority_forced=int(fixed > Fraction(1, 2)),
            rounding_floor_numerator=stress.numerator,
            rounding_floor_denominator=stress.denominator,
            majority_forced_after_rounding=int(stress > Fraction(1, 2))))
    return table(results)


if __name__ == '__main__':
    require(compare() == (HERE / 'cost-follow-up.csv').read_bytes(), 'Different results')
    print('Reproduced the comparison for all 20 complete groups.')
