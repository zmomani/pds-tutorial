# Pandas I — Series, DataFrames, Selection and Cleaning

<p class="lesson-intro">Week 4 · Programming for Data Science (606315)</p>

Last week's arrays are fast, but they have no names. A real dataset arrives with **labels**: column headings, student names, dates. Ask "what is Rama's GPA?" of a NumPy array and you must remember that Rama is row 0 and GPA is column 4. Pandas attaches the labels to the data, so you can simply ask for `df.loc[0, "GPA"]` or for every row where `Major == "CIS"`. This week covers the two Pandas objects, how to inspect, summarise, sort and select from them, and how to clean text and missing values.

> **About this lesson.** It follows sections 1 to 13 of the Pandas lecture slides, in the same order: introduction, data structures, Series, DataFrames, descriptive statistics, iteration, sorting, indexing and selecting, statistical functions, text data and missing data. The examples are the slides' own, with explanation, diagrams and practice added. Boxes marked **Side note** correct a slide whose claim or code is out of date for current Pandas, and boxes marked **Beyond the slides** add a short extra the slides do not cover; both end with a link for further reading. Sections 14 to 23 of the slides are next week's lesson.
>
> **Helper notes.** Words in the code with a dotted underline have a short note. Hover over one (or tap it) to read what it does. A table that is the **last line** of an example is shown as a formatted table in the Output panel.

## 1 · Introduction to Pandas

### 1.1 · What Pandas is

**Pandas** is an open-source Python library of fast, easy-to-use data structures and data-analysis tools. Its name comes from *panel data*, a term from statistics for tables observed over time. Wes McKinney started it in 2008, and it is now the most widely used library for working with tables in Python. It is built **on top of NumPy**: numeric columns are stored as NumPy arrays with labels attached, so last week's ideas (vectorised operations, masks, `dtype`) all carry over.

```python run
import pandas as pd

print("Pandas version:", pd.__version__)

df = pd.read_csv("data/data.csv")   # read a CSV file into a DataFrame
print(df.head())                    # the first 5 rows
print(df.describe())                # summary statistics of the numeric columns
```

As with `np`, always import Pandas as `pd`. On your own computer you install it once with `pip install pandas`; in this browser tutorial it is already loaded.

### 1.2 · What it can do

Pandas gives you fast DataFrames with default or custom row labels; it reads and writes CSV, Excel, JSON, SQL, Parquet and more; it detects, fills and drops missing values; and it reshapes, groups (split-apply-combine) and merges tables. Each of these is a section of this lesson or the next.

### 1.3 · Pandas, Excel and SQL

| Feature | Pandas | Excel | SQL |
|---|---|---|---|
| Data size | millions of rows | about 1 million rows at most | billions and more |
| Automation | full Python scripting | limited (VBA macros) | stored procedures |
| Visualisation | Matplotlib, Seaborn, Plotly | built-in charts | external tools needed |
| Data cleaning | excellent (`fillna`, `dropna`, `replace`) | manual, tedious | limited |
| Learning curve | moderate (Python required) | easy (point and click) | moderate (SQL syntax) |
| Reproducibility | full: code can be re-run and version-controlled | poor: manual steps | good: saved queries |
| Integration | seamless with ML and AI libraries | limited | database-specific |

Pandas combines SQL-like querying with Excel-like flexibility, inside Python. For very large data, of a hundred million rows and more, tools such as Polars, Dask or Spark are a better fit.

**Read more:** [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html)

## 2 · Data structures

Pandas has two main objects. Think of a **Series** as one labelled column and a **DataFrame** as a whole table.

| Structure | Dimensions | Description | Mutability |
|---|---|---|---|
| `Series` | 1-D | labelled array of one type | values can change; length treated as fixed |
| `DataFrame` | 2-D | labelled table; each column may have its own type | values and size can change |
| `Panel` (removed) | 3-D | container of DataFrames | — |

![A small table with its parts labelled: the index down the left, the column names along the top, and the values in the middle. One column is highlighted as a Series.](figures/dataframe.svg)

<p class="caption">Every DataFrame has an index (row labels), columns (column labels) and values. Any single column is a Series, and all the columns share the same index.</p>

A **Series** holds values of one type, such as integers, floats, strings or Python objects, and has an **index**: one label per value. A **DataFrame** has a row index **and** column labels, and each column can have a different type. It is by far the most-used Pandas object.

