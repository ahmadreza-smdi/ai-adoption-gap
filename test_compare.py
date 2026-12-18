"""Offline checks for the two-year comparison and the associated public files."""
import csv
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree

from compare import BASE, CODES, EU, change, compare, observations, scenarios


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class ComparisonTests(unittest.TestCase):
    def test_package_integrity(self):
        for name, count in (("study", 67), ("figures", 125)):
            folder = BASE / name
            manifest = (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
            files = set()
            for line in manifest:
                expected, filename = line.split("  ", 1)
                path = folder / filename
                self.assertTrue(path.resolve().is_relative_to(folder.resolve()))
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, filename)
                files.add(filename)
            self.assertEqual(len(files), count)
        for item in ("countries.csv", "CITATION.cff", "sources.ris", "sources.csl.json"):
            self.assertEqual((BASE / "study" / item).read_bytes(), (BASE / "figures" / item).read_bytes())
        self.assertEqual((BASE / "CITATION.cff").read_bytes(), (BASE / "study/CITATION.cff").read_bytes())

    def test_country_identity(self):
        data = list(scenarios())
        self.assertEqual([r["geo"] for r in data if r["role"] == "flagged"], ["NL"])
        self.assertEqual([r["geo"] for r in data if r["role"] == "EU"], [EU])
        usable = [r for r in data if r["role"] == "country"]
        self.assertEqual(len(usable), 26)
        self.assertTrue(all(r["faster_relative_growth"] == "small" for r in usable))
        self.assertEqual(sum(r["gap_change_pp"] > 0 for r in usable), 19)
        self.assertEqual(sum(r["gap_change_pp"] < 0 for r in usable), 7)

    def test_all_four_shares_and_signs(self):
        originals = {r["geo"]: r for r in table(BASE / "study/countries.csv")}
        self.assertEqual(set(originals), {EU, *CODES})
        for row in scenarios():
            published = originals[row["geo"]]
            a, b, c, d = [Fraction(published[key]) for key in (
                "small_start", "small_end", "large_start", "large_end"
            )]
            self.assertEqual([a, b, c, d], [Fraction(row[key]) for key in (
                "small_2025_pct", "small_2026_pct", "large_2025_pct", "large_2026_pct"
            )])
            self.assertEqual(Fraction(row["same_gap_share_pct"]), d - (c - a))
            self.assertEqual(Fraction(row["actual_minus_same_gap_pp"]), (c - a) - (d - b))
            self.assertEqual(Fraction(row["gap_change_pp"]), Fraction(published["gap_change"]))
            self.assertEqual(row["gap_direction"], published["direction"])
            self.assertEqual(row["faster_relative_growth"], published["faster"])
            self.assertEqual(row["role"], published["role"])
            self.assertEqual(row["flags"], published["flags"])
            self.assertEqual((b - a) / a > (d - c) / c, published["faster"] == "small")
            for group in ("small", "large"):
                growth = change(D(published[group + "_start"]), D(published[group + "_end"]))
                self.assertEqual(growth, D(published[group + "_growth_pct"]))

    def test_examples(self):
        actual = {r["geo"]: r["same_gap_share_pct"] for r in scenarios()}
        for key, expected in [(EU, "32.8"), ("DE", "38.7"), ("DK", "50.8")]:
            self.assertEqual(actual[key], D(expected))

    def test_ties_and_decreases(self):
        self.assertEqual(compare(5, 6, 10, 11)["gap_direction"], "same")
        self.assertEqual(compare(5, 6, 10, 12)["faster_relative_growth"], "equal")
        self.assertEqual(compare(25, 20, 50, 43)["faster_relative_growth"], "large")
        self.assertEqual(compare(5, 4, 7, 5)["gap_direction"], "narrower")

    def test_incomplete_duplicate_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rates.csv"
            rows = (BASE / "study/rates.csv").read_text(encoding="utf-8-sig").splitlines()
            i = next(i for i, s in enumerate(rows) if ",PC_ENT,10-49,2025," in s)
            for value in ("0", "-1", "NaN", "100.1"):
                replacement = rows[i].rsplit(",", 2)[0] + "," + value + ","
                path.write_text("\n".join(rows[:i] + [replacement] + rows[i+1:]), encoding="utf-8")
                with self.assertRaises(ValueError):
                    observations(path)
            for broken in (rows + [rows[i]], rows[:i] + rows[i+1:]):
                path.write_text("\n".join(broken), encoding="utf-8")
                with self.assertRaises(ValueError):
                    observations(path)

    def test_csv_and_selection(self):
        args = [sys.executable, "-B", str(BASE / "compare.py")]
        data = subprocess.check_output(args + ["--csv"])
        self.assertEqual(data.replace(b"\r\n", b"\n"), (BASE / "same-gap.csv").read_bytes())
        subset = subprocess.check_output(args + ["--csv", "dk", "de", "EU"])
        rows = list(csv.DictReader(io.StringIO(subset.decode("utf-8"))))
        self.assertEqual([x["geo"] for x in rows], ["DK", "DE", EU])
        self.assertIn("Excluded", subprocess.check_output(args + ["NL"]).decode("utf-8"))
        self.assertNotEqual(subprocess.run(args + ["ZZ"], capture_output=True).returncode, 0)

    def test_chart_values(self):
        data = {r["geo"]: r for r in scenarios()}
        order = sorted((r for r in data.values() if r["role"] == "country"),
                       key=lambda r: (-r["gap_change_pp"], r["name"]))
        for lang in ("en", "fa"):
            for code in [*data, "all"]:
                root = ElementTree.parse(BASE / "figures" / f"{code}-{lang}.svg")
                if code == "all":
                    bars = root.findall('{*}rect[@height="14"]')
                    self.assertEqual(len(bars), len(order))
                    for bar, row in zip(bars, order):
                        delta = row["gap_change_pp"] * D("17.3")
                        self.assertAlmostEqual(D(bar.get("x")), 536 + min(0, delta))
                        self.assertAlmostEqual(D(bar.get("width")), abs(delta))
                else:
                    bars = root.findall('{*}rect[@height="26"]')[1::2]
                    self.assertEqual(len(bars), 4)
                    for bar, key in zip(bars, ("small_2025_pct", "small_2026_pct",
                                               "large_2025_pct", "large_2026_pct")):
                        self.assertAlmostEqual(D(bar.get("width")), data[code][key] * D("5.15"))


if __name__ == "__main__":
    unittest.main()
