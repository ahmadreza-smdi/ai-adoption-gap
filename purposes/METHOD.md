# Comparing two published shares of AI use

The unit of analysis is a country, a purpose and a survey year. This exploratory follow-up asks whether changing the denominator reverses the order of small and large firms. The three sector illustrations were already known. The Polish example was selected from the results.

## Reproduction

Use Python 3.10 or later. No additional packages or connection are needed. From the directory containing this file, run the following commands.

```sh
python3 compare_uses.py
python3 compare_uses.py --geo PL --purpose MKTG_SLS
python3 build_reader.py
python3 -m unittest -v test_purposes
```

The first command recalculates and compares the three CSV files byte for byte. The second prints Poland's two years. The third rebuilds the reader in memory and checks it against the distributed file. To regenerate local outputs in a working copy, use `--write` with the first and third commands in that order. Other country codes follow Eurostat, including EL for Greece and EU27_2020 for the separate aggregate.

## What was counted

[Eurostat, AI purposes by size](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aips/default/table?lang=en) · annual · NACE Rev. 2.1 aggregate C10-T951_X_L · size classes 10-49 and GE250 · all 27 member states plus the EU aggregate · 2026 and 2025. The comparison covers selected industries. A person employed can be an employee or self-employed.

- PC_ENT uses all covered enterprises within the size class as the base.
- PC_ENT_AI_TANY uses those in the same class that already use at least one of the surveyed AI technologies.
- MKTG_SLS, ORG_BAM, FIN, PRD, ICT_SECU, LOG and RND_INN_ACT are the seven named purposes. Exclude ANY, GE2 and GE3 because they combine uses. A firm can report several uses.
- Collect four cells for every comparison. Exclude the whole comparison if any cell is absent, missing or flagged. In [observations.csv](observations.csv), blank status means unflagged, missing denotes no value and b denotes a break in the series. These rows remain available for inspection. The two flagged cells affect a single comparison. A zero is a value.
- Subtract the large-firm share from the small-firm share in each column. Opposite signs give a reversal. Equal shares under either base give a tie. Use decimal arithmetic. [comparisons.csv](comparisons.csv) contains 378 national rows and 14 EU rows including excluded combinations.
- Each published share has one decimal place. Allow 0.05 points either way for each rounded input. Report a conservative sensitivity count requiring both absolute differences to exceed 0.1 points. This check addresses rounding only. It cannot determine statistical significance.

## Two safeguards

**Use each rate as published.** For example, the EU small-firm AI adoption figure in the [technology table](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aits/default/table?lang=en) is 28.8% in 2026. The marketing share among AI users in the purpose table is 39.9%. Their product is about 11.5%, while the purpose table reports 11.9% of all covered small firms. Even allowing ±0.05 points on each input, the product stays below 11.6%. The published tables do not establish the reason for this discrepancy. Do not infer the all-firm rate by multiplication. See the [underlying technology rates](https://github.com/ahmadreza-smdi/ai-adoption-gap/blob/purposes-v1.0.0/study/rates.csv).

**Use a consistent group for year comparisons.** Restrict both years to the intersection of eligible country-and-purpose pairs. Count one pair once per year. The EU figure is a separately published estimate and is excluded from all country counts. Eurostat notes that European aggregates can include data of low reliability. These totals have no weighting by firm count, country size or economic value.

## Separate industry checks

The [industry table](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aipn/default/table?lang=en) provides all firms with at least ten people, EU aggregate, 2026. For M with MKTG_SLS, F with ORG_BAM and H with LOG, subtract the corresponding all-industry rate from the sector rate under both bases. [sectors.csv](sectors.csv) contains those three comparisons. The sector is part of the benchmark. Neither input table provides joint breakdowns by country, industry and firm size for this exercise.

## Data lineage and limits

[Source URLs, original dates and SHA-256 hashes](source/origin.json) · [Eurostat overview and methods](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_in_enterprises) · [Earlier archive](https://a-samadi.com/studies/business-ai-adoption/reproduce.zip).

The compressed TSV releases inside source/ were retrieved on 15 December 2026. The included code reads the TSV files. During publication, a separate check used the current Eurostat JSON at the URLs in the manifest and confirmed all 1,580 selected values and statuses, including missing cells. The manifest identifies those JSON files by hash. They are unnecessary for offline calculations.

The result describes survey estimates. No test of causality, revenue, adoption frequency or individual businesses is implied. There was no independent review. Data © European Union, Eurostat. The author is responsible for selection, analysis and translation.