> **Side note: `Panel`.** The slide says `Panel` was deprecated in Pandas 0.25. In fact it was deprecated in Pandas 0.20 (2017) and removed in 0.25 (2019), so current Pandas has no `Panel` at all. For data with more than two "directions", use a DataFrame with a hierarchical index (`MultiIndex`), or the `xarray` library. Read more: [What's new in 0.25.0](https://pandas.pydata.org/docs/whatsnew/v0.25.0.html).

## 3 · Series: creation and operations

### 3.1 · Four ways to create a Series

The constructor is `pd.Series(data, index, dtype, copy)`. Only `data` is required.

```python run
import pandas as pd
import numpy as np

s1 = pd.Series([10, 20, 30, 40])                     # from a list
print(s1)

data = np.array(['a', 'b', 'c', 'd'])
s2 = pd.Series(data, index=[10, 20, 30, 40])         # from a NumPy array, with a custom index
print(s2)

d = {'A': 10.0, 'B': 20.0, 'C': 30.0}
s3 = pd.Series(d)                                    # from a dictionary: keys become the index
print(s3)

s4 = pd.Series(10, index=[1, 2, 3, 4, 5])            # from a scalar: repeated for each label
print(s4)
```

Without an `index`, Pandas numbers the rows 0, 1, 2, …, *n* − 1 (a `RangeIndex`). From a dictionary, the keys become the labels. Index labels should be unique and hashable, and when you give both data and an index they must have the same length.

### 3.2 · Accessing data: by position, by label, by slice

```python run
import pandas as pd

s = pd.Series(['a', 'b', 'c', 'd'])
print(s[0])          # by position (here the labels ARE 0, 1, 2, 3)
print(s[0:2])        # the first two
print(s[-2:])        # the last two
print(s.iloc[-1])    # the last one: s[-1] would raise KeyError

s2 = pd.Series([10, 20, 30, 40], index=['a', 'b', 'c', 'd'])
print(s2['b'])           # by label
print(s2[['b', 'd']])    # several labels: a list inside the brackets
print(s2['b':'d'])       # a LABEL slice includes its end: b, c and d
```

> **Look out: two kinds of slice.** A **position** slice excludes its end, as everywhere in Python: `s[0:2]` gives positions 0 and 1. A **label** slice includes both ends: `s2['b':'d']` gives b, c **and** d.

> **Look out: plain brackets with a number.** On a Series whose labels are text, `s2[0]` used to mean "position 0". That behaviour was deprecated in Pandas 2 and removed in Pandas 3, where it raises `KeyError`. Write `s2.iloc[0]` for a position and `s2.loc['a']` for a label; Section 10 explains both. In the same way, `s[-1]` raises `KeyError` even on the default index, because there is no **label** −1; the last element is `s.iloc[-1]`.

### 3.3 · Vectorised operations

Everything you learned about NumPy ufuncs works on a Series, and the labels are kept.

```python run
import pandas as pd
import numpy as np

s3 = pd.Series([1, 2, 3, 4, 5])
print(s3 * 2)                  # every element
print(s3 + 10)
print(np.sqrt(s3).round(3))    # a NumPy function, applied element-wise
```

:::challenge title="Label or position?"
When the labels are themselves integers, "the element 1" becomes ambiguous. What does each line print? Decide first, then run the code.

```python run
import pandas as pd

s = pd.Series(["a", "b", "c"], index=[1, 2, 3])
print(s[1])
print(s.iloc[1])
print(len(s.loc[1:2]), len(s.iloc[1:2]))
```
---
- `s[1]` is `"a"`: with integer labels, plain brackets look up the **label** 1.
- `s.iloc[1]` is `"b"`: the element at **position** 1, the second one.
- The lengths are `2` and `1`. The label slice `1:2` includes label 2; the position slice `1:2` contains only position 1.

Writing `loc` or `iloc` every time removes the doubt.
:::

**Read more:** [Intro to data structures](https://pandas.pydata.org/docs/user_guide/dsintro.html) (Pandas user guide); [Introducing Pandas Objects](https://jakevdp.github.io/PythonDataScienceHandbook/03.01-introducing-pandas-objects.html) (textbook)

## 4 · Series basic functions

| Attribute / method | What it gives |
|---|---|
| `s.axes` | a list containing the index |
| `s.dtype` | the type of the values |
| `s.empty` | `True` if the Series has no elements |
| `s.ndim` | number of dimensions: always 1 |
| `s.size` | number of elements |
| `s.to_numpy()` | the data as a NumPy array (`s.values` in the slides and older code) |
| `s.head(n)` / `s.tail(n)` | the first / last `n` elements (default 5) |
| `s.describe()` | count, mean, std, min, quartiles, max |
| `s.value_counts()` | how often each distinct value occurs |

```python run
import pandas as pd

s = pd.Series([10, 20, 30, 40, 50], index=['a', 'b', 'c', 'd', 'e'])
print(s.axes)
print(s.dtype, s.ndim, s.size)
print(s.to_numpy())
print(s.head(3))
print(s.tail(2))
print(s.describe())

majors = pd.Series(['CIS', 'SE', 'CIS', 'DS', 'CIS', 'SE'])
print(majors.value_counts())
```

> **Side note: `.values`.** The slides use `s.values` and `df.values` for "the data as a NumPy array". Current Pandas stores text columns in its own `str` type, so `.values` on a text column is no longer always a NumPy array; `.to_numpy()` always is, in every version. Read more: [Intro to data structures](https://pandas.pydata.org/docs/user_guide/dsintro.html).

`describe()` is the quickest statistical overview of a numeric Series. `value_counts()` is its counterpart for categories: it lists each distinct value with its frequency, most frequent first.

## 5 · DataFrames: creation and basic operations

### 5.1 · Creating a DataFrame

The constructor is `pd.DataFrame(data, index, columns, dtype, copy)`. Rows are **observations** (records); columns are **features** (attributes), and each column can have its own type.

```python run
import pandas as pd
import numpy as np

data = [['Rama', 10], ['Ali', 12], ['Hiba', 13]]          # a list of lists: one inner list per row
df = pd.DataFrame(data, columns=['Name', 'Age'])
print(df)

data2 = {'Name': ['Raghad', 'Mohd', 'Mustafa', 'Nirmeen'],  # a dictionary: one list per column
         'Age': [28, 34, 29, 42]}
df2 = pd.DataFrame(data2)
print(df2)

arr = np.array([[10, 20, 30], [40, 50, 60]])               # a NumPy array
df4 = pd.DataFrame(arr, columns=['A', 'B', 'C'], index=['r1', 'r2'])
print(df4)
```

A dictionary of lists is the most common form. The fourth way, a **dictionary of Series**, is the most interesting, because each Series brings its own labels.

```python run
import pandas as pd

d = {'one': pd.Series([1, 2, 3], index=['a', 'b', 'c']),
     'two': pd.Series([1, 2, 3, 4], index=['a', 'b', 'c', 'd'])}
df3 = pd.DataFrame(d)
print(df3)
print(df3.dtypes)
```

The row index of the table is the **union** of the two indexes. Column `one` has no value for label `d`, so Pandas fills the gap with `NaN` ("not a number", the missing-value marker). Because `NaN` is a float, the whole of column `one` becomes `float64`, while `two` stays an integer column.

### 5.2 · Column operations

Columns are selected, added and deleted by **name**.

```python run
import pandas as pd

d = {'one': pd.Series([1, 2, 3], index=['a', 'b', 'c']),
     'two': pd.Series([1, 2, 3, 4], index=['a', 'b', 'c', 'd'])}
df = pd.DataFrame(d)

print(df['one'])                       # select a column: a Series

df['GPA'] = pd.Series([3.5, 3.8, 2.9], index=['a', 'b', 'c'])   # add: matched by label
df['Total'] = df['one'] + df['two']    # compute from existing columns
print(df)

del df['one']                          # delete with del
removed = df.pop('two')                # or with pop, which also returns the column
print(df)
print("popped:", removed.tolist())
```

The new `GPA` column was given as a Series, so its values were placed by **label**, not by position: `d` has no GPA and gets `NaN`. Likewise `Total` is `NaN` for `d`, because `NaN + 4` is `NaN`.

### 5.3 · Row operations

Rows are selected by label with `loc`, by position with `iloc`, or as a slice. They are added with `pd.concat` and removed with `drop`.

```python run
import pandas as pd

df = pd.DataFrame({'a': [1, 3], 'b': [2, 4]}, index=['x', 'y'])
print(df.loc['x'])          # by label: one row, returned as a Series
print(df.iloc[1])           # by position: the second row
print(df[0:1])              # a slice of rows: a DataFrame

df = pd.DataFrame([[1, 2], [3, 4]], columns=['a', 'b'])
df2 = pd.DataFrame([[5, 6], [7, 8]], columns=['a', 'b'])
df = pd.concat([df, df2], ignore_index=True)    # add rows
print(df)

df = df.drop(0)             # drop the row labelled 0
print(df)
df = df.drop([1, 2])        # drop several rows
print(df)
```

> **Side note: `append` and `inplace=True`.** The slide says `df.append()` is deprecated; current Pandas has **removed** it, so it raises `AttributeError`. Use `pd.concat([df, new_rows], ignore_index=True)`. The slide also shows `df.drop([0, 1], inplace=True)`; write `df = df.drop([0, 1])` instead. From Pandas 3.1, `inplace=True` is deprecated for `drop`, `dropna`, `sort_values` and similar methods, and it returns `None`, so `df = df.drop(0, inplace=True)` leaves you with `df = None`. Read more: [What's new in 3.1.0](https://pandas.pydata.org/docs/whatsnew/v3.1.0.html).

:::exercise id=p1 title="Add a total, drop a column"
`marks` has the columns `Quiz`, `Midterm` and `Final`. Complete `add_total(marks)` so that it returns a **new** DataFrame with a column `Total` equal to `Midterm + Final`, and **without** the `Quiz` column. The original table must not change.

```python
import pandas as pd

def add_total(marks):
    out = marks.copy()
    ...
    return out

demo = pd.DataFrame({"Quiz": [8, 6], "Midterm": [25, 18], "Final": [40, 35]},
                    index=["Rama", "Ali"])
print(add_total(demo))
```

```python check
import pandas as pd
m = pd.DataFrame({"Quiz": [8, 6, 9], "Midterm": [25, 18, 28], "Final": [40, 35, 50]}, index=["Rama", "Ali", "Hiba"])
r = add_total(m)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert "Quiz" not in r.columns, "the Quiz column should be removed"
assert "Total" in r.columns, "add a column called Total"
assert r["Total"].tolist() == [65, 53, 78], f"Total should be Midterm + Final, got {r['Total'].tolist()}"
assert list(m.columns) == ["Quiz", "Midterm", "Final"], "do not change the original table"
```
:::

## 6 · DataFrame basic functions

`students1.csv` is a small class list in the format the slides use: name, major, age, year of study, GPA and class rank. These attributes and methods give you a first look at any table.

| Attribute / method | What it gives |
|---|---|
| `df.T` | the transpose: rows and columns swapped |
| `df.axes` | `[row index, column labels]` |
| `df.dtypes` | the type of each column |
| `df.shape` | `(rows, columns)` |
| `df.size` | rows × columns |
| `df.to_numpy()` | all the data as a 2-D NumPy array (`df.values` in the slides) |
| `df.head(n)` / `df.tail(n)` | the first / last `n` rows (default 5) |
| `df.info()` | types, non-missing counts and memory use |
| `df.describe()` | statistics of the numeric columns |
| `df.columns` / `df.index` | the column labels / the row labels |

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

print(df.shape, df.size)
print(df.columns.tolist())
print(df.dtypes)
df.info()
df.head()
```

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

print(df.tail(3))
print(df.head(3).T)             # transposed: handy for wide tables
print(df.to_numpy()[:2])        # the raw NumPy array (first two rows)
print(df.describe().round(2))   # numeric columns only
df.describe(include='all')      # every column, text ones included
```

Read the output of `info()` carefully. `Year` has 14 non-null values out of 16, so two years are missing, and it is a `float64` column even though years are whole numbers: one `NaN` is enough to turn an integer column into floats. The text columns are shown as `object` in Pandas 2 and as `str` in Pandas 3; both mean "text".

For text columns `describe()` reports `count`, `unique` (the number of distinct values), `top` (the most frequent value) and `freq` (how often it occurs).

> **Side note: describing the text columns.** The slide says `df.describe(include=['object'])`. Current Pandas (3.0) stores text in its own `str` type, so that spelling prints a deprecation warning, and `df['Name'].dtype == object` is `False`. Spellings that work in every version: `df.describe(exclude='number')` for all non-numeric columns, `df.select_dtypes(exclude='number')` to pick them, and `pd.api.types.is_string_dtype(df['Name'])` to test one. Read more: [Migration guide for the new string data type](https://pandas.pydata.org/docs/user_guide/migration-3-strings.html).

:::challenge title="Series or DataFrame?"
`df` is the table loaded above. What type is each of these: a Series or a DataFrame?

1. `df["GPA"]`
2. `df[["GPA"]]`
3. `df.loc[0]`
4. `df[0:1]`
---
1. A **Series**. One name in single brackets gives that column.
2. A **DataFrame** with one column. The inner brackets make a *list* of names, and a list always gives a table.
3. A **Series**: one row, with the column names as its index.
4. A **DataFrame** with one row. A slice always gives a table.

Some methods exist only on one of the two types, so it pays to know which one you are holding. `type(x).__name__` tells you.
:::

## 7 · Descriptive statistics

### 7.1 · The summary functions

| Function | Gives | Function | Gives |
|---|---|---|---|
| `count()` | number of non-missing values | `std()` | standard deviation |
| `sum()` | total | `min()` / `max()` | smallest / largest |
| `mean()` | average | `abs()` | absolute value of each element |
| `median()` | middle value | `cumsum()` | running total |
| `mode()` | most frequent value(s) | `cumprod()` | running product |
| `prod()` | product | `value_counts()` | frequency of each distinct value |

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")
nums = df[['Age', 'Year', 'GPA']]

print(nums.sum())                 # per column (axis=0, the default)
print(nums.mean().round(2))
print(nums.std().round(2))
print(nums.median())
print(df['Major'].mode().tolist())
print(df['Age'].value_counts().head(3))
print(df['Age'].cumsum().head(4).tolist())
print("Year count:", df['Year'].count(), "of", len(df))   # missing values are not counted
```

Missing values are **skipped** by every one of these functions (`skipna=True` is the default). That is why `Year` has a mean even though two years are missing, and why its count is 14.

> **Look out.** The slides call `df.sum()` on the whole table. On a table with text columns, Pandas "adds" the text by gluing the strings together, and `df.mean()` raises `TypeError`. Select the numeric columns first, as above, or pass `numeric_only=True`.

### 7.2 · Per column or per row: `axis`

The `axis` argument works exactly as in NumPy. `axis=0` (the default) collapses the rows and gives one value **per column**; `axis=1` collapses the columns and gives one value **per row**.

![A table of scores. With axis 0 the rows are collapsed and there is one result per column. With axis 1 the columns are collapsed and there is one result per row.](figures/axis.svg)

<p class="caption">The rule you met with NumPy: the axis you name is the one that disappears.</p>

```python run
import pandas as pd

marks = pd.DataFrame({"Math": [85, 90, 78, 92],
                      "Science": [88, 76, 95, 89],
                      "English": [90, 85, 88, 91]},
                     index=["Rama", "Ali", "Hiba", "Omar"])

print(marks.mean(axis=0))          # one value per subject
print(marks.mean(axis=1).round(2)) # one value per student
print(marks.sum(axis=1))
```

:::exercise id=p2 title="Average per student"
`marks` has one row per student and one column per subject. Complete `student_means(marks)` so that it returns a Series with each **student's** average mark, indexed by student. The starter averages the wrong way.

```python
import pandas as pd

def student_means(marks):
    return marks.mean()

demo = pd.DataFrame({"Math": [85, 90], "Science": [88, 76], "English": [90, 85]},
                    index=["Rama", "Ali"])
print(student_means(demo))
```

```python check
import pandas as pd
m = pd.DataFrame({"Math": [85, 90, 78], "Science": [88, 76, 96], "English": [91, 86, 90]}, index=["Rama", "Ali", "Hiba"])
r = student_means(m)
assert isinstance(r, pd.Series), "return a Series"
assert list(r.index) == ["Rama", "Ali", "Hiba"], f"one value per student, indexed by name; got index {list(r.index)}"
assert [round(v, 2) for v in r.tolist()] == [88.0, 84.0, 88.0], f"wrong averages: {r.round(2).tolist()}"
```
:::

**Read more:** [Descriptive statistics](https://pandas.pydata.org/docs/user_guide/basics.html#descriptive-statistics) (Pandas user guide)

## 8 · Iteration

Looping over a DataFrame works differently from looping over a list, and there are three ways to do it.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv").head(3)

for col in df:                              # 1. a plain loop gives the COLUMN NAMES
    print(col, end=" | ")
print()

for row_index, row in df.iterrows():        # 2. (index, row as a Series) pairs
    print(row_index, row['Name'], row['Age'])

for row in df.itertuples():                 # 3. named tuples: faster
    print(row.Index, row.Name, row.Age)

s = pd.Series([10, 20, 30])
for val in s:                               # a Series loop gives the VALUES
    print(val, end=" ")
```

| Method | Each step gives | Speed |
|---|---|---|
| `for col in df` | a column name | — |
| `df.iterrows()` | `(index, row as a Series)` | slow: builds a Series per row |
| `df.itertuples()` | a named tuple; fields by name: `row.Name` | about 10× faster than `iterrows()` |

> **Look out.** Never modify a DataFrame while you loop over it: the row you get from `iterrows()` is a copy, so changing it does not change the table. And for most tasks you do not need a loop at all. `df['Age'] + 1`, a mask, or a method such as `sum()` does the same work faster and in one line.

:::challenge title="Loop or not?"
Each student's age next year is wanted as a new column. Which of these is the right way, and what goes wrong with the other?

```python
# A
for i, row in df.iterrows():
    row['NextAge'] = row['Age'] + 1

# B
df['NextAge'] = df['Age'] + 1
```
---
**B.** It is vectorised: one line, no loop, and it adds the column to `df`.

**A** changes `row`, which is a temporary Series built for that step of the loop. The table itself never gets a `NextAge` column. This is exactly the slides' warning: do not modify a DataFrame while iterating over it.
:::

When no single vectorised expression does the job, the slides' alternative is `apply()`: it calls your function once per value and collects the results into a new column. `map()` does the same with a dictionary used as a lookup table.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

df['Level'] = df['GPA'].apply(lambda g: 'high' if g >= 3.5 else 'normal')   # a function per value
df['MajorName'] = df['Major'].map({'CIS': 'Computer Information Systems',
                                   'SE': 'Software Engineering'})           # a lookup table (others -> NaN)
df[['Name', 'GPA', 'Level', 'Major', 'MajorName']].head(4)
```

> **Look out.** `apply` still runs Python code once per value, so prefer a vectorised expression when one exists. Older tutorials use `df.applymap(f)` to apply a function to every cell; it was removed in Pandas 3 and is now called `df.map(f)`.

**Read more:** [Iteration](https://pandas.pydata.org/docs/user_guide/basics.html#iteration) (Pandas user guide)

## 9 · Sorting

### 9.1 · By labels: `sort_index`

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv").head(5).set_index('Name')

print(df.sort_index())                    # rows by label, A to Z
print(df.sort_index(ascending=False))     # Z to A
print(df.sort_index(axis=1))              # the COLUMNS in alphabetical order
```

### 9.2 · By values: `sort_values`

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

print(df.sort_values(by='GPA').head(3))                    # lowest GPAs
print(df.sort_values(by='GPA', ascending=False).head(3))   # highest GPAs
print(df.sort_values(by=['Major', 'GPA']).head(6))         # by Major, then by GPA within each major
print(df.sort_values(by='Year', kind='mergesort').tail(3)) # missing years go last
```

With a **list** of columns, the rows are sorted by the first column and ties are broken by the second. `ascending` can also be a list, one entry per column: `ascending=[False, True]`.

| Option | Meaning |
|---|---|
| `kind='quicksort'` (default) | fast; equal values may come out in any order |
| `kind='mergesort'` | **stable**: rows with equal values keep their original order |
| `kind='stable'` | the modern name for a stable sort; the same as `'mergesort'` |
| `kind='heapsort'` | another unstable option |

`kind` is used only when you sort by a single column; sorting by several columns is always stable. Missing values (`NaN`) are placed **at the end** whether you sort up or down; pass `na_position='first'` to put them on top. Sorting returns a new DataFrame and leaves the original unchanged; reassign (`df = df.sort_values(...)`) to keep the result. The slide's `inplace=True` is deprecated from Pandas 3.1 (see the side note in Section 5.3).

**Read more:** [Sorting data in Python with pandas](https://realpython.com/pandas-sort-python/) (Real Python)

:::exercise id=p3 title="Best GPA first, youngest first on ties"
Complete `sort_students(df)` so that it returns the table sorted by `GPA` from **highest** to lowest, and, for students with the same GPA, by `Age` from **youngest** to oldest.

```python
import pandas as pd

def sort_students(df):
    return df.sort_values(by="GPA")

demo = pd.read_csv("data/students1.csv")
sort_students(demo).head()
```

```python check
import pandas as pd
d = pd.DataFrame({"Name": list("abcde"), "Age": [22, 20, 21, 19, 23], "GPA": [3.5, 3.9, 3.5, 2.8, 3.9]})
r = sort_students(d)
assert isinstance(r, pd.DataFrame) and len(r) == 5, "return the whole table"
assert r["Name"].tolist() == ["b", "e", "c", "a", "d"], f"expected b, e, c, a, d; got {r['Name'].tolist()} (GPA descending, then Age ascending)"
assert d["Name"].tolist() == list("abcde"), "do not change the original table"
```
:::

## 10 · Indexing and selecting data

### 10.1 · `loc` uses labels, `iloc` uses positions

There are two ways to say which rows and columns you want, and Pandas keeps them apart with two indexers. Both take **rows first, columns second**, separated by a comma, like a 2-D NumPy array.

![The same five-row table drawn twice. df.loc[0:2, ['Name', 'Age']] selects the rows labelled 0, 1 and 2 and the Name and Age columns. df.iloc[0:2, 0:2] selects the first two rows and the first two columns.](figures/loc-iloc.svg)

<p class="caption"><code>loc</code> slices by label and includes the end, so <code>0:2</code> gives three rows. <code>iloc</code> slices by position and excludes the end, as in plain Python, so <code>0:2</code> gives two.</p>

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

print(df.loc[:, ['Name']].head(3))        # all rows, the Name column (as a table)
print(df.loc[0:2, ['Name', 'Age']])       # rows LABELLED 0 to 2: three rows
print(df.iloc[:4])                        # the first 4 rows
print(df.iloc[1:5, 2:4])                  # positions 1-4, columns 2-3
print(df.iloc[0, 0])                      # one cell: first row, first column
```

| | `loc[]` | `iloc[]` |
|---|---|---|
| Selects by | labels (index values, column names) | integer positions, from 0 |
| A slice `a:b` | **includes** `b` | **excludes** `b` |
| Accepts a Boolean mask | yes | only as a plain array |
| Best when | you know the names | you need "the first *n*" or work by position |

A label slice runs from the first label to the second **in the current row order**. After `df = df.sort_values('GPA')`, `df.loc[0:2]` returns every row that now sits between label 0 and label 2 (five rows here), so use `df.iloc[:3]` for "the first three".

### 10.2 · Boolean selection

Masks work as in NumPy: a comparison on a column gives a Series of `True` and `False`, and putting it inside `df[...]` keeps the `True` rows.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

print(df[df['Age'] > 22])                              # filter by age
print(df[df['GPA'] >= 3.5][['Name', 'GPA']])           # filter by GPA
print(df[(df['Age'] > 20) & (df['GPA'] > 3.0)].shape)  # AND
print(df[(df['Major'] == 'CIS') | (df['Age'] < 19)].shape)  # OR
print(df[~(df['Age'] > 22)].shape)                     # NOT
print(df.loc[df['GPA'] > 3.7, ['Name', 'Major']])      # a mask for the rows, names for the columns
```

The last line is the most useful form: `loc` with a mask for the rows and a list of column names for the columns.

> **Look out.** Use `&`, `|` and `~`, and wrap each condition in brackets; Python's `and` / `or` do not work on columns.

> **Beyond the slides: changing values safely.** Old-style `df['GPA'][0] = 4.0` and `df[mask]['Status'] = 'x'` are *chained assignment*: two selections, then a change. Pandas 2.2 (this browser) warns with `SettingWithCopyWarning` and sometimes changes `df`; Pandas 3 (Copy-on-Write) **never** changes `df` this way, so a notebook can work here and silently do nothing on a new install. Change values with **one** `loc` that names the rows and the column together, and take an explicit `.copy()` when you want a separate subset. Read more: [Copy-on-Write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html).

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

df.loc[df['GPA'] < 2.5, 'Status'] = 'probation'   # rows and column in one loc
df.loc[0, 'GPA'] = 4.0                            # not df['GPA'][0] = 4.0

cis = df[df['Major'] == 'CIS'].copy()             # a separate table, on purpose
cis['GPA'] = cis['GPA'].round(1)                  # no warning; df is unchanged
print(df.loc[[0, 1, 10], ['Name', 'GPA', 'Status']])
```

:::exercise id=p4 title="Top students in one major"
Complete `top_in_major(df, major, minimum)` so that it returns the rows of `df` whose `Major` equals `major` **and** whose `GPA` is at least `minimum`. Return only the columns `Name` and `GPA`, in that order.

```python
import pandas as pd

def top_in_major(df, major, minimum):
    return df

demo = pd.read_csv("data/students1.csv")
print(top_in_major(demo, "CIS", 3.5))
```

```python check
import pandas as pd
d = pd.DataFrame({"Name": ["Rama", "Ali", "Hiba", "Omar", "Sara"],
                  "Major": ["CIS", "SE", "CIS", "DS", "CIS"],
                  "GPA": [3.4, 2.1, 3.9, 3.2, 3.5]})
r = top_in_major(d, "CIS", 3.5)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert list(r.columns) == ["Name", "GPA"], f"columns should be Name and GPA, got {list(r.columns)}"
assert sorted(r["Name"]) == ["Hiba", "Sara"], f"expected Hiba and Sara (3.5 counts), got {sorted(r['Name'])}"
assert len(top_in_major(d, "DS", 3.0)) == 1 and len(top_in_major(d, "SE", 3.0)) == 0
```
:::

**Read more:** [Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html) (Pandas user guide)

## 11 · Statistical functions: covariance, correlation and ranking

### 11.1 · Covariance and correlation

**Covariance** measures how two variables change together: positive when they rise together, negative when one rises as the other falls, near zero when there is little linear relationship. Its size depends on the units, which makes it hard to read. **Correlation** is covariance rescaled to lie between −1 and +1: +1 is a perfect positive straight-line relationship, −1 a perfect negative one, and 0 none at all.

The slides use a table of random numbers, so most correlations come out near zero. A seed makes the numbers repeatable.

```python run
import pandas as pd
from numpy import random             # the slides' (legacy) style; lesson 03's rng.standard_normal is the modern one

random.seed(0)
df = pd.DataFrame(random.randn(10, 5), columns=['a', 'b', 'c', 'd', 'e'])

print(df.cov().round(2))                     # full covariance matrix
print(round(df['a'].cov(df['b']), 3))        # one pair
print(df.corr().round(2))                    # Pearson correlation (the default)
print(df.corr(method='spearman').round(2))   # Spearman: based on ranks
print(round(df['a'].corr(df['b']), 3))       # one pair
```

On real data the numbers mean something. In the class list, is a higher class rank number related to a lower GPA?

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")
df[['Age', 'Year', 'GPA', 'Rank']].corr().round(2)
```

`GPA` and `Rank` have a correlation of almost −1: rank 1 is the best GPA, so as one goes up the other goes down. `df.corr()` is one of the first things to run during exploratory analysis, to see which features move together.

> **Look out.** `corr()` and `cov()` work on numbers only. In Pandas 2 and 3, calling them on a table that still contains text columns raises an error; select the numeric columns first or pass `numeric_only=True`.

### 11.2 · Ranking

`rank()` replaces each value by its position in sorted order: 1 for the smallest. The question is what to do with **ties**.

```python run
import pandas as pd

gpa = pd.Series([3.5, 3.9, 3.5, 2.8], index=['Rama', 'Hiba', 'Rahaf', 'Ali'])

print(gpa.rank())                                    # ties share the AVERAGE rank: 2.5, 2.5
print(gpa.rank(method='min'))                        # ties share the LOWEST rank: 2, 2
print(gpa.rank(method='first'))                      # ties broken by order of appearance
print(gpa.rank(ascending=False, method='min'))       # highest GPA gets rank 1
```

| `method=` | Tied values get |
|---|---|
| `'average'` (default) | the mean of the ranks they span |
| `'min'` | the lowest of those ranks (as in sports tables) |
| `'max'` | the highest of those ranks |
| `'first'` | different ranks, in the order they appear |

:::exercise id=p5 title="A class rank"
Complete `add_rank(df)` so that it returns a copy of `df` with a new column `GPA_Rank`, where the **highest** GPA gets rank 1 and tied students share the **lowest** rank they span (two students tied for second place are both 2, and the next one is 4).

```python
import pandas as pd

def add_rank(df):
    out = df.copy()
    out["GPA_Rank"] = out["GPA"].rank()
    return out

demo = pd.DataFrame({"Name": ["Rama", "Hiba", "Rahaf", "Ali"], "GPA": [3.5, 3.9, 3.5, 2.8]})
print(add_rank(demo))
```

```python check
import pandas as pd
d = pd.DataFrame({"Name": ["Rama", "Hiba", "Rahaf", "Ali", "Omar"], "GPA": [3.5, 3.9, 3.5, 2.8, 3.1]})
r = add_rank(d)
assert isinstance(r, pd.DataFrame) and "GPA_Rank" in r.columns, "add a GPA_Rank column"
assert r["GPA_Rank"].tolist() == [2, 1, 2, 5, 4], f"expected ranks [2, 1, 2, 5, 4], got {r['GPA_Rank'].tolist()}"
assert "GPA_Rank" not in d.columns, "work on a copy, not on the original"
```
:::

**Read more:** [DataFrame.rank](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rank.html) (Pandas reference)

## 12 · Working with text data

### 12.1 · The `.str` accessor

A text column has a `.str` attribute that applies string methods to **every value at once**. A missing value gives a missing result instead of causing an error.

| Method | Does | Method | Does |
|---|---|---|---|
| `.str.lower()` | lower case | `.str.replace(a, b)` | replace text `a` with `b` |
| `.str.upper()` | upper case | `.str.count(pat)` | count occurrences of a pattern |
| `.str.len()` | length of each string | `.str.split(sep)` | split into a list of pieces |
| `.str.strip()` | remove spaces at both ends | `.str.cat(sep='')` | join all strings into one |
| `.str.contains(pat)` | `True` if the pattern occurs | `.str.findall(pat)` | all matches of a pattern |
| `.str.startswith(p)` | `True` if it starts with `p` | `.str.isnumeric()` | `True` if every character is a digit; `'3.5'` gives `False` |

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv").head(6)

print(df['Name'].str.lower().tolist())
print(df['Name'].str.upper().tolist())
print(df['Name'].str.len().tolist())
print(df['Name'].str.replace('a', 'A').tolist())
print(df['Name'].str.contains('ah').tolist())
print(df['Name'].str.split(' ').str[0].tolist())       # the first word of each name
print(df['Name'].str.startswith('R').tolist())
print(df['Name'].str.count('a').tolist())
print(df['Major'].str.cat(sep=', '))
```

### 12.2 · Cleaning messy text

Text typed by people is inconsistent. To Pandas, `" SE"`, `"SE"` and `"se"` are three different majors, so every later count and group would be wrong. The course's own class list has exactly this problem.

```python run
import pandas as pd

raw = pd.Series(["CIS", " SE", "SE ", "se", None, "DSS"])
print(raw.value_counts(dropna=False))

clean = raw.str.strip().str.upper().replace({"DSS": "DS"})   # whole values; .str.replace changes parts of strings
print(clean.value_counts(dropna=False))
```

The `None` survives every step as a missing value instead of raising an error. Note that the methods can be chained: each `.str` call returns a new Series, which has its own `.str`.

> **Look out.** `.str.contains()`, `.str.count()` and `.str.findall()` treat the pattern as a **regular expression** by default, so `'3.5'` also matches `'345'` (`.` means any character). Pass `regex=False` for literal text: `s.str.contains('3.5', regex=False)`. `.str.replace()` is literal by default since Pandas 2.0; pass `regex=True` when you want a pattern. `case=False` ignores upper and lower case. And when a column has missing values, `.str.contains` gives a missing result for them, which breaks a filter in Pandas 2.2 (`ValueError: Cannot mask with non-boolean array`); write `df[df['Name'].str.contains('ah', na=False)]` so that a missing value counts as "no match".

**Read more:** [Working with text data](https://pandas.pydata.org/docs/user_guide/text.html) (Pandas user guide)

:::exercise id=p6 title="Tidy the names"
Complete `tidy_names(df)` so that it returns a copy of `df` in which `Name` has no spaces at either end and is in **upper case**, `Major` has no spaces at either end, and a new column `NameLength` holds the length of each cleaned name.

```python
import pandas as pd

def tidy_names(df):
    out = df.copy()
    out["Name"] = out["Name"].str.upper()
    return out

demo = pd.DataFrame({"Name": [" Rama Saed", "Ali "], "Major": [" SE", "CIS"]})
print(tidy_names(demo))
```

```python check
import pandas as pd
d = pd.DataFrame({"Name": [" Rama Saed", "Ali ", "hiba"], "Major": [" SE", "CIS ", "DS"]})
r = tidy_names(d)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert r["Name"].tolist() == ["RAMA SAED", "ALI", "HIBA"], f"names should be stripped and upper case: {r['Name'].tolist()}"
assert r["Major"].tolist() == ["SE", "CIS", "DS"], f"majors not stripped: {r['Major'].tolist()}"
assert "NameLength" in r.columns and r["NameLength"].tolist() == [9, 3, 4], "NameLength should count the characters of the cleaned name"
assert d["Name"].tolist()[0] == " Rama Saed", "do not change the original table"
```
:::

## 13 · Missing data

### 13.1 · Detecting missing values

Pandas marks a missing value as `NaN`. The table below has holes in every column, and row `d` is empty.

```python run
import pandas as pd
import numpy as np

df = pd.DataFrame({"one":   [1.0, np.nan, 3.0, np.nan, 5.0],
                   "two":   [10.0, 20.0, np.nan, np.nan, 50.0],
                   "three": [100.0, 200.0, np.nan, np.nan, 500.0]},
                  index=list("abcde"))
print(df)
print(df['one'].isnull())        # True where the value is missing
print(df['one'].notnull())       # True where the value is present
print(df.isnull().sum())         # missing values per column
```

`df.isnull().sum()` is the first line to run on any new dataset: it adds up the `True`s column by column. The methods also have the shorter names `isna()` and `notna()`; both pairs do exactly the same.

### 13.2 · Calculating with missing values

```python run
import pandas as pd
import numpy as np

s = pd.Series([1.0, np.nan, 3.0, np.nan, 5.0])
print(s.sum(), s.mean(), s.count())     # NaN is skipped: 9.0, 3.0, 3
print(s + 1)                            # arithmetic: missing stays missing

empty = pd.Series([np.nan, np.nan])
print(empty.sum())                      # 0.0
print(empty.sum(min_count=1))           # NaN
```

> **Side note: the sum of an all-empty column.** The slide says that summing a column that is **all** `NaN` gives `NaN`. Current Pandas returns **0.0** instead: it skips the missing values, and the sum of nothing is zero. If "no data at all" should appear as missing, pass `min_count=1` (the minimum number of real values needed), as in the last line above. Read more: [Calculations with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html#calculations-with-missing-data) (Pandas user guide); the `min_count` option: [Series.sum](https://pandas.pydata.org/docs/reference/api/pandas.Series.sum.html).

> **Look out.** `NaN` is not equal to anything, itself included, so `s == np.nan` finds nothing. Always test with `isnull()`.

### 13.3 · Filling missing values

```python run
import pandas as pd
import numpy as np

df = pd.DataFrame({"one":   [1.0, np.nan, 3.0, np.nan, 5.0],
                   "two":   [10.0, 20.0, np.nan, np.nan, 50.0],
                   "three": [100.0, 200.0, np.nan, np.nan, 500.0]},
                  index=list("abcde"))

print(df.fillna(0))                                 # a constant
print(df.fillna(df.mean()))                         # each column's own mean
print(df.ffill())                                   # forward fill: copy the previous value down
print(df.bfill())                                   # backward fill: copy the next value up
print(df['one'].fillna(df['one'].median()))         # one column, with its median
print(df['one'].interpolate())                      # a straight line between neighbours
```

| Strategy | Code | Suits |
|---|---|---|
| a constant | `fillna(0)` | when missing truly means zero |
| mean / median | `fillna(df.mean())` | numeric columns with a few random gaps |
| forward fill | `ffill()` | slowly changing readings over time |
| backward fill | `bfill()` | the same, using the next reading |
| interpolation | `interpolate()` | smooth series such as temperatures |

> **Side note: `fillna(method=...)` and `inplace=True`.** The slide says `df.fillna(method='pad')` and `df.fillna(method='bfill')`, and "use `inplace=True` or reassign". Current Pandas has removed the `method=` argument: use `df.ffill()` and `df.bfill()`. And `df['GPA'].fillna(x, inplace=True)` changes a temporary column: Pandas 2.2 warns, and Pandas 3 leaves `df` unchanged. Always reassign, as below. Read more: [Copy-on-Write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html).

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")
# old: df['Year'].fillna(0, inplace=True)       -> no effect in Pandas 3
df['Year'] = df['Year'].fillna(0)                # one column
df = df.fillna({'Year': 0, 'GPA': df['GPA'].mean()})   # several columns at once
print(df['Year'].isnull().sum(), "missing years left")
```

### 13.4 · Dropping and replacing

```python run
import pandas as pd
import numpy as np

df = pd.DataFrame({"one":   [1.0, np.nan, 3.0, np.nan, 5.0],
                   "two":   [10.0, 20.0, np.nan, np.nan, 50.0],
                   "three": [100.0, 200.0, np.nan, np.nan, 500.0]},
                  index=list("abcde"))

print(df.dropna())                    # drop every row with any NaN
print(df.dropna(axis=1))              # drop every COLUMN with any NaN: here, all of them
print(df.dropna(how='all'))           # drop only rows that are entirely NaN (row d)
print(df.dropna(thresh=2))            # keep rows with at least 2 real values
print(df.dropna(subset=['two']))      # look only at column two

print(df.replace(np.nan, 0).loc['d'].tolist())          # the same as fillna(0)
print(pd.Series([3000, 2500, 1000]).replace({3000: 100, 2500: 65}).tolist())
print(pd.Series(['CIS', 'old_text']).replace('old_text', 'new_text').tolist())
```

> **Beyond the slides: text codes to numbers.** To turn text codes into numbers, such as `yes`/`no` into 1/0, use `s.map({'yes': 1, 'no': 0})` rather than `replace`. `replace` gives a `FutureWarning` in Pandas 2.2 and a text (`object`) column in Pandas 3, so later means and correlations fail; `map` gives a real integer column (and `NaN` for any value not in the dictionary). Read more: [Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html).

| `dropna()` argument | Meaning |
|---|---|
| `axis=0` (default) / `axis=1` | drop rows / drop columns |
| `how='any'` (default) | drop if **any** value is missing |
| `how='all'` | drop only if **all** values are missing |
| `thresh=n` | keep if at least `n` values are present |
| `subset=['cols']` | check only these columns |

Which strategy is right depends on what the hole means. Filling a GPA with 0 would badly distort the average; dropping rows can silently throw away a large part of the data. Always run `df.isnull().sum()` first to see how much is missing, and **state the choice you made, and why**, in your project report. For larger datasets, filling with the mean or median usually loses less information than dropping.

:::challenge title="Which number is it?"
A column of five marks is `[80, NaN, 60, NaN, 70]`. Without running anything, what are `s.mean()`, `s.fillna(0).mean()` and `len(s.dropna())`?
---
- `s.mean()` is **70**. Missing values are skipped: (80 + 60 + 70) / 3.
- `s.fillna(0).mean()` is **42**. Now the two zeros count: 210 / 5.
- `len(s.dropna())` is **3**.

The gap between 70 and 42 is why "fill with 0" must be a deliberate decision. It is right when missing truly means zero (an exam that was not sat) and wrong when it means "not recorded".
:::

> **Beyond the slides: numbers stored as text.** A single non-numeric entry, such as the word `unknown`, turns a whole numeric column into text, and then `isnull()` finds nothing to fill. `pd.to_numeric(column, errors='coerce')` converts what it can and turns the rest into `NaN`, which the tools above can then handle. The course dataset `students.csv`, used in next week's project section, has exactly this problem in its `gpa` column. **Read more:** [pandas.to_numeric](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)

```python run
import pandas as pd

students = pd.read_csv("data/students.csv")
print(students["gpa"].dtype, "| missing:", students["gpa"].isnull().sum())

students["gpa"] = pd.to_numeric(students["gpa"], errors="coerce")
print(students["gpa"].dtype, "| missing:", students["gpa"].isnull().sum())
```

> **Beyond the slides: duplicate rows.** Data cleaning also means removing rows that were entered twice. `df.duplicated()` marks each row that exactly repeats an earlier one, and `df.drop_duplicates()` removes them; `subset=['student_id']` checks only the ID column. `students.csv` has five such rows, and next week's project example removes them. Read more: [DataFrame.drop_duplicates](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html).

```python run
import pandas as pd

students = pd.read_csv("data/students.csv")
print(students.duplicated().sum(), "exact duplicate rows")
students = students.drop_duplicates().reset_index(drop=True)
print(students.duplicated(subset=["student_id"]).sum(), "repeated IDs left")
```

:::exercise id=p7 title="Fill the gaps"
This is a step of the course's practice lab. Complete `fill_missing(df)` so that it returns a copy of `df` in which missing `GPA` values are replaced by the **mean** GPA rounded to 2 decimals, and missing `Credits` values by the **median** of `Credits`. No other column may change.

```python
import pandas as pd
import numpy as np

def fill_missing(df):
    return df.fillna(0)

demo = pd.DataFrame({"Name": ["a", "b", "c", "d"],
                     "GPA": [3.0, np.nan, 2.0, 3.5],
                     "Credits": [30, 90, np.nan, 120]})
print(fill_missing(demo))
```

```python check
import pandas as pd
import numpy as np
d = pd.DataFrame({"Name": ["a", "b", "c", "d", None],
                  "GPA": [3.0, np.nan, 2.1, 3.5, 2.6],
                  "Credits": [30, 90, np.nan, 120, 100]})
r = fill_missing(d)
assert isinstance(r, pd.DataFrame) and len(r) == 5, "return a DataFrame with the same rows"
assert r["GPA"].tolist() == [3.0, 2.8, 2.1, 3.5, 2.6], f"the missing GPA should be the mean rounded to 2 decimals (2.8): {r['GPA'].tolist()}"
assert r["Credits"].tolist() == [30, 90, 95, 120, 100], f"the missing Credits should be the median (95): {r['Credits'].tolist()}"
assert r["Name"].isnull().sum() == 1, "only GPA and Credits should be filled"
assert d["GPA"].isnull().sum() == 1, "do not change the original table"
```
:::

**Read more:** [Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html) (Pandas user guide); [Handling Missing Data](https://jakevdp.github.io/PythonDataScienceHandbook/03.04-missing-values.html) (textbook)

## Summary

- **Pandas** adds labels to NumPy arrays. A **Series** is one labelled column; a **DataFrame** is a table of Series that share one index.
- Create a Series from a list, array, dictionary or scalar; a DataFrame from a list of lists, a dictionary of lists or Series, or a NumPy array. A dictionary of Series is aligned by label, with `NaN` in the gaps.
- Columns: select `df['c']`, add `df['new'] = …`, delete with `del` or `pop`. Rows: `loc`, `iloc`, slices; add with `pd.concat` (not `append`); remove with `df = df.drop(...)` (not `inplace=True`).
- First look at any table: `shape`, `dtypes`, `info()`, `head()`, `describe()`.
- Summaries skip `NaN`; `axis=0` gives one value per column, `axis=1` one per row.
- Prefer vectorised code to `iterrows()`; if you must loop, `itertuples()` is faster. `apply` and `map` run a function or lookup per value. Never modify a table while looping over it.
- `sort_index` sorts by labels, `sort_values` by one or more columns; `NaN` goes last.
- `loc` is by label and includes the end of a slice; `iloc` is by position and excludes it. Combine masks with `&`, `|`, `~` and brackets, and change values with one `df.loc[rows, col] = value`.
- `cov`, `corr` and `rank` describe relationships and order; choose a tie `method` for `rank`.
- `.str` cleans a whole text column at once; missing values stay missing (use `na=False` in filters).
- Find gaps with `isnull().sum()`; then `fillna`, `ffill`/`bfill`, `interpolate`, `dropna` or `replace`, chosen deliberately and reported.
