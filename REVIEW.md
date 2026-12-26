# Data to decisions | Visual explanations and Python

27 December 2026 · [Open the online course](https://kochiuyu.github.io/data-to-decisions/)

Open the [whole course](dist/index.html) for the readings, presentations, assignments and labs. Use [the portable guide](visual-guide.html) for a quick tour in one offline file. [Start here](START-HERE.md) suggests routes for independent study and teaching.

## Try one difficult line

[Lesson 9](dist/lesson-9-appendix.html#python-split-1) asks which stores make fair comparisons. Before reading the code, count the decisions. Fifty stores each supply eight weeks of reports. There are 400 reports and only 50 decisions to adopt or decline alerts.

In the portable guide, choose **09 · Matching stores** and then **Python**. Try [the four operations](visual-guide.html#9/python-split-1) one at a time. Pause at the first output. What does each of the numbers 400, 50 and 8 count? You can work through the example using the saved outputs, even without installing Python.

1. **Read the figure.** Store S051 recorded 142 stockout product-days across 1,120 checks. Its eight weekly rates have the same denominator, so their unrounded mean is also 12.68% after rounding.
2. **Follow one operation at a time.** Watch Python form groups, select the rate column, calculate a mean and put the identifying columns back into an ordinary table.
3. **Change the grouping.** [Use the three settings](dist/lesson-9-appendix.html#python-try) to produce two status averages, 50 store rows or 400 weekly rows. Only the middle result gives one row for each adoption decision.
4. **Follow the harder step.** [Start with two adopters and three possible matches](dist/python-bridge.html#symbol-9). Changing the order can change a tie. Then [build the full distance table](dist/lesson-9-appendix.html#python-split-3) for 26 adopters and 24 possible comparisons. A close match on observed characteristics still leaves open the possibility of unmeasured differences.

## What changed across the course

Each short case now gives students a picture to study before making a choice. The main lessons use two new diagrams apiece and each Python guide includes a graphic based on the case. The 55 existing lecture charts have guided readings and an enlarge option. Forty optional refreshers help readers recover the specific idea they need.

| Lesson | What to look for in the figure | What to try in the code |
|---|---|---|
| [1 · Measurement](dist/lesson-1.html) | Keep the number of checks alongside the count of shortages. | [Flag a missing or negative count](dist/python-bridge.html#symbol-1) and explain why zero is valid. |
| [2 · Probability](dist/lesson-2.html) | Follow the branch that defines the denominator. | [Count stores above a limit](dist/python-bridge.html#symbol-2) and test what happens at equality. |
| [3 · Sampling](dist/lesson-3.html) | Compare interval widths and trace a paired audit difference. | [Resample three rates](dist/python-bridge.html#symbol-3) and find one mean per sample. |
| [4 · Regression](dist/lesson-4.html) | Read the vertical gap between a point and the fitted line. | [Multiply a row by the coefficients](dist/python-bridge.html#symbol-4) and recover a prediction. |
| [5 · Interactions](dist/lesson-5.html) | Compare changes along two fitted lines. | [Include the covariance](dist/python-bridge.html#symbol-5) when combining two estimated coefficients. |
| [6 · Forecasting](dist/lesson-6.html) | Count review places and identify when information became available. | [Grow the list](dist/lesson-6-appendix.html#python-try) from five to ten stores. A larger total can coincide with a lower rate. |
| [7 · Experiments](dist/lesson-7.html) | Follow everyone who received an offer, including those who declined. | [Reverse the group mask](dist/python-bridge.html#symbol-7) and explain which direction means improvement. |
| [8 · Causal diagrams](dist/lesson-8.html) | Trace a common cause and then a consequence of adoption. | [Follow arrows backwards](dist/python-bridge.html#symbol-8) and decide whether a variable belongs in the adjustment. |
| [9 · Matching](dist/lesson-9.html) | Count distinct stores as well as repeated matches. | [Change the grouping keys](dist/lesson-9-appendix.html#python-try) and explain what each row represents. |
| [10 · Changes over time](dist/lesson-10.html) | Carry the comparison trend forward to estimate an unobserved outcome. | [Allow for extra staffing](dist/lesson-10-appendix.html#python-try). At 2.5 points, the estimated net saving becomes a loss of 2.48 currency units per adopter-week. |

## Python and classroom use

- Start with [four reports](dist/python-bridge.html#four-rows) or [rows and columns](dist/python-bridge.html#array-steps). Both activities are in the [starter notebook](dist/assets/python-warmup.ipynb). Keep the [two-sided reference sheet](dist/assets/python-by-hand.pdf) beside the code.
- All 72 worked stages include line explanations, an output check and guidance on interpretation. Eleven particularly dense expressions expand into 45 smaller operations. Ten short worked syntax examples each include a visual trace and a one-line variation.
- Across the course, 1,023 notes explain a line or a group of closely related lines. You can read them where you need them. For example, a direct link to the [matching calculation](visual-guide.html#9/python-split-3) shows the original expression above its five smaller steps.
- The ten practice notebooks give help with the starting code. The ten separate solutions explain 38 calculations. The worked notebooks retain the original setup and add optional notes about what its functions do. All 31 notebooks are available in the archive.
- Check the [study timeline](dist/study-guide.html#timeline) before comparing cohorts. The [final cost exercise](dist/synthesis.html#budget-intervals) compares three prices and shows which plausible savings would cover each price.
- The 20 presentations still have **749 slides**. The ten lectures have 487 and the ten technical continuations have 262. Extra detail sits in the readings, expandable checks, notebooks and on-screen teaching notes. The 208 displayed equation blocks remain in the course.

## Correction in Lesson 3

Store S095 had 17 audited and 10 system-recorded shortage product-days in 140 checks. The gap is exactly 5 percentage points. The computer represented it as slightly below 5 and the original chart put it in the preceding bar. Both the reading and the lab now stabilise the value at the bin boundary before counting. The two adjacent counts are 2 and 2. The rule applies only to the histogram. All 30 pairs, six data files and saved statistical results are unchanged.

## Why a hand match can differ in Lesson 9

At [step 3](dist/lesson-9-appendix.html#python-3), S069 starts with 141 stockout product-days out of 1,120. S059 has 145 and S075 has 137. Both comparison stores match on location and delivery time. Count the gaps and they tie, four product-days either way.

Python compares stored percentages. A tiny rounding difference puts S075 first and the 26 pairs average a 2.89835 point reduction. If you recognise the tie in whole counts and choose the lower store ID, S059 replaces S075. That changes one comparison by 10 product-days. The average rises by 100 × 10 ÷ (1,120 × 26) ≈ 0.03434 points to 2.93269. Either way the rounded answer is about three points. Choose the tie rule before consulting outcomes. This example concerns the distance on three starting characteristics. The later propensity score exercise specifies its own rule.

## Checks and limits

The package includes the build scripts, course sources and ready-to-read site. See [Reproduce](README.md#reproduce) for the commands. The site displays prepared outputs. New Python entered by a learner runs in a notebook. All examples use simulated data.

The course was rebuilt from the source in an empty folder. The checks cover 35 web pages, all 749 slides, 208 equation blocks, the 28 short-lesson choices and all 30 variations in the Python experiments. The checks also compare the diagrams with their source figures.

All 31 notebooks ran with a fresh Python session for each file. The worked results were compared with the course answers. Unfinished practice cells can run with placeholders. Students still need to supply the calculations and interpret their answers.

Browser checks covered phone, tablet and desktop widths. The portable guide also worked in two isolated previews with external requests and storage disabled. Its links give access to 31 notebooks, the store table, the Python requirements and the reference sheet. The notebook HTML exports preserved the examples’ punctuation, blank lines and indentation. Individual Jupyter and Colab interfaces can display folded sections differently.

This edition has not been tested with students or on a physical printer.
