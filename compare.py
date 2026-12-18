"""Check how the EU gap in reported AI use changed, given each group's starting share.

Run with Python 3.10 or later. The only input is the published study/rates.csv.
This is a comparison of two surveys in selected industries, not a forecast.
"""
import argparse
import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

BASE = Path(__file__).resolve().parent
EU = "EU27_2020"
CODES = "AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()
CELLS = [(size, year) for size in ("10-49", "GE250") for year in ("2025", "2026")]


def observations(path):
    """Read four rates per geography. Keep Eurostat flags separate from values."""
    result = {code: {} for code in [EU, *CODES]}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["size"], row["year"]
            if row["unit"] != "PC_ENT" or key not in CELLS:
                continue
            code = row["geo"]
            if code not in result or key in result[code]:
                raise ValueError(f"Unexpected or duplicate observation for {code} {key}")
            rate = Decimal(row["percent"])
            if not rate.is_finite() or not 0 < rate <= 100:
                raise ValueError(f"Expected a positive percentage for {code} {key}")
            result[code][key] = (rate, row["status"].strip(), row["name"])
    for code, cells in result.items():
        if set(cells) != set(CELLS) or len({x[2] for x in cells.values()}) != 1:
            raise ValueError(f"Incomplete rates or inconsistent names for {code}")
    return result


def compare(small_before, small_after, large_before, large_after):
    """Hold the point gap constant by adding the same point gain to both groups."""
    reference = small_before + (large_after - large_before)
    distance = small_after - reference
    product_difference = small_after * large_before - large_after * small_before
    return {
        "same_gap_share_pct": reference,
        "actual_minus_same_gap_pp": distance,
        "gap_change_pp": -distance if distance else Decimal(0),
        "gap_direction": "narrower" if distance > 0 else "wider" if distance < 0 else "same",
        "faster_relative_growth": (
            "small" if product_difference > 0 else "large" if product_difference < 0 else "equal"
        ),
    }


def scenarios(path=BASE / "study" / "rates.csv"):
    for geo, cells in observations(path).items():
        values = [cells[pair][0] for pair in CELLS]
        flags = " | ".join(f"{s} {y} {cells[s, y][1]}" for s, y in CELLS if cells[s, y][1])
        region = "European Union" if geo == EU else cells[CELLS[0]][2]
        yield {
            "geo": geo,
            "name": region,
            "role": "EU" if geo == EU else "flagged" if flags else "country",
            "flags": flags,
            "small_2025_pct": values[0],
            "small_2026_pct": values[1],
            "large_2025_pct": values[2],
            "large_2026_pct": values[3],
            **compare(*values),
        }


def change(first, last):
    return ((last - first) * 100 / first).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def explain(row):
    code = row["geo"]
    print(f'\n{row["name"]} ({code})')
    if row["flags"]:
        print(f'Excluded from the country count. Break in series for small firms in 2025 ({row["flags"]}).')
    if code == EU:
        print("Weighted EU estimate published by Eurostat. Outside the country count.")
    for group, label in (("small", "10–49"), ("large", "250+")):
        before = row[group + "_2025_pct"]
        after = row[group + "_2026_pct"]
        print(f"{label} people   {before}% → {after}%   {after-before:+} points   {change(before, after):+}% relative")
    print(f'Small-firm share in 2026 for an unchanged gap   {row["same_gap_share_pct"]}%')
    print(f'Observed small-firm share minus that figure   {row["actual_minus_same_gap_pp"]:+} points')
    print(f'Change in the large-minus-small gap   {row["gap_change_pp"]:+} points')
    anchor = "eu" if code == EU else "country-" + code.lower()
    print("https://a-samadi.com/studies/ai-adoption-gap/#" + anchor)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codes", nargs="*", help="EU, DE, DK or other Eurostat codes. EL is Greece.")
    parser.add_argument("--csv", action="store_true", help="Write the selected comparisons as CSV. Defaults to all.")
    args = parser.parse_args()
    lookup = {r["geo"]: r for r in scenarios()}
    codes = ["EU27_2020" if x.upper() == "EU" else x.upper() for x in args.codes]
    for code in codes:
        if code not in lookup:
            parser.error("Choose EU or one of " + " ".join(CODES))
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(lookup[EU]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(lookup[k] for k in (codes or lookup))
        return
    print("AI use in selected industries, 2025–26 · Ahmadreza Samadi · Eurostat isoc_e_aits")
    for code in codes or [EU, "DE", "DK"]:
        explain(lookup[code])
    print("\nThe unchanged-gap share is a calculation using the observed large-firm gain.")
    print("The figures describe reported AI use. They cannot establish productivity or profit.")


if __name__ == "__main__":
    main()
