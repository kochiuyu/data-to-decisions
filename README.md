# Data to decisions

A public, reproducible business statistics course organized around general concepts and methods. Each of ten lectures follows a short business motivation with theory, a worked retail application, and a synthesis of what transfers to other problems. The shared case asks how to reduce stockouts profitably.

## This edition

One documented synthetic world contains 150 stores, 32 weeks, and a fixed monitoring basket of 140 product-days per store-week. Three disjoint cohorts supply a randomized pilot, voluntary adoption, and a later selected rollout. All lesson results share a data fingerprint. The earlier private course remains a separate edition.

The [course map](dist/index.html#learning-map) groups ten lessons around measurement, prediction, causal effects and the cost of acting. [Start here](START-HERE.md) gives the learner and classroom routes. Each main lesson contains a decision brief, the relevant rows, a worked calculation, interpretation, an action, and an entry in the cumulative management memo. Technical continuations use the same variables and calculation. Former `lesson-N-guide.html` URLs serve the same complete lesson with a canonical main URL.

The current build uses `scripts/retail_case.py` for the data and analyses, `retail_content.py` for the running narrative, `curriculum_content.py` for the restored teaching blocks, `curriculum_worked.py` for their executable continuations, `retail_pages.py` for orientation and synthesis, and `build_retail_course.py` for rendering and labs. `curriculum_map.py` maps the substantive topics across all 1,096 slides in the ten supplied original decks. Each appendix publishes its coverage map. The previous edition's builders are no longer invoked by `build_all.py`.

`theory_content.py` supplies the general definitions, notation, assumptions, formulas, and interpretation. `lecture_structure.py` places that material before the application and consolidates the general exposition previously interleaved with case results. All worked results, exercises, and technical continuations remain part of the same course. Release checks verify that theory precedes application in every lecture.

## One website for reading and teaching

Each lesson opens with a short explanation and a worked example. Learners can reveal hints before checking their work, then use the case evidence to make a decision. **Show full lesson** expands both the method and the retail analysis. The slide menu and existing section links still reach the complete material. When storage is available, the homepage uses a saved lesson number and section ID to offer a return link. Classroom mode is a separate session setting. The short readings come from `content/short-lessons.json` and `scripts/short_lessons.py`. Check the interactive text in `static/experiment.js` for Lessons 1, 3 and 10 and `static/activities.js` for the rest. Shared diagrams use `static/visual.js`. Full lesson examples and exercises use `scripts/self_study.py`.

Choose **View as slides** on a main lesson or technical continuation. Slides use short teaching points, charts, tables, equations, and worked code. **Notes** supplies full paragraph explanations drawn from the reading content. Notes are visible on the same screen, not a private presenter window.

Each teaching block pairs its audience cues with its explanation. `presentation_content.py` supplies concise cues for the narrative sections; the build embeds them beside the original prose in HTML templates. The browser reads both from the same lesson page, so there is no separate deck to maintain. Reading paragraphs remain available in full, including the detailed reasoning behind answer reveals. New narrative sections should have an explicit outline; prose is not automatically chopped into slide bullets.

Arrow keys, Page Up/Down, Home/End, the slide menu, and Previous/Next navigate the presentation. Escape exits. **Read this section** returns to the matching reading location. **Full screen** requests the browser's full-screen mode. **Print slides** opens a landscape print layout. A URL such as `lesson-1.html?present=1&slide=6` opens a specific slide. Presentation behavior and styling live in `static/presentation.js` and `static/presentation.css`; the build copies them into the public assets.

Original datasets and repeated code/output screenshots are replaced by worked retail examples. Core concepts, calculations, discussion exercises, and technical continuations are retained and expanded. Historical quotations and unsupported time-allocation slogans are omitted rather than presented as evidence.

Slide titles state the takeaway or the decision question, so the slide menu reads as the lesson's argument. `slide_headlines.py` authors the sequence for each lesson section; `slide_titles.py` embeds it in that same HTML and checks it against the actual visual frames. Give table and code continuations their own specific titles. Preserve discussion and known-answer questions until their reveals. The build rejects missing, duplicate, overlong, or misaligned titles.

## Student navigation

The course map links directly to the ten lessons and their three assignments. Each lesson opens in reading view. In the full lesson a persistent strip links to reading, the worked example, practice, self-check and the decision. Jumping to Check reveals the exercise solution. Scrolling past it leaves it closed. The homepage includes direct links to all ten topics. The last slide offers the same practice and onward routes. Legacy guide URLs still provide the full reading page.

Edit course links and the full lesson multiple-choice checks in `scripts/student_route.py`. For notebook tasks, compare `scripts/course_practice.py` with `scripts/practice_notebooks.py`. Keep each solution paired with its own scenario. Each question includes a worked answer that opens without JavaScript. Feedback is local to the page. No student answer is sent or saved by the course. Course materials and notebook setup are on the resources page. After Lessons 3 and 6 the primary link opens the corresponding brief. After Lesson 10 it opens the capstone before the worked recommendation.

## Reproduce

The pinned libraries require at least Python 3.11. Python 3.12 is the tested environment for this review. To run a single example, follow the [lab instructions](dist/resources.html#reproduce). To rebuild the site, activate a virtual environment in the source folder and run these commands from the folder containing `requirements.txt`.

```
python -m pip install -r requirements.txt
python scripts/build_all.py
python scripts/check_public_release.py --execute
```

After installation, the build command creates all pages, shared CSV releases, standalone Python labs, executed notebook output, and JSON results. The release check verifies cohort and timeline boundaries, numerical identities, data consistency, links, notebook/script agreement, and independent reruns of all ten labs. Small floating-point differences are compared at a stated tolerance.

The worked reference notebooks separate the existing calculation into annotated, executed stages. Each lesson also has an independent student practice notebook and a separate executed solution notebook. Tasks follow explain, reconstruct, diagnose, and transfer; the case orientation supplies three cumulative checkpoints, and the synthesis supplies a capstone rubric. Each standalone lab includes the same generator, requires no network access, and verifies its worked result against the shared analysis. An early storyboard prototype can be built with `python scripts/build_retail_course.py --pilot` for Lessons 1, 6, and 9.

`course_bridges.py` adds the compact probability foundation, prerequisite links, completed operating and matching workflows, and labelled failure scenarios. `course_practice.py` owns their reproducible calculations and assessment prompts; `practice_notebooks.py` builds the student and solution artifacts. `course_assessment.py` owns the cumulative assignments. The new scenarios leave the original shared case and its published estimates intact. The additional forecast queue comparison is explicitly retrospective and must not be used to reselect on the held-out period.

The deployed site is the prebuilt dist/ directory and needs no application server. Reading, navigation, and worked solutions remain usable without JavaScript; presentation mode is a progressive enhancement. Every quantitative chart includes a text alternative or a corresponding table.

Slide titles state takeaways and form a clickable titles-only outline on each lesson and appendix. `content/skim-titles.json` records reviewed replacements against the previous title and slide identity; the build rejects drift. `content/math-expressions.json` contains explicit TeX transcriptions of display equations. `math_render.py` converts these to native MathML during the build, so equations work offline without a CDN or runtime typesetting script. Long expressions scroll within their own block on narrow screens. `check_math_titles.py` checks outline-to-slide links, equation structure and preservation of numerical values. Author a transcription whenever adding a new calculation block; an unknown formula fails the build.

## Publication

The GitHub Actions workflow rebuilds from source, independently reruns all ten labs, and deploys `dist/` to GitHub Pages. See PUBLISHING.md for verification steps.

## Provenance and reuse

The generated case data are original synthetic teaching examples; no third-party dataset license is needed to obtain their source observations because no third-party observations are included. This does not establish realism or empirical validity. See DATA-NOTICE.md.

Public repository visibility is not itself an open-source license. No separate reuse license for the course prose or code has been selected here. External reading links and installed software retain their own terms; their source and data are not bundled.
