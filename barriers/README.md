# AI adoption barriers in Europe. Was cost the only reason?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 28 December 2026 · [Español](README.es.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

A buyer hears that 46.9% of a group of firms in Spain cited high costs. Could most of those firms have cited **only** cost?

**No, if the published percentages describe the same group.** In this model, at least 265 of 469 fictional units of weight citing high cost also cite a lack of relevant expertise. That is about 56.5% of the cost group. The result is a lower bound. Eurostat does not report those individual combinations in the table.

[Download the offline comparison](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/barriers-v1.0.0/Price-alone.html) · [Try your own team counts](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/barriers-v1.0.0/Team-counts.html) · [Get the study, code and tests](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/barriers-v1.0.0/Samadi-AI-Adoption-Barriers-1.0.zip)

## Work it out from two numbers

The 2026 Eurostat table covers selected industries and enterprises with at least ten people. In Spain, 8.7% of the covered enterprises had considered AI without using it. Within that smaller group, 46.9% cited high costs and 79.6% cited a lack of relevant expertise. Firms could select multiple reasons.

| In a model with 1,000 units of weight | Spain | EU |
| --- | ---: | ---: |
| Cited high cost | 469 | 402 |
| Cited a lack of expertise | 796 | 674 |
| Places left outside the expertise group | 204 | 326 |
| Minimum citing both reasons | **265** | **76** |

Spain has only 204 places outside the expertise group. Even if all 204 cite cost, the remaining 265 cost citations must sit inside the expertise group. Divide 265 by 469 to answer the buyer’s question. Dividing by 1,000 would answer a different question about the whole subgroup.

In the EU example, the same calculation gives 76 of 402, about 18.9%. Here the figures allow a majority to cite cost alone. They also allow nobody to do so.

[Check the source cells](cells.csv) · [Compare 20 complete groups](cost-follow-up.csv) · [Read the method](METHOD.md)

## See how the result can change

Open the downloaded **Price-alone.html** in a browser. Select **Try Spain · High costs**. The language controls offer English, Persian and Arabic.

1. Choose **Most alone**. In the example, 204 units cite cost alone. Another 265 select cost and at least one other reason.
2. Choose **Fewest alone**. Now all 469 cost citations overlap at least one other reason. The eight published percentages stay fixed.
3. Switch to the EU. Look at the smaller group of 402 cost citations. How many could select high cost alone?

The dots are fictional units of weight. The model assumes the eight rounded percentages are exact, comparable shares of one population, that reasons may overlap freely and that each unit selects at least one. The two-number lower bound needs only a common base. The [rounding check](METHOD.md#rounding) still puts Spain above half when each input can vary by 0.05 percentage points. Differences in response coverage or sampling error are separate concerns.

## What should the buyer ask?

Suppose 12 of 20 teams say an AI trial is too expensive. Of the same 20 teams, 15 report a shortage of review time. How many teams could have selected cost alone? At most five. A discount leaves the review question open.

[Try three fictional team decisions](TEAM.md). Ask for the count that chose cost and no other option. Then ask what would still prevent a trial at a lower price. A survey response cannot predict adoption or the effect of a discount.

## Verify the work

The [reproduction guide](METHOD.md#reproduce) uses Python 3.10 or later and the standard library. The [coverage table](coverage.csv) records the 14 excluded groups. The [answer patterns](cost-patterns.csv) show fictional allocations at the extremes. This exploratory comparison was designed after inspecting the tables. I chose Spain because it stood out in that check.

Sources include Eurostat’s 2026 tables [by enterprise size](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_airnus/default/table?lang=en) and [by economic activity](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_airnun/default/table?lang=en), updated 15 December 2026. Data adapted for this analysis. Eurostat has not endorsed this interpretation.

[Versioned release](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/tag/barriers-v1.0.0) · [RIS](barriers.ris) · [CSL JSON](barriers.csl.json) · [Citation file](CITATION.cff) · [Earlier study on business uses of AI](https://a-samadi.com/studies/business-ai-adoption/)

Analysis and tools by Ahmadreza Samadi with AI assistance. No independent review.
