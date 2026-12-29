"""Offline data and reader tests. No API calls or external Python packages needed."""
from collections import Counter
import csv
import gzip
import json
import unittest

import peers
import build_reader


class PeerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = peers.load()
        cls.observations, cls.summary = peers.tables(cls.cells)
        cls.raw = (peers.HERE / peers.SOURCE).read_bytes()
        cls.text = gzip.decompress(cls.raw).decode()

    def test_sizes(self):
        for count, value in [(1,None),(9,None),(10,"10-49"),(49,"10-49"),
                             (50,"50-249"),(249,"50-249"),(250,"GE250"),(10000,"GE250")]:
            self.assertEqual(peers.group(count), value)
        for count in (None, 0, False, -1, 25.5, "80"):
            with self.assertRaises(ValueError):
                peers.group(count)

    def test_cells(self):
        self.assertEqual(len(self.cells), 420)
        self.assertEqual(len(self.observations), 420)
        self.assertEqual(len(self.summary), 84)
        self.assertEqual(Counter(row['flag'] for row in self.observations), {"":416,"b":3,"u":1})
        self.assertEqual(Counter(row['role'] for row in self.summary),
                         {"included":79,"flagged":2,"aggregate":3})

    def test_each_year(self):
        for year, expected in [(2024,27),(2025,26),(2026,26)]:
            group = [r for r in self.summary if r['year'] == year and r['role'] == "included"]
            self.assertEqual(len(group),expected)
            self.assertNotIn("EU27_2020", [r["geo"] for r in group])

    def test_majority(self):
        for year, expected in [(2024,[]),(2025,["BE","DK","FI"]),(2026,["AT","BE","LU","SE","SI"])]:
            rows = [r for r in self.summary if r["year"] == year and r["majority_changes"] == 1]
            self.assertEqual([r["geo"] for r in rows], expected)
        self.assertEqual([r["geo"] for r in self.summary if r["averaging_changes_majority"] == 1],
                         ["AT","BE","LU","SE"])

    def test_belgium(self):
        row, = [r for r in self.summary if (r['geo'],r['year']) == ('BE',2026)]
        self.assertEqual([row[k] for k in ('small_pct','medium_pct','combined_pct',
                         'medium_minus_combined_pp','equal_weight_pct')], ['45.2','67.2','48.8','18.4','56.20'])

    def test_half(self):
        self.assertEqual(self.cells["CZ",2026,"50-249"], (500, ''))
        self.assertEqual([peers.majority(v) for v in (None,499,500,501)],
                         ["missing","below","half","above"])

    def test_status(self):
        self.assertEqual(self.cells["PT",2026,"50-249"],(None,'u'))
        self.assertEqual(self.cells["NL",2025,"10-249"][1],"b")
        self.assertEqual(self.cells["NL",2026,"10-249"],(576,""))
        for r in self.summary:
            if r["role"] == "flagged":
                self.assertEqual([r[k] for k in ("majority_changes","medium_minus_combined_pp",
                                 "equal_weight_pct","averaging_changes_majority")], [""]*4)

    def test_no_mixing(self):
        for r in self.summary:
            if r["role"] != "flagged":
                self.assertLess(float(r["small_pct"]),float(r["combined_pct"]))
                self.assertLess(float(r["combined_pct"]),float(r["medium_pct"]))

    def test_source_digest(self):
        with self.assertRaises(ValueError):
            peers.load(self.raw + b" ")

    def test_bad_rows(self):
        line, = [v for v in self.text.splitlines() if v.startswith("A,50-249,C10-T951_X_L,ANY,PC_ENT,BE\t")]
        for variant in ("", line + "\n" + line, line.replace("67.2","67.27"),
                        line.replace("67.2","100.1"),line.replace("67.2","67.2 u")):
            with self.assertRaises(ValueError):
                peers.parse(self.text.replace(line,variant))

    def test_csv(self):
        for n,b in peers.outputs(self.cells).items():
            self.assertEqual((peers.HERE / n).read_bytes(), b)
        with (peers.HERE / 'observations.csv').open(encoding='utf-8') as f:
            data = list(csv.DictReader(f))
            self.assertEqual(sum(r['share_pct'] == '' for r in data), 1)
            self.assertEqual(sum(r['share_pct'] != '' for r in data), 419)

    def test_languages(self):
        labels = json.loads((peers.HERE / "words.json").read_text(encoding="utf-8"))
        self.assertEqual(set(labels), {"ar","en","es","fa"})
        for d in labels.values():
            self.assertEqual(set(d), set(labels['en']))
            self.assertEqual(set(d["places"]), set(peers.GEOS))

    def test_offline(self):
        self.assertEqual(build_reader.build(), (peers.HERE / build_reader.FILE).read_bytes())


if __name__ == "__main__":
    unittest.main()
