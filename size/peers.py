"""Reproduce the firm size tables using Python 3.10+ and the local Eurostat TSV."""
import argparse
import csv
from decimal import Decimal
import gzip
from hashlib import sha256
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "isoc_e_aits.tsv.gz"
DIGEST = "887bfabb88a3e2f2923c9090ed5ae16e96064f8c2796c5c137baf4792104ab35"
EU = "EU27_2020"
GEOS = [EU] + "AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()
BANDS = ("10-49", "50-249", "GE250", "10-249", "GE10")
YEARS = (2024, 2025, 2026)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(text):
    """Retain missing and flagged cells. Store percentages as integer tenths."""
    tsv = csv.reader(io.StringIO(text), delimiter="\t")
    labels, *periods = next(tsv)
    require(labels == "freq,sizeclas,nace_r2_1,ai_tech,unit,geo\\TIME_PERIOD", "Changed dimensions")
    years = tuple(map(int, periods))
    require(years == (2021, 2023, *YEARS), "Changed survey years")
    cells = {}
    for key, *columns in tsv:
        freq, band, industry, kind, unit, place = key.split(",")
        if (freq, industry, kind, unit) != ("A", "C10-T951_X_L", "ANY", "PC_ENT"):
            continue
        if band not in BANDS or place not in GEOS:
            continue
        for year, entry in zip(years, columns, strict=True):
            if year not in YEARS:
                continue
            idx = (place, year, band)
            require(idx not in cells, "Duplicate cell")
            value, *flags = entry.split()
            n = None
            if value != ":":
                rate = Decimal(value)
                require(0 <= rate <= 100 and rate * 10 == int(rate * 10), "Invalid precision or range")
                n = int(rate * 10)
            cells[idx] = n, "".join(flags)
    keys = {(g, y, b) for g in GEOS for y in YEARS for b in BANDS}
    require(set(cells) == keys, "Missing or unexpected keys")
    missing = {k for k, (v, _) in cells.items() if v is None}
    require(missing == {("PT", 2026, "50-249")}, "Review missing observations")
    flags = {k: flag for k, (_, flag) in cells.items() if flag}
    expected = {("NL", 2025, b): "b" for b in ("10-49", "10-249", "GE10")}
    expected["PT", 2026, "50-249"] = "u"
    require(flags == expected, "Review status flags")
    return cells


def load(raw=None):
    if raw is None:
        raw = (HERE / SOURCE).read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, "Check the December 2026 snapshot")
    return parse(gzip.decompress(raw).decode())


def group(people):
    if type(people) is not int or people <= 0:
        raise ValueError("Use a positive whole number of people")
    if people < 10:
        return None
    if people < 50:
        return "10-49"
    return "50-249" if people < 250 else "GE250"


def majority(rate):
    if rate is None:
        return "missing"
    if rate == 500:
        return "half"
    return "above" if rate > 500 else "below"


def pct(n):
    return "" if n is None else f"{n / 10:.1f}"


def tables(cells):
    observations, comparisons = [], []
    for place in GEOS:
        for year in YEARS:
            selection = [cells[place, year, b] for b in BANDS]
            for band, (value, status) in zip(BANDS, selection, strict=True):
                observations.append(dict(geo=place, year=year, size=band, share_pct=pct(value),
                                         flag=status, relative_to_half=majority(value)))
            (small, sf), (medium, mf), _, (combined, cf), _ = selection
            role = "aggregate" if place == EU else "flagged" if sf or mf or cf else "included"
            valid = role != "flagged"
            equal = (small + medium) if valid else None  # twice the mean, in tenths
            comparisons.append(dict(
                geo=place, year=year, role=role, small_pct=pct(small), medium_pct=pct(medium),
                combined_pct=pct(combined),
                medium_minus_combined_pp=pct(medium - combined) if valid else "",
                majority_changes=int((medium > 500) != (combined > 500)) if valid else "",
                equal_weight_pct=f"{equal / 20:.2f}" if valid else "",
                averaging_changes_majority=int((equal > 1000) != (combined > 500)) if valid else ""))
    return observations, comparisons


def csv_file(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def outputs(cells):
    observations, comparisons = tables(cells)
    return {"observations.csv": csv_file(observations), "comparisons.csv": csv_file(comparisons)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geo", choices=GEOS, default="BE")
    parser.add_argument("--year", type=int, choices=YEARS, default=2026)
    parser.add_argument("--people", type=int, default=80)
    args = parser.parse_args()
    cells = load()
    for name, blob in outputs(cells).items():
        require(blob == (HERE / name).read_bytes(), "Mismatch in " + name)
    for year in YEARS:
        sample = [r for r in tables(cells)[1] if r["year"] == year and r["role"] == "included"]
        for col in ("majority_changes", "averaging_changes_majority"):
            print(year, col, sum(r[col] for r in sample), "of", len(sample),
                  " ".join(r["geo"] for r in sample if r[col]))
    if args.people <= 0:
        parser.error("Use a positive headcount")
    peer = group(args.people)
    if peer is None:
        print("Firms with fewer than ten people are outside this comparison.")
        return
    print(args.geo, args.year, "peer group", peer)
    for band in (peer, "10-249", "GE10"):
        v, flag = cells[args.geo, args.year, band]
        print(band, pct(v) + "%" if v is not None else "unavailable", majority(v), flag)
    print("b = break in series, u = low reliability. These are survey estimates.")


if __name__ == "__main__":
    main()
