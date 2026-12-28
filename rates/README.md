# Can multiplying AI adoption rates reverse a market comparison?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

A market report says EU real estate firms were more likely than the average firm to use AI for marketing or sales. Its spreadsheet uses real percentages. **The calculation flips the answer.**

Eurostat reports **13.6%** for real estate and **13.9%** across the industries covered in 2026. A shortcut puts real estate ahead, at about **13.65%** against **13.39%**. The survey covers firms with at least ten employees or self-employed people. The broader comparison includes real estate.

[Check the six examples](https://a-samadi.com/studies/eu-ai-share-checks.csv) · [See the 21 comparisons](comparisons.csv) · [Inspect all 784 rows](observations.csv) · [Save a citation](rates.ris)

## Where does the wrong answer come from?

The spreadsheet takes the share of firms using AI and multiplies it by the share of AI users reporting a particular use. That identity works for consistent counts from the same population. Before using two published percentages, check that they describe that same population.

| 2026 EU firms | Use AI | Use AI for marketing or sales among AI users | Product | Directly reported share of all firms |
|---|---:|---:|---:|---:|
| Real estate | 37.2% | 36.7% | 13.6524% | **13.6%** |
| All covered industries | 32.5% | 41.2% | 13.3900% | **13.9%** |

The extra decimals show the arithmetic. For a market report, quote the last column and name the survey population.

Across industries, the technology table shows numbers for 27 EU countries and the marketing rows show numbers for 18. [Eurostat describes how it combines available data](https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm) in section 18.5. The public rows cannot tell us exactly which weights produced the difference. Rounding alone cannot account for the gap in the second row.

## Does this happen for other business uses?

The analysis compares seven purposes for each of three industries against the same broad benchmark. The order reversed in **two of 21** comparisons. Both involve real estate. For production processes the products put it ahead, 8.0352% against 7.93%. The published percentages put it behind, 8.0% against 8.2%. Both reversals hold throughout the rounding ranges.

| Which calculations can rounding reconcile? | Ranges overlap | Ranges separate | Excluded |
|---|---:|---:|---:|
| EU aggregates, four industry groups × seven purposes | 8 | 20 | 0 |
| Same checks separately for the 27 member states | 451 | 0 | 305 |

Rounding alone falls short in **20 of 28 EU aggregate checks**. Each check compares a product with a direct share for one group and purpose. A reversal compares **two** groups. The same benchmark is used three times per purpose. National rows span overlapping industries and purposes, and the sample excludes many incomplete rows. The counts measure arithmetic compatibility. They cannot establish a cause, a survey error, or whether the differences are statistically significant.

[Real estate and marketing](https://a-samadi.com/studies/ai-real-estate-eu/#rates) · [Construction and administration](https://a-samadi.com/studies/ai-construction-eu/#rates) · [Transport and logistics](https://a-samadi.com/studies/ai-transport-storage-eu/#rates)

## Check a rate before you quote it

Use the reported task percentage for **all** firms when estimating prevalence. If your source only gives a percentage for firms already using AI, ask for the corresponding all-firm row. A missing value should stay missing.

With Python 3.10 or later, from this directory in a [full repository download](https://github.com/ahmadreza-smdi/ai-adoption-gap/archive/refs/heads/main.zip), run these commands offline. The last three inputs are percentages for any AI use, the specific use among users, and the direct share among all firms. Enter 32.5 for 32.5%.

```sh
python3 rates.py --check
python3 -m unittest -v test_rates
python3 rates.py --rates 32.5 41.2 13.9
```

The product can range from 13.353175% to 13.426875%. The direct figure spans 13.85% to 13.95%. When intervals overlap, you still need to check geography, year, size band, survey routing and the denominator. The calculator assumes rounding to the nearest tenth of a percentage point.

## Data and method

This is an exploratory follow-up. The marketing example was visible before expanding the check to all seven purposes. The industries were selected for [earlier examples](../purposes/README.md). No independent review. AI assisted with analysis, programming, writing and translation.

- The 15 December 2026 snapshot uses [AI technologies](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aitn/default/table?lang=en) and [purposes](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aipn/default/table?lang=en). Both have annual observations for GE10. Use ANY with PC_ENT in the first table, then the named purpose with PC_ENT_AI_TANY and PC_ENT in the second. Use each row as published.
- The [technology file](isoc_e_aitn.tsv.gz) and [purposes file](../purposes/source/isoc_e_aipn.tsv.gz) are original compressed Eurostat tables. The [source log](sources.json) includes the JSON downloads used for a separate cross-check. The Python script checks the two TSV file digests before reading them. The optional `--write` flag regenerates both CSVs.
- NACE Rev. 2.1 codes M, F and H cover real estate, construction, and transportation and storage. C10-T951_X_L is the covered total excluding finance. MKTG_SLS covers marketing or sales, ORG_BAM administration or management, LOG logistics, PRD production processes, ICT_SECU digital security, FIN financial reasons and RND_INN_ACT research or innovation.
- Each observation keeps the three original cells. A missing, suppressed or flagged value excludes that triple. A colon indicates no published number. No country averages replace EU estimates. Each displayed percentage gets a closed interval of ±0.05 percentage points limited to 0–100. Multiply the two lower bounds and divide by 100, then repeat with the upper bounds. Touching intervals count as overlap. A strict reversal must switch sides without a tie. The final column requires both orderings to hold across the full intervals.

Cite Ahmadreza Samadi (2026), *Can multiplying AI adoption rates reverse a market comparison?* [Study record](CITATION.cff). Credit European Union, Eurostat for the two tables. Eurostat does not endorse this analysis. [Reuse information](https://ec.europa.eu/eurostat/help/copyright-notice).
