# Are small firms catching up on AI in Europe?

Ahmadreza Samadi · 18 December 2026 · Version 1.0 · Prepared with AI assistance

[Read the analysis](https://a-samadi.com/studies/ai-adoption-gap/) · [تحلیل به فارسی](https://a-samadi.com/fa/studies/ai-adoption-gap/) · [Country table](countries.csv)

The notes folder contains the EU comparison and each national comparison in English and Persian. Open a UTF-8 text file in either language to read its sources.

## What changed between 2025 and 2026?

Across all 26 EU member countries with four unflagged estimates, the share of small firms reporting AI use grew faster proportionally than the corresponding share of large firms. The difference in percentage points widened in 19 and narrowed in seven.

| Geography | Small firms, 2025 → 2026 | Large firms, 2025 → 2026 | Change in gap |
|---|---|---|---|
| EU aggregate | 17.0% → 28.8% | 55.0% → 70.8% | +4.0 points |
| Germany | 23.1% → 33.5% | 57.0% → 72.6% | +5.2 points |
| Denmark | 37.5% → 54.8% | 74.5% → 87.8% | −4.0 points |

Why the result matters in a business meeting is straightforward. A team can grow fastest from a small starting share while another adds more verified work. Ask for the starting level, the end level, the number of additional usable results, the time spent reviewing them and the errors. The survey establishes only reported use. The order example in the article illustrates the arithmetic with invented numbers.

## Exactly what was counted

The source is the December 2026 vintage of [Eurostat table isoc_e_aits](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aits/default/table?lang=en), frozen in [Ahmadreza Samadi’s published study archive](https://a-samadi.com/studies/business-ai-adoption/reproduce.zip). The live table may change.

- Keep annual observations, the selected industry total `C10-T951_X_L`, technology `ANY` and denominator `PC_ENT`. A firm reports at least one listed AI technology. Size is based on employees and self-employed people. Compare 10–49 people with 250 or more. Firms with fewer than 10 and those with 50–249 are outside this comparison.
- For each group, divide the change in its reported share by the starting share and multiply by 100. For each year subtract the small-firm share from the large-firm share. The change in this difference is in percentage points. Compare before rounding to one decimal.
- For a country to enter the main count, all four size-by-year rates must be positive and unflagged. The Netherlands has a series-break flag on the small-firm rate in 2025. This conservative rule does not establish the timing or effect of the break. Including all 27 yields 27 with faster relative growth for small firms, 19 wider gaps and eight narrower gaps.
- The EU aggregate uses Eurostat’s published weighted estimate. Each member counts once in the country comparison, with the aggregate excluded. All 27 country rows can be inspected. No individual firm was followed.

## What could change the answer?

Eurostat introduced the NACE Rev. 2.1 industry classification in 2026. The comparable 2025 figures are estimates based on the previous classification. See [Eurostat's methods note](https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20261215-2).

The 2025–26 totals agree under `PC_ENT_IUSE`, a denominator restricted to enterprises with staff internet access. In 2024–25 small firms had faster relative growth in 19 of 26 eligible countries. In 2021–23 the count was ten of 25. Survey wording and coverage can change. Media generation was introduced in 2025. Programming code was explicitly mentioned in 2026. There is no 2022 wave here. Longer comparisons use endpoint flags only and can span a flagged intermediate year. They serve as sensitivity checks.

Allow each of the four reported rates to move by up to 0.05 points. The directions of all 26 relative comparisons and point changes remain the same. Allow one point per rate, in the worst direction for each comparison separately. Twenty-one comparisons still favor small firms on relative growth. Fourteen still show a wider gap, one a narrower gap and eleven could go either way or tie. These are hypothetical bounds applied to rounded rates. The source offers no sampling errors or covariance for a significance claim.

This follow-up was exploratory. The EU direction and the size-group data were already known. Product quality, causal effects and return on investment cannot be inferred. The result concerns the survey period, selected sectors and the specified endpoint rule.

## Reproduce the tables

Use Python 3.10 or later. All code runs offline with the standard library. In this folder, run the following command to rebuild the five tables in memory and check them against the included copies.

```sh
python3 recalculate.py
```

To start with the original archived Eurostat JSON and TSV, supply the saved December 16 study ZIP. The script checks the exact archive and source hashes, cross-checks each rate and flag and checks the original study’s size rows. It reads specific data files in that archive and never executes its code.

```sh
python3 recalculate.py --source /path/to/reproduce.zip
```

For a separate rebuild, add `--out new-directory` with a path that does not yet exist. The script rebuilds the five data tables. The two language editions and country notes are separate editorial text.

| File | Contents |
|---|---|
| [rates.csv](rates.csv) | 560 source observations for the 27 members plus the EU, two sizes, two denominators and five waves. Blank status means unflagged. The letter b marks a break. |
| [countries.csv](countries.csv) | 2025–26, under the main denominator. The role identifies the EU, counted countries and the flagged row. |
| [all-periods.csv](all-periods.csv) | All ten pairs of waves for each geography and denominator. Start and end are percentages, points are differences, growth is relative to the starting level. |
| [comparisons.csv](comparisons.csv) | Forty country counts covering ten pairs of waves, two denominators and two flag rules. |
| [sensitivity.csv](sensitivity.csv) | Rounding and hypothetical shifts per cell, clipped to 0–100. The two comparisons are stressed separately. |
| [provenance.json](provenance.json) | Archive checksums, survey dimensions, source dates and original URLs. |
| [sources.csl.json](sources.csl.json) and [sources.ris](sources.ris) | Two published source records in each format. |

## Attribution

The EU rates and widening appeared in [Business AI in Europe · 2026](https://a-samadi.com/studies/business-ai-adoption/) by Ahmadreza Samadi, version 2.0.0, 16 December 2026. The country counts and relative growth comparisons are separate calculations in this follow-up. Keep the survey scope and the flag rule with any figures.

Source data © European Union, Eurostat, December 2026. Eurostat bears no responsibility for these calculations or translations and does not endorse this work.
