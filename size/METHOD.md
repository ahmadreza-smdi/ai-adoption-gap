# How to reproduce the firm size comparison

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [Findings](README.md) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/tag/firm-size-v1.0.0)

## Check one claim first

In the [rates](observations.csv), select BE, 2026 and size 50-249. The published estimate is 67.2%. Switch only the size to 10-249 and it is 48.8%. In the [comparison table](comparisons.csv) the difference is 18.4 percentage points. The combined estimate already includes the medium firms. This difference compares two ways of choosing peers. It cannot measure the effect of becoming larger.

For each year, keep only rows marked `included` and add `majority_changes`. The results are 0 of 27 in 2024, 3 of 26 in 2025 (Belgium, Denmark and Finland) and 5 of 26 in 2026 (Austria, Belgium, Luxembourg, Sweden and Slovenia). Each year has its own eligible set. A year-to-year change in this count mixes membership and rates.

## Reproduce the numbers offline

Extract the [complete package](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/firm-size-v1.0.0/Samadi-AI-Peers-1.0.zip). From the extracted directory, run the following with Python 3.10 or later. These four commands use only the standard library.

```sh
python3 peers.py --geo BE --year 2026 --people 80
python3 peers.py --geo PT --year 2026 --people 80
python3 build_reader.py --check
python3 -m unittest -v test_peers
```

The first command verifies the source digest, recalculates both CSVs byte for byte and prints the annual counts and selected rates. The second shows a missing peer rate. The third rebuilds the HTML in memory. Run `python3 build_reader.py --write` to write the reader. For the optional charts, run `python3 draw.py --write` with Pillow including RAQM, fontTools and Brotli. Font rendering can differ across platforms. The supplied Sora and Vazirmatn fonts carry the [SIL Open Font License](fonts/OFL.txt). File digests are in [SHA256SUMS.txt](SHA256SUMS.txt).

## Which enterprises count?

Data © European Union, Eurostat. The [survey methods](https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm) describe the enterprise weights and coverage. The included [raw TSV](isoc_e_aits.tsv.gz) is from [isoc_e_aits](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/isoc_e_aits?format=TSV&compressed=true), updated 15 December 2026 and retrieved 29 December 2026. A later API response may include revisions. The offline reader links to the live JSON for each place. The pinned TSV remains the source for this edition.

Keep annual frequency `A`, economic activity `C10-T951_X_L` in the published classification, technology `ANY` and percentage of enterprises `PC_ENT`. This measures reported use of at least one surveyed AI technology in selected industries. Count employees and self-employed people in the enterprise as a whole. A team size or a legal SME designation alone cannot select the row. Enterprises below ten people are outside this comparison.

## Reading the files

- **[observations.csv](observations.csv)** contains 28 geographies × 3 years × 5 size groups, or 420 positions. There are 419 numeric shares. Import `size` and `geo` as text so a spreadsheet preserves the codes. `geo` follows Eurostat, including EL for Greece and EU27_2020 for the EU. See [place names](words.json) under each language. `year` is the survey year.
- The separate size groups are `10-49`, `50-249` and `GE250` (250 or more). The published combined groups `10-249` and `GE10` (ten or more) overlap those rows. Never add their percentages. The EU row is an official aggregate and receives no vote in the country count.
- `share_pct` is the published percentage. Blank means unavailable. `flag` preserves Eurostat status. The Netherlands in 2025 carries `b` (break in series) for 10–49, 10–249 and 10+. Portugal in 2026 carries `u` (low reliability) with a blank medium rate. `relative_to_half` distinguishes above, below, half and missing at published precision.
- **[comparisons.csv](comparisons.csv)** has 84 rows. `role` separates 79 included country-years, three EU aggregates and two flagged country-years. We conservatively exclude a year if any small, medium or combined input has a flag. A break need not invalidate a single-year estimate. We retain all reported rates and leave the derived fields blank on the two flagged rows. The Netherlands returns in 2026 because this question uses a single year. The [annual change study](https://a-samadi.com/tools/ai-use-by-firm-size/) needs consecutive observations.
- `small_pct`, `medium_pct` and `combined_pct` copy the three published rates. `medium_minus_combined_pp` subtracts the combined rate from the medium rate. `majority_changes` is 1 when exactly one rate exceeds 50% and 0 otherwise. A displayed 50.0% counts as half. Comparisons use integer tenths of a percentage point.
- `equal_weight_pct` gives the simple mean of the small and medium percentages. `averaging_changes_majority` compares that illustration with the official combined rate using the same strict threshold. Four 2026 rows change under this shortcut (Austria, Belgium, Luxembourg and Sweden). The illustration gives each group half the weight regardless of the number of enterprises it represents.

## What this can support

These are descriptive estimates. We chose the example and threshold after inspecting the table. The calculation uses rounded values without confidence intervals. It cannot establish statistical significance, track individual enterprises, judge AI quality or predict financial returns. AI assisted the analysis, code and translations. There has been no independent review. Eurostat does not endorse this analysis.

Cite Ahmadreza Samadi, *EU AI adoption by company size, 2024–2026. Do most firms your size use AI?*, v1.0.0, 29 December 2026. Credit Eurostat table isoc_e_aits separately. [CFF](CITATION.cff) · [RIS](peers.ris) · [CSL JSON](peers.csl.json).
