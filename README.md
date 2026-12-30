# Programming for Data Science — Interactive Tutorial

**University of Petra · Faculty of Information Technology · 606315**

A browser-based tutorial: the lesson on the left, a live Python editor on the right. Python runs *inside the
browser* (via [Pyodide](https://pyodide.org)), so students need nothing but a link — no installation, no account.

**Live site:** https://zmomani.github.io/pds-tutorial/

## Lessons

| # | Week | Lesson | Exercises |
|---|---|---|---|
| 01 | 1 | Advanced Python I — modules, comprehensions, generators, lambdas | 8 |
| 02 | 2 | Advanced Python II — decorators, errors, type hints, context managers | 5 |
| 03 | 3 | NumPy — arrays, slicing and views, ufuncs, aggregations, broadcasting, masks, fancy indexing, sorting, random numbers, linear algebra | 7 |
| 04 | 4 | Pandas I — Series and DataFrames, basic functions, statistics, iteration, sorting, loc/iloc, cov/corr/rank, text columns, missing data | 7 |
| 05 | 5 | Pandas II — groupby, filtering, merge, concat, dates and Timedelta, categoricals, plotting, IO tools, pivot tables, Stage 1 EDA | 8 |
| 06 | 6 | Multithreading and Parallelism — threads vs processes, the GIL, `Process` and `Queue`, pools, `concurrent.futures`, `Lock`, parallel CSV loading (examples run in Colab) | 3 + 6 Colab challenges |
| 07 | 7 | Working with JSON Files — syntax and types, `dumps`/`dump`/`loads`/`load`, nested data, files and errors, `to_json` and `orient`, `read_json`, `json_normalize`, APIs, validation, self-check quiz | 7 |
| 09 | 9 | Web Scraping and Web Crawling — scraping vs crawling, HTTP, `requests`, GET and POST, JSON APIs, PyQuery and CSS selectors, Beautiful Soup, Scrapy; runs on a practice web server (`practice/practice_server.py`), with step-through animations | 6 |
| 13 | 13 | Scikit-learn — preprocessing, pipelines, evaluation | 3 |

Weeks 10–12 (Django) need a real terminal and network access, so they live in the
[Codespaces repository](https://github.com/zmomani/pds-606315) instead.

**Lesson 06 and Colab.** A browser cannot start threads or processes, so lesson 06's concurrent examples are marked
`python colab` and open as Google Colab notebooks; its helper file is `colab/06-parallelism/setup/workers.py`. The same
material also exists as Codespaces notebooks: [week06-parallelism](https://github.com/zmomani/pds-606315/tree/main/week06-parallelism).

**Textbook-based lesson.** Lesson 03 follows the order of Chapter 2 of the course textbook
(Jake VanderPlas, *Python Data Science Handbook*, 2nd ed., O'Reilly). The explanations, examples and diagrams are
written for this course; each section links to the matching section of the textbook's free online edition.

**Slide-based lessons.** Lessons 04 and 05 follow the Pandas lecture slides section by section (sections 1–13 and
14–23), using the slides' examples with added explanation, diagrams and exercises. Short boxes marked
**Beyond the slides** add syllabus topics the slides do not cover (for example pivot tables), each with a link. Lesson 07 follows the JSON slide deck in the same way; its five practice slides are exercises or challenges,
and the deck's self-assessment quiz closes the lesson. Its two live-API examples open in Colab.

**🟢 Green light.** In lessons 01 and 02, a green light next to a heading marks material that follows the lecture
slides (their examples are the slides' own, with added explanation).

## How a lesson works

* Every example has a **▶ Try it** button that loads it into the editor and runs it. Students are meant to edit and re-run (`Ctrl+Enter`).
  A **Copy** button next to it copies the code.
* Code that cannot run in a browser (threads, processes) is shown with **Open in Colab** and **Copy** buttons instead:
  Colab opens the example as a ready-made notebook (see *Colab snippets* below).
* **Exercises** open a starter in the editor; **✓ Check** runs hidden tests and shows ✓ or the failing assertion.
  Passed exercises are remembered in the browser (`localStorage`) and shown on the home page.
* A DataFrame that is the last expression of a run is shown as a table; Matplotlib figures appear as images.
* Datasets in `data/` are mounted into the in-browser file system, so `pd.read_csv("data/students.csv")` works as it would locally.

## Writing a lesson

Lessons are plain Markdown in `lessons/`, registered in `lessons/manifest.json`.

````markdown
```python run
print("a runnable example — gets a Try-it button")
```

:::exercise id=ex1 title="Short title"
Description of the task (Markdown).

```python
def solve(x):
    ...          # starter code shown to the student
```

```python check
assert solve(2) == 4, "message shown when this fails"
```
:::
````

A mini challenge is a question with a hidden answer; everything after the `---` line is shown only when the
student presses *Show answer*:

````markdown
:::challenge title="Predict the result shape"
The question (Markdown, may contain runnable examples).
---
The answer.
:::
````

**Colab snippets.** Pyodide cannot start threads or processes. A block marked `colab` gets **Open in Colab** and
**Copy** buttons instead of *Try it*:

````markdown
```python colab
from concurrent.futures import ThreadPoolExecutor
...
```
````

Snippets are numbered 1, 2, 3, … in document order, counting every `colab` block of the lesson (also those inside
challenges and exercise descriptions). Snippet *n* opens `colab/<lesson-id>/<nn>.ipynb` from this repository
(`nn` = two digits) through `https://colab.research.google.com/github/zmomani/pds-tutorial/blob/main/colab/<lesson-id>/<nn>.ipynb`.
Each notebook is generated, never edited by hand:

1. a title cell (lesson title, the section heading above the snippet, a link to the lesson page);
2. the lesson's setup cells, from its manifest entry:
   `"colab_setup": {"files": ["workers.py"], "data": ["students.csv"]}`.
   Each file in `files` is copied from `colab/<lesson-id>/setup/` into the notebook as a `%%writefile` cell, so it
   ends up next to the notebook (plain file names only). The files in `data` are downloaded from this repository's
   `data/` folder into `data/`, so paths such as `data/students.csv` are the same as on the site;
3. the snippet itself.

A snippet that is an exercise (a starter with `...` and checks that fail until it is completed) is marked
`starter` and given an id: ```` ```python colab starter id=lock-queue ````. Its page label and notebook say it is an
exercise, and the tests require it to fail as given and to pass with the reference solution
`SOLUTIONS["<lesson-id>/lock-queue"]` in `tests/solutions.py` (the complete cell, checks included).

After adding or changing a `colab` block, a setup file or a `colab_setup` entry, regenerate and commit the notebooks:

```bash
python tools/build_colab.py
```

The site finds the snippets with `colab.js` and the generator with `tools/build_colab.py`; both scan the Markdown
the same way, and the tests check that they agree.

**Helper notes.** In a lesson whose manifest entry has `"notes": true`, words in lesson code that are listed in
`lessons/glossary.json` get a dotted underline and show a short note on hover, keyboard focus or tap. The notes
describe NumPy and Pandas meanings, so check the wording before switching them on for a lesson on another topic. A key that starts with `.` applies only to a method or attribute
(`.sum` matches `scores.sum()` but not `sum(x)`). Edit that one file to change or add notes.

**Figures** are SVG files in `figures/`, drawn by `figures/make_figures.py`, and are included with the usual
`![alt text](figures/name.svg)`.

Manifest fields: `packages` (Pyodide packages to load, e.g. `numpy`, `pandas`, `matplotlib`, `scikit-learn`),
`data` (files from `data/` to mount), `exercises` (ids, for the progress counter), `notes` (`true` to show helper notes),
`colab_setup` (files and data for the lesson's Colab notebooks, see above).

## Testing

`tests/run_lessons.py` executes every example in CPython and verifies each exercise twice: the untouched
starter must **fail** its check (otherwise the check is vacuous) and the reference solution in
`tests/solutions.py` must **pass**. It then runs `tests/run_colab.py`, which checks the Colab snippets:

* `colab/` must equal a fresh `python tools/build_colab.py` (no stale or missing notebooks);
* the site's numbering (`colab.js`, run with Node.js) must match the generator's, for every lesson and for
  `tests/fixtures/colab-fixture.md`, which collects the tricky cases;
* every notebook is executed with nbclient on a `python3` kernel (120 s per cell) in a new empty folder, which
  proves that its setup cells are enough. `starter` snippets must fail as given and pass with their solution.

The data cells normally download from GitHub; the tests set `PDS_COLAB_DATA_DIR=data` so that they copy the local
`data/` folder instead (set `PDS_COLAB_DOWNLOAD=1` to test the real download). The GitHub Actions workflow runs all
of this on Python 3.12, the version Colab uses, before every deployment.

```bash
pip install -r requirements.txt
python tests/run_lessons.py
```

To preview locally: `python -m http.server 8000` in the repository root, then open http://localhost:8000.

## Stack

Static HTML/CSS/JS, no build step. CodeMirror 5, marked and highlight.js are vendored in `vendor/`
(licences listed there); Pyodide 0.26 is loaded from the jsDelivr CDN at runtime (~10 MB on first visit, cached afterwards).
Deployed to GitHub Pages by `.github/workflows/deploy.yml`.

## Limits

* Code runs on the page's main thread; an infinite loop freezes the tab (reload to recover).
* `input()` is disabled; cross-site HTTP requests are blocked by the browser, so APIs are simulated in the JSON lesson.
* The first run of a NumPy/Pandas/Scikit-learn lesson downloads those packages (10–20 MB) once.

---

*Course materials © University of Petra. Instructor: Dr. Zaid G. Momani.*
