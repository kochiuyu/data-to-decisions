# Data to decisions | Study and teaching guide

[Open the live course](https://kochiuyu.github.io/data-to-decisions/) or [download the course for offline use](https://github.com/kochiuyu/data-to-decisions/archive/refs/heads/main.zip).

For offline use, extract the archive and open [the course map](dist/index.html) in a browser. Keep the assets folder with the pages. Open [the portable guide](visual-guide.html) if you want the ten short cases, pictures, code explanations and downloads in one file. Both work offline. Use a browser with JavaScript enabled for the controls.

For a short first session, try [four store reports in the portable guide](visual-guide.html#0/four-rows). Predict which rows the 10% rule will keep. Compare your answer with the four True or False values, then check the store ID and week. Later, [try the same reasoning with 400 reports](visual-guide.html#9/python-try) and decide which records belong together.

If a preview blocks downloads, open the saved HTML file in a browser. The ZIP also contains each notebook and the reference sheet in `dist/assets/`.

## Choose an entry point

| If this sounds familiar | Start here | Stop when you can… |
|---|---|---|
| “I remember percentages, but the units are slippery.” | [Lesson 1](dist/lesson-1.html) | Explain how the same shortage count can give two different rates. |
| “I know the idea but the code is unfamiliar.” | [Four reports](dist/python-bridge.html#four-rows) and the [two-page reference](dist/assets/python-by-hand.pdf) | Identify the rows that survive a filter and say what one row represents after grouping. |
| “I need to refresh some maths.” | [Rows, columns and weights](dist/python-bridge.html#array-steps) | Predict the shape of a result and check one entry by hand. |
| “I want to tackle the harder material.” | [Matching](dist/lesson-9-appendix.html#python-split-3) or the [rollout](dist/lesson-10-appendix.html#python-try) | Say which stores support the estimate and what assumption could change the decision. |

### A short study session

1. **Predict.** Choose a lesson and read its opening question. Make a guess before using the control. Say what you expect to change and what should stay fixed.
2. **Read the picture.** Point to one store, one group or one time period. Find the unit. Work out one value and compare it with the figure. Use **Enlarge** on a small screen. A short question and an answer sit below the graphic.
3. **Explain.** Try **Your turn** without a hint. State a recommendation and name the evidence that could change it. If you are short on time, write down the lesson, the result and the first step you still want to understand.
4. **Go deeper when ready.** Choose **Show full lesson** for the theory and derivations. Open a refresher only where you need it. Choose **Python guide** for the calculation. The first exercise can be completed without running Python.

### From the screen to a notebook

Open the [starter notebook](dist/assets/python-warmup.ipynb) in Jupyter for two short activities. **Shift + Enter** runs a selected cell. Start at the top of either activity. A cell that defines a name can succeed without printing anything.

- The website displays saved calculations. Use a notebook to type your own variations. The [symbol examples](dist/python-bridge.html#python-symbols) each run in a new notebook with the relevant library installed. Change one line and predict the result again.
- For a full lab, open the worked notebook from [Data & labs](dist/resources.html#labs). Run the folded setup first, then work down the cells in order. Earlier steps define objects that later steps use. After restarting, rerun them. See [Notebook help](dist/resources.html#notebooks) for instructions.
- At a difficult line, compare the numbered code with **Read the Python line by line**. Look for the input, the operation, the output and the unit. Try the short print check in a new cell. [Read an error message](dist/python-bridge.html#python-errors) if you get stuck.
- For a fresh problem, save your own copy of the practice notebook. Replace the unfinished parts and explain your decisions. Open the separate practice solutions after your attempt. Different scenarios can have different correct figures.
- For practice without software, choose **Practise on the page**. Give a reason for each answer before checking it. Browser storage may remember a reading location. Keep your work and answers separately.

## What to carry forward

- After Lesson 3, write the [measurement and audit memo](dist/study-guide.html#assignment-3). Keep the chain’s first eight weeks separate from the week 16 audit.
- After Lesson 6, write the [weekly review plan](dist/study-guide.html#assignment-6). Keep five places per week for each forecast. What could a visit achieve? What would a separate test have to show?
- After Lesson 10, write an [expansion decision](dist/synthesis.html#capstone) before opening the worked answer. Compare the likely savings with the cost of acting. Check the interval as well as its centre.

## Teaching from the same pages

Select **Classroom mode** to let the group predict before the answer appears. Give students a moment to identify the unit and explain their prediction to a neighbour. Then change one setting and ask someone to trace the difference back to a specific row or number.

**View as slides** opens the presentation. **Notes** appears on the shared display and can reveal an answer. Use **Read this section** to pause for a detailed calculation. The reading, hints and notebook explanations are available separately, so each technical detour is optional.

For a first class, try these three prompts.

1. In [Lesson 3](dist/lesson-3.html), ask which part of an interval should shrink if the sample grows and the spread stays fixed.
2. In [Lesson 6](dist/lesson-6-appendix.html#python-try), change five places to ten. Ask why a larger total can go with a lower rate among the selected stores.
3. In [Lesson 9](dist/lesson-9-appendix.html#python-split-1), have students predict the row count before the computer counts it. Ask what information is lost when 400 weekly rows become just two group averages.

All case records are simulated. The numerical checks establish what these examples calculate. A real business decision needs evidence about that business.
