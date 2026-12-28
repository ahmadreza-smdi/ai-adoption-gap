# How to check every percentage

The source is the [preserved 2026 Eurostat snapshot](https://a-samadi.com/studies/business-ai-adoption/reproduce.zip) used in the original [business AI study](https://a-samadi.com/studies/business-ai-adoption/). Its [data notes](https://a-samadi.com/studies/business-ai-adoption/data-notes.md) describe scope, questionnaire routing, source dates and comparability. This follow-up was designed after looking at the figures. The EU and construction examples were chosen because they have the same displayed cost share.

## Who is counted

Annual, 2026. The EU figure is EU27_2020. The activity aggregate is C10-T951_X_L under NACE Rev. 2.1. The tables cover selected industries and count enterprises with ten or more employees and self-employed people combined. The figures are enterprise-weighted. Do not average the country rows to obtain the EU figure or apply these values to microbusinesses.

- TOTAL with PC_ENT measures the share of all covered firms that considered AI and did not use it.
- PC_ENT_AI_EC measures the share citing a reason within that subgroup. Only this unit enters the eight answer columns. More than one reason could be selected.
- Use the size table for the EU, three size bands and 27 member countries. Use the activity table for EU construction (F), transport and storage (H) and real estate (M). Every group has one total and eight reason cells. A missing, absent or flagged cell excludes that entire group. The 34 groups yield 20 complete inputs. The 14 exclusions include real estate, where three published reason values are unavailable. No missing value is set to zero.
- The eight codes in order are HCOST (high costs), LEXPT_RLV (lack of relevant expertise), CNC_VL_DPR (data protection or privacy concerns), LCLRY_LEG (unclear legal consequences), INCOMP_ESS (incompatible equipment, software or systems), DIF_AVL_QUAL (data availability or quality), ETH (ethical considerations) and NUSE (not useful).
- The archive contains both original TSV files and JSON-stat exports. The extraction script checks the archive digest, four source digests, individual values, flags and matching aggregate EU rows. The two formats come from the same provider.

## The construction

Think of 1,000 numbered spaces. Put the selected reason in the first P spaces. Let S be the sum of the counts for all other reasons and M the largest single count among those other reasons. Suppose Q spaces carry only the selected reason. We need Q at most P. We also need at least M spaces outside Q for the largest other reason. Finally, the other counts must cover all 1,000 minus Q remaining spaces at least once. This gives

    max(0, 1000 − S) ≤ Q ≤ min(P, 1000 − M)

Every integer between those limits works. Set aside the first Q spaces. Assign each other reason in consecutive positions on a circle through the remaining spaces, starting where the last reason stopped. Its count fits in one lap, so no position receives the same reason twice. Together the other reasons complete at least one lap. If no spaces remain, the other counts must all be zero. Thus every position receives an answer and every column count is preserved. These are possible arrangements. The slider assigns no probabilities to them.

In the EU example 674 units report missing expertise. At most 326 units could report high costs alone. Of the 402 citing high costs, at least 76 also give a different reason under these assumptions. The worked totals are exact for the displayed margins. If the true shares that rounded to 67.4% and 40.2% differ by up to 0.05 percentage points, the corresponding cap can move between 32.55% and 32.65%. The minimum overlap implied by those two shares can be as low as 7.50%. This rounding exercise says nothing about statistical precision. Different coverage by item would also limit the common-population interpretation.

## Files

- cells.csv preserves 306 positions with their year, geography, size class, economic activity, code, unit, value and status. Status u means low reliability. Absent indicates a coordinate outside the saved cube. Missing indicates a position with no value. A blank status on a number indicates no flag.
- coverage.csv lists included groups and exclusions. scenarios.csv has 160 calculations for 20 groups and eight reasons. Percentages for a reason, its exclusive share and overlap use the considering non-user subgroup. The column considered_nonuser_pct_all uses all covered firms instead.
- cost-patterns.csv contains two separate fictional allocations per included group. Select one group and one case. Multiply each binary column by fictional_units and sum within that case to recover each reason count out of 1,000. The lower and upper cases differ in the share reporting only high costs. Never add cases or treat these as actual respondents.
- source.py reads an optional local copy of the archived inputs. model.py recomputes all three output tables from cells.csv. test_model.py independently enumerates small possible answer patterns and checks both endpoints and every feasible intermediate setting.
- Price-alone.html contains the figures and the model. The same 1,000 marks remain on screen while the user changes the overlap. The answer combinations table shows the construction selected by the program.

Illustration and interpretation by Ahmadreza Samadi, with AI assistance. No independent review.

## Which group is the denominator?

A firm may give several reasons for considering AI without using it. Let C be the percentage citing high costs and E the percentage citing a lack of relevant expertise. If the two percentages have a common base, they can occupy at most 100 percentage points together before overlap becomes necessary. Among the cost citations, the minimum fraction also citing a lack of expertise is

    max(0, C + E − 100) / C       for C > 0

This bound uses just two percentages and allows unanswered items. To model cost alone across all listed reasons, the eight-column construction above also requires one or more reasons per unit and no additional restrictions on combinations. Both approaches assume comparable estimates for one common population.

[Spain and EU input cells at Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_airnus?lang=en&freq=A&sizeclas=GE10&nace_r2_1=C10-T951_X_L&time=2026&geo=ES&geo=EU27_2020) · [Eurostat’s discussion of enterprises and AI](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_in_enterprises)

In the Spanish example, C is 46.9 and E is 79.6. At least 26.5 points must overlap, so 26.5 divided by 46.9 gives about 56.5% of the weight citing cost. The [upper allocation](cost-patterns.csv) for ES shows that one arrangement can keep all eight percentages and give cost alone to 204 units out of 1,000. That leaves 265 of 469 cost citations with another reason. The weights represent an illustration. This table cannot identify how a real firm responded.

For each of 20 complete groups, [the comparison](cost-follow-up.csv) uses the largest other reason in place of E. Its code appears in the other_reason column. The numerator and denominator columns give exact fractions. A majority flag of 1 means that every compatible allocation has more than half of cost citations overlapping another reason. A 0 leaves that majority unproven. Spain was the only 1 among the 20 groups. They include overlapping sectors, sizes and geographies. The selection reflects missing data and is unsuitable for a country ranking. I chose the example after seeing the results.

## Rounding

For a sensitivity check, allow a closed interval of 0.05 percentage points either side of each displayed percentage. In the positive part of the formula, the fraction equals one minus (100 − E) divided by C. It increases as either percentage increases. The most conservative case uses the two lower endpoints. For Spain that gives

    (46.85 + 79.55 − 100) / 46.85 = 528 / 937 ≈ 56.35%

The majority conclusion survives this change. This interval only checks display precision. It says nothing about statistical uncertainty, different item populations, missing responses or the effect of a discount. Consult the questionnaire and available quality information before applying such a calculation.

## Reproduce

Extract the release ZIP, open its folder in a terminal and use Python 3.10 or later. These commands read local files and need only the standard library.

    python3 -B model.py
    python3 -B overlap.py
    python3 -B -m unittest discover -v

To check all 306 input positions against the saved Eurostat TSV and JSON exports, download the [original research archive](https://a-samadi.com/studies/business-ai-adoption/reproduce.zip) separately and run the next command with its local path.

    python3 -B source.py /path/to/reproduce.zip

The source exports come from the same provider. Agreement between them checks transcription. The original source tables are [isoc_e_airnus](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_airnus/default/table?lang=en) and [isoc_e_airnun](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_airnun/default/table?lang=en). Eurostat updated them on 15 December 2026. Data adapted by Ahmadreza Samadi. Eurostat does not endorse this analysis.
