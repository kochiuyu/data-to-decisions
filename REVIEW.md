# Data to decisions | A visual route into the methods

28 December 2026 · [Open the course](https://kochiuyu.github.io/data-to-decisions/) · [Find a diagram by question](https://kochiuyu.github.io/data-to-decisions/diagrams/)

**What would change your answer?** The 29 new diagrams give students a way to check one part of a calculation before tackling the whole method. The course now has 59 explanatory diagrams, alongside the 55 existing data plots. The 20 presentations still contain 749 slides.

## Open an example

Extract the folder and open [Find a diagram by question](DIAGRAMS.html). Each question leads to the picture in the reading. Select the number on the right to project the same example. The 13 main examples, 12 illustrated Python steps and four mathematical examples all use existing slides.

For an independent session, save [the portable guide](visual-guide.html) and open it in a browser. It includes the ten short lessons, the illustrations and the Python material. The [full course](dist/index.html) adds the formal readings, presentations, assignments and labs. See [Start here](START-HERE.md) for a suggested first session.

### Three questions to try

- [Could two stores be six points above the line and have different effects on it?](dist/lesson-4.html#visual-moving-store) First add a store at the average delivery time. Then add it further away, keeping the gap at six points. Return it to the old line. Which move changes the slope?
- [Where did the 400 reports come from?](dist/lesson-7.html#visual-pilot-units) Count the 50 stores that went into the lottery. Eight reports from each store give 400 rows. [Compare the intervals](dist/lesson-7-appendix.html#python-visual-3) to see how treating those rows as independent affects the cost decision.
- [How much can extra staff explain?](dist/lesson-10.html#visual-competing-savings) Start with an estimated reduction of 4.585714 percentage points. A point saves 8.40 currency units per adopter each week. Alerts cost 20. If staffing accounts for 2.20 points, the remaining net saving is 0.04. At 2.50 points it becomes a loss of 2.48. Ask for staffing dates and coverage before attributing the improvement to alerts.

## Try one difficult line

[Lesson 9](dist/lesson-9-appendix.html#python-split-1) asks which stores make fair comparisons. Before reading the code, count the decisions. Fifty stores each supply eight weeks of reports. There are 400 reports and only 50 decisions to adopt or decline alerts.

In the portable guide, choose **09 · Matching stores** and then **Python**. Try [the four operations](visual-guide.html#9/python-split-1) one at a time. Pause at the first output. What does each of the numbers 400, 50 and 8 count? You can work through the example using the saved outputs, even without installing Python.

1. **Read the figure.** Store S051 recorded 142 stockout product-days across 1,120 checks. Its eight weekly rates have the same denominator, so their unrounded mean is also 12.68% after rounding.
2. **Follow one operation at a time.** Watch Python form groups, select the rate column, calculate a mean and put the identifying columns back into an ordinary table.
3. **Change the grouping.** [Use the three settings](dist/lesson-9-appendix.html#python-try) to produce two status averages, 50 store rows or 400 weekly rows. Only the middle result gives one row for each adoption decision.
4. **Follow the harder step.** [Start with two adopters and three possible matches](dist/python-bridge.html#symbol-9). Changing the order can change a tie. Then [build the full distance table](dist/lesson-9-appendix.html#python-split-3) for 26 adopters and 24 possible comparisons. A close match on observed characteristics still leaves open the possibility of unmeasured differences.
5. **Check what the number indexes.** [Follow S056](dist/lesson-9-appendix.html#python-visual-3). Python starts counting at zero, so position 8 means the ninth control. That position refers to row 13 in the original table, store S064. Its outcome is 85 stockout product-days against S056’s 78. Divide the difference by 1,120 and multiply by 100 to get a reduction of 0.625 percentage points. Using row 8 would silently pick S059 and give about 4.55 points instead.

In [the same lab on slide 6](dist/lesson-9-appendix.html?present=1&slide=6&view=diagram), choose **index** and then **Show code**. Line 6 is marked. Choose **Show diagram**, then **Rates**, to follow the subtraction on line 7.

### Why different answers can involve different stores

Each row below starts from the same 26 adopters in Lesson 9. The matching rules use different information. Read each row as an alternative design. Check who remains before comparing the resulting estimates.

| Rule | Adopters with a match | What to check |
|---|---:|---|
| Nearest store on three starting characteristics, with no distance limit | 26 | [Distance and position](dist/lesson-9-appendix.html#python-visual-3). A nearest store may still be far away. |
| Same location type and delivery time | 20 | [Which six drop out?](dist/lesson-9.html#visual-shrinking-pool) None with a five-day wait finds a control. |
| Same location type, wait and five-point starting-rate band | 13 | [Try S062 and S080](dist/lesson-9.html#practice-python-9). Seven more adopters lose their final option. |
| Closest adoption score within the specified limit on log odds | 19 | [Count repeated controls](dist/lesson-9-appendix.html#python-visual-6). Ten stores supply the 19 comparisons. |
| Same score rule, also requiring the same location type | 18 | [Follow one adopter](dist/lesson-9.html#visual-partner-change). S056 changes partners. S088 loses its match. |

Requiring controls to share an adopter’s city status changes eight partners. Ten pairs stay together. One adopter loses its match. Ask why S062 keeps a match here despite losing one under the five-point band rule. Its closest eligible score is 0.17026 away on the log odds scale, within the limit of 0.17333. Rounding only the limit to 0.17 would incorrectly exclude it. [Try the decision independently](dist/lesson-9.html#independent-practice).

### Which change moved the estimate?

In [Lesson 9, slide 33](dist/lesson-9.html?present=1&slide=33), cover the middle point. The reported reduction rises from 2.562 to 2.796 percentage points. Would adding the band raise the estimate if we kept the same adopters?

Reveal the middle point. Keeping the original controls and averaging only the 13 adopters who qualify under both rules gives 2.825. For these 13, adding the band *lowers* the estimate to 2.796. Only S099 changes controls. Its original eight controls averaged 10.290% and its two remaining controls average 9.911%. The adopter's own stockout rate stays at 7.857%. Dividing the 0.379-point change by 13 accounts for the 0.029-point fall.

To reproduce the middle point, run the [worked notebook](dist/assets/lesson9-lab.ipynb) through [step 4](dist/lesson-9-appendix.html#python-4). Insert a new code cell. Predict how many gaps should be available before you calculate the mean.

```python
t = l9_frame
controls = t.stockout_rate.where(t.offer == 0)
peers = controls.groupby([t.lead_days, t.urban]).transform("mean")
same = l9_comparisons[1]["kept"]
gaps = peers.loc[same] - t.loc[same, "stockout_rate"]
print(len(gaps), gaps.count(), round(gaps.mean(), 5))
```

1. `t` is a short name for the original table of 50 stores. No rows have been removed.
2. `where` keeps the rates of nonadopters and marks adopters' rates as missing in a separate column. The original rates stay in `t`.
3. `groupby` puts stores with the same wait and city status together. `transform("mean")` ignores the missing entries, then repeats each group's control mean on every row in it. The band is deliberately absent here.
4. `[1]` means the second rule. Its `kept` list gives the row labels of the 13 adopters retained under that rule.
5. `loc` selects these rows on each side of the subtraction. Each adopter gets one gap, even if it has several controls.
6. Expect `13 13 2.82486`. The first number counts selected rows. The second counts nonmissing gaps. If those counts differ, check for a group without controls before interpreting the mean.

## What to try in every lesson

| Lesson | Start with the idea | Follow the calculation |
|---|---|---|
| 1 · Measurement | [Correct one of two identical counts](dist/lesson-1.html#visual-reshape-keys) | [Join delivery times to weekly reports](dist/lesson-1-appendix.html#python-visual-4) |
| 2 · Probability | [Start with 79 stores, then 29](dist/lesson-2.html#visual-two-starts) | [Find the share using a bar’s area](dist/lesson-2-appendix.html#python-visual-4) |
| 3 · Sampling | [Keep each store’s readings together](dist/lesson-3.html#visual-paired-gaps) | [Test a store exactly on the cutoff](dist/lesson-3-appendix.html#python-visual-6) |
| 4 · Regression | [Move one observation](dist/lesson-4.html#visual-moving-store) | [Build the bend in a forecast](dist/lesson-4-appendix.html#python-visual-6) |
| 5 · Multiple regression | [Separate wait from location](dist/lesson-5.html#visual-remaining-variation) | [Change the starting point on the scale](dist/lesson-5-appendix.html#python-visual-5) |
| 6 · Forecasting | [Use week 14 only after it ends](dist/lesson-6.html#visual-forecast-handoff) | [Work out why a coefficient becomes zero](dist/lesson-6-appendix.html#python-visual-6) |
| 7 · Experiments | [Count stores before reports](dist/lesson-7.html#visual-pilot-units) | [Compare two ranges of plausible savings](dist/lesson-7-appendix.html#python-visual-3) |
| 8 · Causal diagrams | [Select only stores that triggered a warning](dist/lesson-8.html#visual-path-switches) | [Trace a change of sign](dist/lesson-8-appendix.html#python-visual-5) |
| 9 · Matching | [Tighten the matching rule](dist/lesson-9.html#visual-shrinking-pool) | [Go from 400 rows to 50 stores](dist/lesson-9-appendix.html#python-visual-1) |
| 10 · Changes over time | [See an eight-point gain with no alerts](dist/lesson-10.html#visual-return-to-usual) | [Combine both errors from one store](dist/lesson-10-appendix.html#python-visual-5) |

The four maths examples revisit [expected loss](dist/lesson-2-appendix.html#visual-average-cost), [bias and precision](dist/lesson-3-appendix.html#visual-target-spread), [averages on a log scale](dist/lesson-4-appendix.html#visual-log-middle) and [the uncertainty in a sum of slopes](dist/lesson-5-appendix.html#visual-paired-slopes).

## Practice and teaching

- Open **Read the figure** below a main example, then **Try … lines of Python**. Predict the result, check the explanation for each line and compare the outputs after one edit. The ten examples explain 51 lines of Python. The web pages display saved results. Type or change code in a notebook.
- Give students the first ten pages of [Diagram practice](dist/assets/diagram-practice.pdf). Each sheet has three questions. Pages 11–20 give the worked answers. The [companion notebook](dist/assets/diagram-practice.ipynb) has the same diagrams and ten independent cells. Use Python 3.12. Each of these ten small examples uses only the standard library.
- Use **Classroom mode** to pause before revealing the worked example. The diagram index has a discussion prompt per lesson. During a presentation, use the button on the slide to switch between the picture and its source table, calculation or code. The **Notes** panel is visible to the audience.
- The complete course has 72 worked Python steps, 40 optional refreshers, 208 displayed equation blocks, 487 main slides and 262 appendix slides. [Four starter rows](dist/python-bridge.html#four-rows) and [the short reference](dist/assets/python-by-hand.pdf) are available for a quick refresher.

## Two details worth keeping in mind

### A value on a boundary in Lesson 3

Store S095 had 17 audited and 10 system-recorded shortage product-days in 140 checks. The gap is exactly 5 percentage points. The computer represented it as slightly below 5 and the original chart put it in the preceding bar. The reading and the lab stabilise the value at the bin boundary before counting. The two adjacent counts are 2 and 2. The rule applies only to the histogram. All 30 pairs, six data files and saved statistical results are unchanged.

### Why a hand match can differ in Lesson 9

At [step 3](dist/lesson-9-appendix.html#python-3), S069 starts with 141 stockout product-days out of 1,120. S059 has 145 and S075 has 137. Both comparison stores match on location and delivery time. Count the gaps and they tie, four product-days either way.

Python compares stored percentages. A tiny rounding difference puts S075 first and the 26 pairs average a 2.89835 point reduction. If you recognise the tie in whole counts and choose the lower store ID, S059 replaces S075. That changes one comparison by 10 product-days. The average rises by 100 × 10 ÷ (1,120 × 26) ≈ 0.03434 points to 2.93269. Either way the rounded answer is about three points. Choose the tie rule before consulting outcomes. This example concerns the distance on three starting characteristics. The later propensity score exercise specifies its own rule.

## Checks and limits

The course uses simulated records and labelled teaching examples. The calculations describe those examples only. The [rebuild instructions](README.md#reproduce) cover the website, portable guide and index.

Checks cover the data, equations, all ten worked labs, all ten practice solutions, 32 notebooks, the 28 short-lesson choices, the 29 new links to readings and matching slides, and layouts at phone and projector widths. Blank practice cells contain placeholders. A successful run still leaves the questions for the student.

The slides were checked on screen and in a simulated print layout. The worksheets were checked as rendered A4 pages. Physical printing, classroom learning outcomes and the display in each version of Jupyter or Colab remain untested.
