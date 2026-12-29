# Do most firms your size use AI?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [Español](README.es.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

Imagine a Belgian business with 80 people. A board member says “Most firms like ours still don’t use AI” and points to **48.8%**. The number is real. It covers firms with **10–249 people**. Among firms with **50–249**, the group that includes this business, **67.2%** reported using AI in 2026.

[Download the offline comparison](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/firm-size-v1.0.0/Samadi-AI-Peers.html) · [Data, charts and code](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/download/firm-size-v1.0.0/Samadi-AI-Peers-1.0.zip) · [Cite this version](https://github.com/ahmadreza-smdi/ai-adoption-gap/releases/tag/firm-size-v1.0.0)

Open the HTML file locally, select a country and year, and enter the number of employees and self-employed people across the whole enterprise. Try Belgium at 49, 50 and 250. The reported rate changes from 45.2% to 67.2% to 89.6%. Hiring one person changes which row you read. It tells you nothing about what that hire would cause.

![Austria, Belgium, Luxembourg, Sweden and Slovenia each cross 50% when moving from the combined group to medium firms in 2026.](adoption-en.png)

## How often does the answer change?

In **5 of 26 comparable EU countries** in 2026, more than half of medium firms reported AI use while fewer than half of small and medium firms together did. The five were Austria, Belgium, Luxembourg, Sweden and Slovenia. Czechia’s medium rate was exactly 50.0% at published precision. Portugal had no reliable medium rate.

Across the EU, the estimates were 28.8% for small firms, 46.4% for medium firms and 70.8% for large firms. The official combined small and medium rate was 31.3%. The 32.5% rate for all firms from ten people also includes large firms. Each figure answers a different question.

## Why averaging two rates can mislead

Averaging Belgium’s small and medium percentages gives **(45.2 + 67.2) / 2 = 56.20%**. That gives both groups equal weight. Eurostat weights the enterprise estimates. Its published combined rate is **48.8%**. Using the simple average would reverse the majority answer in four countries in 2026. Slovenia illustrates the difference between the two tests. Its medium share exceeds half but the simple average stays below half.

For a board paper, give the year, place, size band and survey scope beside the number. To decide whether to buy a tool, measure the cost and quality of your own workflow. Adoption rates cannot establish a return on investment.

[EU AI adoption dataset by company size](observations.csv) · [Country comparisons](comparisons.csv) · [Method and reproduction](METHOD.md) · [Which group gained most each year?](https://a-samadi.com/tools/ai-use-by-firm-size/)

Source © European Union, Eurostat, [isoc_e_aits](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/isoc_e_aits?format=TSV&compressed=true), December 2026. Selected industries, any surveyed AI technology. Firms below ten people fall outside this exercise. Exploratory, AI-assisted work without independent review or Eurostat endorsement. [Survey methods](https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm).
