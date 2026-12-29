# Are small firms catching up on AI in Europe?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026 · [Read the study](https://a-samadi.com/studies/ai-adoption-gap/) · [راهنمای فارسی](README.fa.md)

**Do most firms your size use AI?** In Belgium in 2026, 67.2% of medium firms reported AI use, compared with 48.8% of small and medium firms together. [Compare AI adoption by company size](size/README.md) · [EU AI adoption dataset](size/observations.csv) · [Offline comparison](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/firm-size-v1.0.0/Samadi-AI-Peers.html) · [Español](size/README.es.md) · [فارسی](size/README.fa.md) · [العربية](size/README.ar.md)

**Which firms use AI for marketing?** In Poland the answer changes when you count only firms already using AI. [Compare seven uses across Europe](purposes/README.md) · [Offline reader](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/purposes-v1.0.0/Samadi-AI-Use.html) · [فارسی](purposes/README.fa.md) · [العربية](purposes/README.ar.md)

**Was cost the only barrier to AI adoption?** In Spain, 46.9% of firms that considered AI without using it cited high costs. If both survey percentages cover the same group, more than half of those citing cost also lacked relevant expertise. [See the calculation](barriers/README.md) · [Test your team’s counts](barriers/TEAM.md) · [Español](barriers/README.es.md) · [فارسی](barriers/README.fa.md) · [العربية](barriers/README.ar.md)

**EU small firms would have needed to reach 32.8% adoption in 2026 to keep the gap with large firms unchanged. They reached 28.8%.** Yet relative to their starting share, adoption grew faster among small firms.

This repository shows how to check both claims using Eurostat survey estimates. It includes the published tables, Python code and charts for all 27 member states. The estimates describe firms in selected industries that reported using at least one of the AI technologies on the survey.

[Browse country charts](countries.md) · [Download the full project](https://github.com/ahmadreza-smdi/ai-adoption-gap/archive/refs/heads/main.zip) · [Get the smaller data and code archive](https://a-samadi.com/studies/ai-adoption-gap/reproduce.zip)

## How much growth would have kept the gap unchanged?

The EU share rose from 55.0% to 70.8% among large firms, a gain of 15.8 percentage points. Add those 15.8 points to the 17.0% starting share among small firms. That gives 32.8%, the level at which the distance between the two groups would have stayed at 38.0 points.

Small firms actually gained 11.8 points. Their relative increase was 11.8 ÷ 17.0, or 69.4%. The corresponding figure for large firms was 15.8 ÷ 55.0, or 28.7%. The lower starting value explains why small firms could grow faster proportionally while the gap rose to 42.0 points.

| Place | Small firms in 2025 | Small firms in 2026 for an unchanged gap | Observed in 2026 | Change in the gap |
| --- | ---: | ---: | ---: | ---: |
| [EU, weighted](figures/EU27_2020-en.png) | 17.0% | 32.8% | 28.8% | +4.0 points |
| [Germany](figures/DE-en.png) | 23.1% | 38.7% | 33.5% | +5.2 points |
| [Denmark](figures/DK-en.png) | 37.5% | 50.8% | 54.8% | −4.0 points |

The middle column holds the observed change for large firms fixed. It is a reference value for the calculation. The survey sets no adoption target.

[![EU survey estimates by firm size in 2025 and 2026. The gap grew from 38.0 to 42.0 percentage points.](figures/EU27_2020-en.png)](https://a-samadi.com/studies/ai-adoption-gap/#eu)

## Does the EU result hold in every country?

In all 26 countries with four unflagged estimates, small firms recorded faster relative growth. The gap in points widened in 19 countries and narrowed in seven. In the preceding 2024–25 comparison, small firms grew faster proportionally in 19 of 26. The year matters.

Each country counts once. The Netherlands has a break in its 2025 series for small firms. Its [separate comparison](study/notes/Samadi-AI-NL-en.txt) is outside the tally. Eurostat’s published EU estimate uses weights and includes the Netherlands.

[See the 26-country comparison](figures/all-en.png) · [Download the underlying shares](study/countries.csv) · [Inspect every unchanged-gap calculation](same-gap.csv)

## Check a claim before a business decision

**Could multiplying AI adoption percentages reverse a market comparison?** In real estate, the shortcut puts AI use for marketing above the EU benchmark. The direct figures put it below. [Check both reversals in 21 comparisons and try your own rates](rates/README.md) · [فارسی](rates/README.fa.md) · [العربية](rates/README.ar.md)

When a team says its use of AI is growing faster than a peer’s, ask for the starting percentage and the latest percentage for each group. Then ask how many extra cases met the same quality rule and how much time was spent checking them. The first question tests the growth claim. The second requires operating records that this survey cannot provide.

Small firms have 10–49 people and large firms have at least 250, counting employees and self-employed people. The surveys describe populations of firms. They cannot establish which individual firms adopted AI, why rates changed, or whether productivity or profit improved. Eurostat converted the 2025 estimates to the new 2026 industry classification. [Survey methods](https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20261215-2)

## Reproduce it offline

Extract the full ZIP. Open [figures/index.html](figures/index.html) locally to switch between languages, view a chart at full size or read its data table.

The following commands use Python 3.10 or newer and the standard library. Run them from the extracted project directory.

```sh
python3 compare.py EU DE DK
python3 compare.py --csv
python3 study/recalculate.py
python3 -m unittest -v
```

- [compare.py](compare.py) takes the four published rates directly from [rates.csv](study/rates.csv). Select any of the [country codes](countries.md). The optional CSV output covers all geographies by default. A positive value of `actual_minus_same_gap_pp` means the gap narrowed.
- [study/recalculate.py](study/recalculate.py) checks five tables, including both survey denominators, ten pairs of years and six sensitivity scenarios. [How to reproduce from the original Eurostat archive](study/README.md)
- [test_compare.py](test_compare.py) checks individual calculations, the country counts, all 276 chart bars, input errors and the two file manifests. The automated checks cover internal consistency. Independent human review remains open.

## Sources and citation

Ahmadreza Samadi (2026). [Are small firms catching up on AI in Europe?](https://a-samadi.com/studies/ai-adoption-gap/) Business AI in Europe · 2025–26 · v1.0. [CITATION.cff](CITATION.cff) · [RIS](figures/comparison.ris) · [CSL JSON](figures/comparison.csl.json)

Credit [Eurostat table isoc_e_aits](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aits/default/table?lang=en) separately. The source is the December 2026 release preserved in [Business AI in Europe](https://a-samadi.com/studies/business-ai-adoption/). This exploratory follow-up was selected after examining those data and prepared with AI assistance.

Source data © European Union, Eurostat. Eurostat bears no responsibility for these calculations or translations and does not endorse this work. [Font notices](figures/OFL.txt)
