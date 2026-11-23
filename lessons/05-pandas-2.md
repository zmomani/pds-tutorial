# Pandas II — Grouping, Combining, Dates, Categories, Plots and Files

<p class="lesson-intro">Week 5 · Programming for Data Science (606315)</p>

Last week ended with one clean table. Real questions are rarely about one row: *Which major has the highest average GPA? Which students have no grade yet? How did sales change from month to month?* Answering them means **grouping** rows, **filtering** whole groups, **combining** tables, working with **dates and durations**, storing repeated labels efficiently as **categories**, **plotting** the results and **saving** them. This lesson covers all of these and ends with the structure your Project Stage 1 notebook should follow.

> **About this lesson.** It follows sections 14 to 23 of the Pandas lecture slides, in the same order: GroupBy, filtering, merging and joining, concatenation, time series and dates, Timedelta, categorical data, visualisation, IO tools, the summary and the mini project. The examples are the slides' own, with explanation, diagrams and practice added. Boxes marked **Side note** correct a slide whose code is out of date for current Pandas, and boxes marked **Beyond the slides** add a syllabus topic or pitfall the slides do not cover (pivot tables, converting and resampling dates, fixing types while reading); each ends with a link for further reading.
>
> **Helper notes.** Words in the code with a dotted underline have a short note. Hover over one (or tap it) to read what it does. A table that is the **last line** of an example is shown as a formatted table in the Output panel, and plots appear as images.

Most examples use `students1.csv`, the class list from last week: 16 students with `Name`, `Major`, `Age`, `Year`, `GPA` and `Rank`.

## 1 · GroupBy: split, apply, combine

### 1.1 · The pattern

"What is the mean GPA **in each major**?" takes three steps. **Split** the table into one piece per major. **Apply** a function, such as the mean, to each piece. **Combine** the results into one new table. Pandas does all three in one line.

![A table of majors and GPAs is split into one small table per major, the mean of each is computed, and the means are combined into a result table.](figures/split-apply-combine.svg)

<p class="caption">Split by the key, apply a function to each group, combine the answers. <code>groupby</code> is Pandas' name for the whole pattern.</p>

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")
df.groupby('Major')['GPA'].mean().round(2)
```

### 1.2 · The GroupBy object: splitting and iterating

`groupby()` on its own computes **nothing**. It returns a GroupBy object that only records how the rows are split; the work happens when you ask for a result. You can look inside it first.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

Major_Groups = df.groupby('Major')          # lazy: no computation yet
print(Major_Groups.groups)                  # group name -> row labels

print(df.groupby(['Major', 'Year']).ngroups, "groups")                 # 2 students left out
print(df.groupby(['Major', 'Year'], dropna=False).ngroups, "groups")   # missing Year is its own group

for name, group in Major_Groups:            # iterate: (name, sub-table) pairs
    print(f"Group: {name}, Size: {len(group)}")

cis_students = Major_Groups.get_group('CIS')   # one group as an ordinary DataFrame
cis_students
```

`groups` is a dictionary from each group name to the row labels in that group. Looping over a GroupBy gives `(name, sub-table)` pairs, and `get_group` pulls out one group so you can inspect it closely. To group by more than one column, pass a list: `df.groupby(['Major', 'Year'])`. Rows whose key is missing are left out of every group unless you pass `dropna=False`: two students have no `Year`, so grouping by Major and Year gives 12 groups instead of 14.

### 1.3 · Aggregation: one value per group

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")
Major_Groups = df.groupby('Major')

print(Major_Groups['GPA'].agg('mean').round(2))           # one function
print(Major_Groups.size())                                # number of rows per group
print(Major_Groups['GPA'].agg(['sum', 'mean', 'std']).round(2))   # several functions
Major_Groups.agg({'GPA': 'mean', 'Age': 'max', 'Rank': 'min'}).round(2)   # a function per column
```

With a **dictionary**, each column gets its own function: here the mean GPA, the oldest age and the best (lowest) rank in each major.

> **Side note: NumPy functions in `agg`.** The slide says `.agg(np.mean)`, `.agg(np.size)` and `.agg([np.sum, np.mean, np.std])`. Pandas 2.2 (this browser) warns about these; current Pandas (3.0) passes them straight to NumPy with **no warning**, so `agg(np.std)` now gives the population standard deviation and different numbers (CIS: 0.514 instead of 0.575). Pass the names as strings, `'sum'`, `'mean'`, `'std'`, and use `.size()` for group sizes, as above. Read more: [Group by: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html).

> **Look out.** Choose the column before aggregating: `df.groupby('Major').mean()` tries to average the `Name` column too and raises `TypeError`.

### 1.4 · Filtration: keep or drop whole groups

`filter` asks a yes/no question of **each group** and keeps all the rows of the groups that answer yes. The function receives one group as a DataFrame, here called `x`.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

big = df.groupby('Major').filter(lambda x: len(x) >= 4)          # majors with 4+ students
print(sorted(big['Major'].unique()), len(big), "rows")

good = df.groupby('Major').filter(lambda x: x['GPA'].mean() > 3.0)   # majors with mean GPA > 3.0
print(sorted(good['Major'].unique()), len(good), "rows")
```

CS has only 3 students, so the first filter drops it. SE has 4 students but a mean GPA of about 2.95, so the second filter drops SE as well as CS. The result is never a summary: it is a subset of the original rows.

### 1.5 · Transformation: a group value on every row

The slides end the GroupBy section with a tip: `transform()` computes a value per group and then **broadcasts** it back to every row of that group, so the result has as many rows as the table. That makes it easy to compare each row with its own group.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

df['MajorMean'] = df.groupby('Major')['GPA'].transform('mean').round(2)
df['AboveMajor'] = df['GPA'] > df['MajorMean']
df[['Name', 'Major', 'GPA', 'MajorMean', 'AboveMajor']].head(8)
```

:::challenge title="How many rows come back?"
`students1.csv` has **16 rows** and **4 majors**. Without running anything, say how many rows each result has.

1. `df.groupby('Major')['GPA'].agg('mean')`
2. `df.groupby('Major')['GPA'].transform('mean')`
3. `df.groupby('Major').filter(lambda x: len(x) >= 4)`
---
1. **4 rows**, one per major. Aggregation reduces each group to one row.
2. **16 rows**, the same as the table. That is the point of `transform`: the result lines up with the original rows, so it can be stored as a new column.
3. **13 rows.** CS has 3 students and is dropped; the other 13 rows are kept unchanged. `filter` removes whole groups, never single rows.
:::

:::exercise id=q1 title="Students above their own major's average"
Complete `above_major_mean(df)` so that it returns only the rows whose `GPA` is **higher than the mean GPA of the same major**. Return the original columns, and do not use a loop.

Hint: you need one value per row to compare with. Which GroupBy method returns as many rows as the table?

```python
import pandas as pd

def above_major_mean(df):
    major_mean = ...      # the mean of each row's own major, one value per row
    return df[df["GPA"] > major_mean]

demo = pd.read_csv("data/students1.csv")
above_major_mean(demo)
```

```python check
import pandas as pd
t = pd.DataFrame({"Name": list("abcdefg"),
                  "Major": ["DS", "CS", "AI", "DS", "CS", "AI", "DS"],
                  "GPA": [3.0, 2.0, 3.5, 4.0, 3.0, 2.5, 2.0]})
out = above_major_mean(t.copy())
assert isinstance(out, pd.DataFrame), "return a DataFrame"
assert sorted(out["Name"]) == ["c", "d", "e"], f"expected students c, d and e, got {sorted(out['Name'])}"
assert list(out.columns) == ["Name", "Major", "GPA"], "return the original columns only"
```
:::

:::exercise id=q2 title="Strong majors only"
Complete `strong_majors(df)` so that it returns all the rows of the majors that have **at least 4 students and** a mean `GPA` **above 3.0**. Every row of a qualifying major must be kept, unchanged.

```python
import pandas as pd

def strong_majors(df):
    return df

demo = pd.read_csv("data/students1.csv")
print(strong_majors(demo)["Major"].value_counts())
```

```python check
import pandas as pd
t = pd.DataFrame({"Name": list("abcdefghijk"),
                  "Major": ["A"] * 4 + ["B"] * 4 + ["C"] * 3,
                  "GPA": [3.5, 3.2, 2.9, 3.0, 2.5, 3.0, 3.1, 2.8, 3.9, 3.8, 3.7]})
r = strong_majors(t)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert sorted(r["Major"].unique()) == ["A"], f"only major A has 4+ students and a mean above 3.0; got {sorted(r['Major'].unique())}"
assert len(r) == 4, "keep every row of a qualifying major (filter keeps whole groups)"
```
:::

**Read more:** [Group by: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html) (Pandas user guide); [Aggregation and Grouping](https://jakevdp.github.io/PythonDataScienceHandbook/03.08-aggregation-and-grouping.html) (textbook)

## 2 · Filtering data

Week 4 introduced Boolean masks. The slides collect five ways to select rows by condition; they all return a subset of the original rows.

```python run
import pandas as pd

df = pd.read_csv("data/students1.csv")

# 1. Boolean masks, as in Week 4
print(len(df[(df['Age'] > 20) & (df['GPA'] > 3.0)]))
print(len(df[(df['Major'] == 'CIS') | (df['Age'] < 21)]))

# 2. query(): the condition as text
print(len(df.query('Age > 20 and GPA > 3.0')))
print(len(df.query('Major == "CIS" or Age < 21')))
print(len(df.query('Major in ["CIS", "SE"]')))

# 3. isin(): membership in a list
print(len(df[df['Major'].isin(['CIS', 'SE'])]))

# 4. string conditions
print(df[df['Name'].str.startswith('R')]['Name'].tolist())
print(df[df['Name'].str.contains('ah', case=False, na=False)]['Name'].tolist())

# 5. whole groups
print(len(df.groupby('Major').filter(lambda x: len(x) >= 4)))
```

| Technique | Write it as | Best for |
|---|---|---|
| Boolean indexing | `df[(c1) & (c2)]` | everything; the general tool |
| `query()` | `df.query('Age > 20 and GPA > 3.0')` | long conditions: reads like a sentence, uses `and`, `or`, `not`, `in` |
| `isin()` | `df[df['Major'].isin([...])]` | "is one of these values" |
| `.str` methods | `df[df['Name'].str.contains('ah')]` | text patterns |
| GroupBy `filter` | `df.groupby(k).filter(f)` | conditions on whole groups |

The two `query` lines select the same rows as the two mask lines above them, and `query('Major in [...]')` selects the same rows as `isin`: `query` is simply a more readable spelling. In part 4, `na=False` makes a missing name count as "no match" (see lesson 04, Section 12). Inside `query`, refer to a Python variable with `@`: `limit = 3.5; df.query('GPA > @limit')`.

> **Look out.** In masks, wrap every condition in brackets and use `&`, `|`, `~`; without the brackets, Python's operator order raises an error or selects the wrong rows. Inside a `query` string it is the other way round: there you write the words `and`, `or`, `not`.

**Read more:** [Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html) (Pandas user guide: Boolean indexing, `isin`, `query`)

## 3 · Merging and joining

### 3.1 · `pd.merge`: SQL-style joins

`merge` puts together the rows of two tables that share the same value in a **key** column, as a database `JOIN` does. The signature is `pd.merge(left, right, how='inner', on=None, left_on=None, right_on=None)`. In the slides' example, the left table has 5 students with `Id` 1 to 5, and the right table has 4 rows with `Id` 1 to 4.

```python run
import pandas as pd

d1 = {'Id': [1, 2, 3, 4, 5],
      'Name': ['Rama', 'Amjad', 'Rahaf', 'Bashar', 'Raghad'],
      'Major': ['CIS', 'SE', 'SE', 'CIS', 'CIS']}
d2 = {'Id': [1, 2, 3, 4],
      'Course': ['PDS', 'Big Data', 'OOP', 'PDS'],
      'Grade': [88, 75, 91, 64]}
left = pd.DataFrame(d1)      # 5 rows, Id 1-5
right = pd.DataFrame(d2)     # 4 rows, Id 1-4

print(pd.merge(left, right, on=['Id']))                 # inner: only matching rows
print(pd.merge(left, right, on=['Id'], how='left'))     # all left rows
print(pd.merge(left, right, on=['Id'], how='right'))    # all right rows
print(pd.merge(left, right, on=['Id'], how='outer'))    # all rows from both
```

Student 5 (Raghad) has no row in `right`. The inner and right joins leave her out; the left and outer joins keep her, with `NaN` for `Course` and `Grade`. Because every `Id` in `right` also appears in `left`, the right join gives the same rows as the inner join here. The picture shows the general case, where each table has a key the other lacks.

![Two small tables joined on the name column in three ways. The inner join keeps only names found in both. The left join keeps every row of the left table. The outer join keeps every row of both. Missing cells are shown as NaN.](figures/merge.svg)

<p class="caption">Rows without a partner are dropped by an inner join and kept, with NaN in the gaps, by a left, right or outer join.</p>

| `how` | Rows kept | Unmatched cells |
|---|---|---|
| `'inner'` (default) | keys found in **both** tables | — |
| `'left'` | every row of the left table | `NaN` in the right table's columns |
| `'right'` | every row of the right table | `NaN` in the left table's columns |
| `'outer'` | every row of both tables | `NaN` on both sides |

Two side effects to expect: a whole-number column that receives a `NaN` becomes a float column (`Grade` 88 becomes 88.0), and an outer join sorts the result by key.

### 3.2 · Different key names and overlapping columns

```python run
import pandas as pd

students = pd.DataFrame({'Id': [1, 2, 3], 'Name': ['Rama', 'Amjad', 'Rahaf'], 'Year': [3, 1, 4]})
grades = pd.DataFrame({'student_id': [1, 2, 3], 'Grade': [88, 75, 91], 'Year': [2024, 2024, 2025]})

joined = pd.merge(students, grades, left_on='Id', right_on='student_id')   # different key names
print(joined)

joined = pd.merge(students, grades, left_on='Id', right_on='student_id',
                  suffixes=('_study', '_exam'))                             # clearer suffixes
print(joined.columns.tolist())
```

When the key has a different name in each table, use `left_on` and `right_on`. When both tables have a column with the same name that is **not** the key (here `Year`), the result gets two columns, `Year_x` and `Year_y`; `suffixes=` gives them meaningful names.

:::challenge title="How many rows?"
The left table has the keys `A, B, C`. The right table has the keys `B, C, C, D`. How many rows does each join give?

1. `how="inner"`
2. `how="left"`
3. `how="outer"`

```python run
import pandas as pd

left = pd.DataFrame({"key": ["A", "B", "C"], "x": [1, 2, 3]})
right = pd.DataFrame({"key": ["B", "C", "C", "D"], "y": [10, 20, 30, 40]})

for how in ("inner", "left", "outer"):
    print(how, "->", len(pd.merge(left, right, on="key", how=how)), "rows")
```
---
1. **3 rows.** B matches once and C matches twice. A and D have no partner and are dropped.
2. **4 rows.** The 3 matches, plus A with `NaN` for `y`.
3. **5 rows.** The 3 matches, plus A, plus D.

The surprise is C. The left table has one C row, but the result has two, because the key is repeated on the right. **A merge can increase the number of rows.** This is the slides' warning: always check the shape of the result.
:::

### 3.3 · A real case: grades and course titles

`enrollments.csv` holds grades with a course code; `courses.json` holds the title of each course. The codes look identical to a person, but one file stores them as numbers and the other as text.

```python run
import pandas as pd

enrollments = pd.read_csv("data/enrollments.csv")
courses = pd.read_json("data/courses.json", dtype={"code": str})

print(enrollments["course_code"].dtype, "|", courses["code"].dtype)
try:
    pd.merge(enrollments, courses, left_on="course_code", right_on="code")
except ValueError as err:
    print("ValueError:", str(err)[:70], "...")

enrollments["course_code"] = enrollments["course_code"].astype(str)   # make the types agree
full = pd.merge(enrollments, courses, left_on="course_code", right_on="code", how="left")
print(len(enrollments), "rows before,", len(full), "rows after")
print("grades without a course title:", full["title"].isnull().sum())
full[["student_id", "title", "semester", "grade"]].head()
```

> **Look out: three checks for every merge.**
> - **Types.** The key columns must have the same type. Text against numbers either fails, as above, or silently matches nothing.
> - **Row count.** Compare `len()` (or `.shape`) before and after. More rows than expected means a key is repeated where you assumed it was unique.
> - **Unmatched rows.** After a left join, count the `NaN`s in a column that came from the right table.
>
> Pandas can do the second and third checks for you: `validate="many_to_one"` raises `MergeError` if a key repeats in the right table, and `indicator=True` adds a `_merge` column saying `both`, `left_only` or `right_only` for every row. Read more: [pandas.merge](https://pandas.pydata.org/docs/reference/api/pandas.merge.html).

```python run
import pandas as pd

enrollments = pd.read_csv("data/enrollments.csv")
courses = pd.read_json("data/courses.json", dtype={"code": str})
enrollments["course_code"] = enrollments["course_code"].astype(str)

full = pd.merge(enrollments, courses, left_on="course_code", right_on="code",
                how="left", validate="many_to_one", indicator=True)
print(full["_merge"].value_counts())
```

:::exercise id=q3 title="Average grade per course title"
Complete `average_by_title(enrollments, courses)`. `enrollments` has the columns `course_code` and `grade`; `courses` has `code` and `title`. Both code columns are already text. Return a **Series** of the mean grade for each course title, indexed by title.

```python
import pandas as pd

def average_by_title(enrollments, courses):
    joined = ...
    return ...

e = pd.DataFrame({"course_code": ["1", "1", "2"], "grade": [80, 60, 90]})
c = pd.DataFrame({"code": ["1", "2"], "title": ["ML", "OOP"]})
print(average_by_title(e, c))
```

```python check
import pandas as pd
e = pd.DataFrame({"course_code": ["1", "1", "2", "2", "2"], "grade": [80, 60, 90, 70, 50]})
c = pd.DataFrame({"code": ["1", "2", "3"], "title": ["ML", "OOP", "Big Data"]})
r = average_by_title(e, c)
assert isinstance(r, pd.Series), "return a Series (select the grade column before taking the mean)"
assert round(float(r["ML"]), 2) == 70.0 and round(float(r["OOP"]), 2) == 70.0, f"wrong means: {r.to_dict()}"
assert "Big Data" not in r.index or pd.isna(r["Big Data"]), "a course with no grades has no mean"
```
:::

**Read more:** [Merge, join, concatenate and compare](https://pandas.pydata.org/docs/user_guide/merging.html) (Pandas user guide); [Combining Datasets: Merge and Join](https://jakevdp.github.io/PythonDataScienceHandbook/03.07-merge-and-join.html) (textbook)

## 4 · Concatenation

### 4.1 · `pd.concat`: stacking tables

`merge` matches rows by key. `concat` simply **stacks** tables, one under the other or side by side. Its signature is `pd.concat(objs, axis=0, join='outer', ignore_index=False, keys=None)`.

![Two small tables, left and right. pd.concat stacks them as four rows with the index 0, 1, 0, 1. With axis=1 they are placed side by side and matched on the index.](figures/concat.svg)

<p class="caption"><code>axis=0</code> adds rows, like SQL <code>UNION</code>; <code>axis=1</code> adds columns, matched on the row index.</p>

```python run
import pandas as pd

left = pd.DataFrame({'Id': [1, 2], 'Name': ['Rama', 'Amjad']})
right = pd.DataFrame({'Id': [3, 4], 'Name': ['Rahaf', 'Bashar']})

print(pd.concat([left, right]))                              # vertical: index 0, 1, 0, 1
print(pd.concat([left, right], keys=['Group1', 'Group2']))   # a label per source table
print(pd.concat([left, right], ignore_index=True))           # a fresh index 0..3
print(pd.concat([left, right], axis=1))                      # horizontal: side by side
```

`keys=` adds an outer level to the index that records which table each row came from: a hierarchical index. `ignore_index=True` throws the old labels away and numbers the rows from 0. Without either, the labels repeat, and `df.loc[0]` would return two rows.

### 4.2 · Columns that do not match: `join`

`concat` lines columns up by **name**. A column that exists in only one table is filled with `NaN` for the rows of the other, unless you ask for the shared columns only.

```python run
import pandas as pd

a = pd.DataFrame({'Name': ['Rama'], 'GPA': [3.0]})
b = pd.DataFrame({'Name': ['Hiba'], 'GPA': [3.85], 'Bonus': [5]})

print(pd.concat([a, b], ignore_index=True))                 # join='outer' (default): every column
print(pd.concat([a, b], ignore_index=True, join='inner'))   # only the columns both tables have
```

> **Look out.** Use `ignore_index=True` after stacking rows unless the old labels mean something; duplicate labels cause confusing results later. And do not call `concat` inside a loop to add one row at a time: collect the pieces in a list and call `concat` once at the end.

:::exercise id=q4 title="Combine two sections"
`a` and `b` are the class lists of two sections. Complete `combine_sections(a, b)` so that it returns one table with the rows of `a` followed by the rows of `b`, a fresh index `0, 1, 2, …`, and **only the columns that both tables have**.

```python
import pandas as pd

def combine_sections(a, b):
    return pd.concat([a, b])

s1 = pd.DataFrame({"Name": ["Rama", "Amjad"], "GPA": [3.0, 2.45]})
s2 = pd.DataFrame({"Name": ["Hiba"], "GPA": [3.85], "Bonus": [5]})
print(combine_sections(s1, s2))
```

```python check
import pandas as pd
s1 = pd.DataFrame({"Name": ["Rama", "Amjad"], "GPA": [3.0, 2.45], "Room": ["A", "A"]})
s2 = pd.DataFrame({"Name": ["Hiba", "Omar"], "GPA": [3.85, 3.1], "Bonus": [5, 0]})
r = combine_sections(s1, s2)
assert isinstance(r, pd.DataFrame) and len(r) == 4, "all four students should be in the result"
assert list(r.index) == [0, 1, 2, 3], f"the index should be 0, 1, 2, 3; got {list(r.index)}"
assert list(r.columns) == ["Name", "GPA"], f"keep only the shared columns; got {list(r.columns)}"
assert r["Name"].tolist() == ["Rama", "Amjad", "Hiba", "Omar"], "rows of a first, then b"
```
:::

**Read more:** [Merge, join, concatenate and compare](https://pandas.pydata.org/docs/user_guide/merging.html) (Pandas user guide)

## 5 · Time series and dates

### 5.1 · Python's `datetime`

Python's standard `datetime` module represents a moment in time. `strftime` ("string from time") formats it as text, using codes that start with `%`.

```python run
import datetime

x = datetime.datetime.now()
print(x.year)
print(x.strftime("%A"))           # weekday name
print(x.strftime("%B %d, %Y"))    # e.g. November 23, 2026
print(x.strftime("%x"))           # local date format
print(x.strftime("%c"))           # full local date and time

y = datetime.datetime(2020, 5, 17, 15, 30)    # a specific moment: year, month, day, hour, minute
print(y, "|", y.strftime("%A %d %B %Y"))
```

| Code | Meaning | Example |
|---|---|---|
| `%A` | full weekday name | Wednesday |
| `%d` | day of the month, 01–31 | 31 |
| `%B` | full month name | December |
| `%Y` | four-digit year | 2025 |
| `%x` / `%X` | local date / local time | 12/31/25 / 17:41:00 |
| `%c` | full local date and time | Wed Dec 31 17:41:00 2025 |

### 5.2 · Ranges of dates: `pd.date_range`

`pd.date_range` builds a regular sequence of timestamps: a start, then either an end or a number of `periods`, and a frequency `freq`. It is the usual way to create the time index of financial or sensor data.

```python run
import pandas as pd

print(pd.date_range("11:00", "13:30", freq="30min").time)     # times every 30 minutes
print(pd.date_range('1/1/2011', periods=5))                   # 5 days (daily by default)
print(pd.date_range('1/1/2011', periods=5, freq='D'))         # the same, explicitly daily
print(pd.date_range('2020-01-01', periods=12, freq='ME'))     # month ends
print(pd.date_range('2020-01-01', periods=3, freq='W'))       # weekly (Sundays)
print(pd.date_range('2020-01-01', periods=3, freq='h'))       # hourly
```

| `freq` | Meaning |
|---|---|
| `'D'` | daily |
| `'W'` | weekly |
| `'ME'` | month end |
| `'QE'` | quarter end |
| `'YE'` | year end |
| `'h'` | hourly |
| `'min'` | every minute |
| `'s'` | every second |

> **Side note: frequency codes.** The slide says `'M'` = month end, `'H'` = hourly, `'T'` = minute and `'S'` = second. Current Pandas uses `'ME'`, `'h'`, `'min'` and `'s'`, and likewise `'YE'` for `'Y'`/`'A'` and `'QE'` for `'Q'`. The old spellings warn in Pandas 2.2 and raise `ValueError` in Pandas 3, in `date_range` and in `resample` alike; the new ones need Pandas 2.2 or newer (check `pd.__version__`). Read more: [Time series, section "Offset aliases"](https://pandas.pydata.org/docs/user_guide/timeseries.html).

> **Beyond the slides: dates in a real file.** A date read from a CSV file is **text** until you convert it with `pd.to_datetime`. After that, the `.dt` accessor gives its parts (`.dt.month`, `.dt.day_name()`), and with the dates as the index, `resample('ME')` groups the rows by month, like a `groupby` for time. Dates written day first, as in `25/04/2025`, need `pd.to_datetime(s, dayfirst=True)` (or `format="%d/%m/%Y"`); otherwise Pandas reads month first and fails or, when every day is 12 or less, silently swaps day and month. **Read more:** [Working with Time Series](https://jakevdp.github.io/PythonDataScienceHandbook/03.11-working-with-time-series.html) (textbook); [Time series](https://pandas.pydata.org/docs/user_guide/timeseries.html) (Pandas user guide)

```python run
import pandas as pd

sales = pd.read_csv("data/sales_2025.csv")
print(sales["date"].dtype)                          # text
sales["date"] = pd.to_datetime(sales["date"])
print(sales["date"].dtype)                          # real dates

sales["revenue"] = sales["units"] * sales["unit_price"]
sales["weekday"] = sales["date"].dt.day_name()
monthly = sales.set_index("date")["revenue"].resample("ME").sum()
print(monthly.round(0).head(4))
```

:::exercise id=q7 title="Revenue per month"
`sales` has the columns `date` (as text), `units` and `unit_price`. Complete `monthly_revenue(sales)` so that it returns a Series of the total revenue (`units * unit_price`) for **each month**, indexed by the month-end dates. The starter gives one value per **day**.

```python
import pandas as pd

def monthly_revenue(sales):
    df = sales.copy()
    df["revenue"] = df["units"] * df["unit_price"]
    return df.groupby("date")["revenue"].sum()

demo = pd.read_csv("data/sales_2025.csv")
print(monthly_revenue(demo).round(0).head())
```

```python check
import pandas as pd
d = pd.DataFrame({"date": ["2025-01-05", "2025-02-10", "2025-02-11"],
                  "units": [1, 2, 3], "unit_price": [100.0, 100.0, 100.0]})
r = monthly_revenue(d)
assert isinstance(r, pd.Series), "return a Series"
assert isinstance(r.index, pd.DatetimeIndex), "the index should hold real dates: convert with pd.to_datetime"
assert len(r) == 2, f"two months (January and February), one value each; got {len(r)} values"
assert [str(x.date()) for x in r.index] == ["2025-01-31", "2025-02-28"], "index by month-end dates: resample('ME')"
assert r.tolist() == [100.0, 500.0], f"January 100, February 200 + 300 = 500; got {r.tolist()}"
```
:::

## 6 · Timedelta: durations

A **Timedelta** is a duration: a difference between two moments. It can be positive or negative and is shown in days, hours, minutes and seconds. There are three ways to create one, and all give the same kind of object.

```python run
import pandas as pd

print(pd.Timedelta('2 days 2 hours 15 minutes 30 seconds'))   # 1. from text
print(pd.Timedelta(6, unit='h'))                              # 2. a number with a unit: 6 hours
print(pd.Timedelta(30, unit='min'))                           #    30 minutes
print(pd.Timedelta(days=2, hours=5, minutes=30))              # 3. keyword arguments
```

The real use is **arithmetic with dates**.

```python run
import pandas as pd

s = pd.Series(pd.date_range('2020-1-1', periods=3, freq='D'))
td = pd.Series([pd.Timedelta(days=i) for i in range(3)])
df = pd.DataFrame(dict(A=s, B=td))

df['C'] = df['A'] + df['B']     # datetime + timedelta = datetime
df['D'] = df['C'] - df['B']     # datetime - timedelta = datetime
df['E'] = df['C'] - df['A']     # datetime - datetime  = timedelta
print(df)
print(df.dtypes)
```

| Operation | Result |
|---|---|
| datetime + timedelta | datetime |
| datetime − timedelta | datetime |
| datetime − datetime | timedelta |

> **Side note: the minute unit.** The slide says `pd.Timedelta(30, unit='T')`. Current Pandas has removed `'T'` (it warns in 2.2 and fails in 3): write `unit='min'`. The other units are `'D'` (days), `'h'` (hours), `'s'` (seconds), `'ms'` (milliseconds) and `'us'` (microseconds). Read more: [Time deltas](https://pandas.pydata.org/docs/user_guide/timedeltas.html).

:::challenge title="What type comes out?"
`start` and `end` are dates (`datetime64`), and `week = pd.Timedelta(days=7)`. What is the type of each result?

1. `end - start`
2. `start + week`
3. `(end - start) > week`
---
1. A **Timedelta** (a duration).
2. A **datetime**: a moment one week after `start`.
3. A **bool**: Timedeltas can be compared like numbers. On whole columns, this gives a Boolean mask, so you can count or select the rows that took longer than a week.
:::

:::exercise id=q5 title="Late submissions"
`df` has two date columns, `deadline` and `submitted`. Complete `count_late(df)` so that it returns the **number of rows submitted after the deadline**. Use date arithmetic: a positive Timedelta means late.

```python
import pandas as pd

def count_late(df):
    delay = ...                  # submitted minus deadline, one Timedelta per row
    return ...

demo = pd.DataFrame({
    "deadline": pd.to_datetime(["2025-03-01 23:59", "2025-03-01 23:59", "2025-03-08 23:59"]),
    "submitted": pd.to_datetime(["2025-03-01 20:00", "2025-03-02 09:15", "2025-03-09 00:30"]),
})
print(count_late(demo))
```

```python check
import pandas as pd
d = pd.DataFrame({"deadline": pd.to_datetime(["2025-03-01 23:59"] * 4 + ["2025-03-08 23:59"]),
                  "submitted": pd.to_datetime(["2025-03-01 20:00", "2025-03-02 09:15", "2025-03-01 23:59",
                                               "2025-02-28 10:00", "2025-03-09 00:30"])})
r = count_late(d)
assert r is not Ellipsis and r is not None, "return a number"
assert int(r) == 2, f"two submissions are late (on time exactly at the deadline is not late); got {r}"
```
:::

## 7 · Categorical data

### 7.1 · Why categories?

A column such as `Major` repeats a few values many times. Stored as text, every row keeps its own copy of the string. A **categorical** column stores the list of distinct values once and, for each row, only a small integer code pointing into that list. That saves memory, and it also allows an **order** (small < medium < large) that plain text does not have. Typical uses: gender, country, course codes, ratings, sizes.

```python run
import pandas as pd

cat_ser = pd.Series(["a", "b", "c", "a"], dtype="category")   # 1. with dtype="category"
print(cat_ser)

cat1 = pd.Categorical(['a', 'b', 'c', 'a', 'b', 'c'])         # 2. with the constructor
print(cat1)
print(cat1.codes)                                             # the small integers actually stored

cat2 = pd.Categorical(['a', 'b', 'c', 'a', 'b', 'c'],         # 3. with an ORDER
                      categories=['c', 'b', 'a'], ordered=True)
print(cat2)
print(cat2.min(), cat2.max())                                 # c is "smallest" in this order
```

```python run
import pandas as pd

majors = pd.read_csv("data/students1.csv")["Major"]
as_text = majors.memory_usage(deep=True)
as_cat = majors.astype("category").memory_usage(deep=True)
print(as_text, "bytes as text,", as_cat, "bytes as category")
```

On 16 rows the saving is small; on a million rows with four majors it is large.

### 7.2 · Working with categories: `.cat`

A categorical column has a `.cat` accessor, as a text column has `.str`.

```python run
import pandas as pd

df = pd.DataFrame({'cat': pd.Series(["a", "b", "c", "a"], dtype="category")})

print(df['cat'].cat.categories)                          # the list of categories
print(df['cat'].cat.add_categories(['d']).cat.categories)  # a new, still unused, category
print(df['cat'].cat.remove_categories('a'))              # values 'a' become NaN
print(df['cat'].cat.rename_categories({'a': 'A'}))       # rename a category
print(df.describe())                                     # count, unique, top, freq
```

| Operation | Effect |
|---|---|
| `.cat.categories` | list all categories |
| `.cat.add_categories(['new'])` | add a category (no values yet) |
| `.cat.remove_categories('old')` | remove a category; its values become `NaN` |
| `.cat.rename_categories({'a': 'A'})` | rename categories |

When you group or pivot by a categorical column, pass `observed=True`, for example `df.groupby('major', observed=True)['gpa'].mean()`. It shows only the categories that occur, which is the Pandas 3 default, and it avoids a `FutureWarning` in Pandas 2.2.

### 7.3 · Ordered categories

With `ordered=True`, comparisons and sorting follow the order you gave, not the alphabet.

```python run
import pandas as pd

sizes = pd.Series(['medium', 'large', 'small', 'medium'])
order = pd.CategoricalDtype(['small', 'medium', 'large'], ordered=True)
sizes = sizes.astype(order)

print(sizes.sort_values().tolist())        # small, medium, medium, large (alphabet would put large first)
print((sizes > 'small').tolist())          # comparisons use the order
print(sizes.max())
```

> **Side note: values outside the list.** The slide says that in `pd.Categorical(['a', 'b', 'c', 'a', 'b', 'c', 'd'], categories=['c', 'b', 'a'], ordered=True)` the `'d'` "becomes NaN". Pandas 2.2 (this browser) does that silently; current Pandas (3.0) warns (`Pandas4Warning`), and a future version will raise an error. Check first with `s.isin(categories)`; if you really want such values to become missing, say so explicitly: `s.where(s.isin(categories)).astype(order)`. Read more: [Categorical data](https://pandas.pydata.org/docs/user_guide/categorical.html).

:::exercise id=q6 title="Sizes in their natural order"
Complete `size_order(s)` so that it returns the Series `s` of T-shirt sizes converted to an **ordered** categorical with the order `S < M < L < XL`, and **sorted** from smallest to largest.

```python
import pandas as pd

def size_order(s):
    return s.sort_values()

demo = pd.Series(["L", "S", "XL", "M", "S"])
print(size_order(demo))
```

```python check
import pandas as pd
r = size_order(pd.Series(["L", "S", "XL", "M", "S", "L"]))
assert isinstance(r, pd.Series), "return a Series"
assert isinstance(r.dtype, pd.CategoricalDtype) and r.dtype.ordered, "convert to an ORDERED categorical"
assert list(r.cat.categories) == ["S", "M", "L", "XL"], f"categories should be S, M, L, XL in that order; got {list(r.cat.categories)}"
assert r.tolist() == ["S", "S", "M", "L", "L", "XL"], f"sort by the size order, not the alphabet; got {r.tolist()}"
```
:::

**Read more:** [Categorical data](https://pandas.pydata.org/docs/user_guide/categorical.html) (Pandas user guide)

## 8 · Visualisation

### 8.1 · `df.plot`: Matplotlib in one call

Every DataFrame and Series has a `.plot` attribute that draws with **Matplotlib**. The default is a line plot; `df.plot.<kind>()` chooses another kind. The slides' example: two columns of random integers over ten days.

```python run
import pandas as pd
import matplotlib.pyplot as plt
from numpy import random

random.seed(1)
df = pd.DataFrame(random.randint(1, 100, size=(10, 2)),
                  index=pd.date_range('1/1/2020', periods=10),
                  columns=['A', 'B'])

df.plot(title="line (default): trends over time")
df.plot.bar(stacked=True, title="stacked bars: composition")
plt.show()
```

```python run
import pandas as pd
import matplotlib.pyplot as plt
from numpy import random

random.seed(1)
df = pd.DataFrame(random.randint(1, 100, size=(10, 2)),
                  index=pd.date_range('1/1/2020', periods=10),
                  columns=['A', 'B'])

fig, axes = plt.subplots(2, 3, figsize=(10, 6))
df.plot.barh(stacked=True, ax=axes[0, 0], title="barh", legend=False)
df.plot.scatter(x='A', y='B', ax=axes[0, 1], title="scatter")
df['A'].plot.pie(ax=axes[0, 2], title="pie (column A)", labels=None)
df.plot.box(ax=axes[1, 0], title="box")
df.plot.area(ax=axes[1, 1], title="area", legend=False)
df.plot.hist(bins=10, alpha=0.6, ax=axes[1, 2], title="hist")
fig.tight_layout()
plt.show()
```

| Kind | Call | Shows |
|---|---|---|
| line | `df.plot()` / `df.plot.line()` | trends over time |
| bar / barh | `df.plot.bar()`, `df.plot.barh()`; `stacked=True` | comparing categories; composition |
| scatter | `df.plot.scatter(x='A', y='B')` | the relationship between two columns |
| pie | `df.plot.pie(subplots=True)` | proportions (one pie per column) |
| box | `df.plot.box()` | distribution: median, quartiles, outliers |
| hist | `df.plot.hist(bins=10)` | how often values fall in each range |
| area | `df.plot.area()` | stacked totals over time |

The second example puts six plots on one figure: `plt.subplots(2, 3)` creates a grid of axes, and `ax=` tells each Pandas plot where to draw. The slides' `df.plot.pie(subplots=True)` draws one pie per column in a figure of its own.

### 8.2 · A plot from real data

```python run
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/students1.csv")
df.groupby('Major')['GPA'].mean().sort_values().plot.barh(title="Mean GPA by major")
plt.xlabel("GPA")
plt.show()
```

> **Look out.** Pandas plotting is a thin wrapper around Matplotlib, so all Matplotlib functions (`plt.xlabel`, `plt.title`, `plt.savefig`) work on the result. In a script, call `plt.show()` to display the figure; in Jupyter, plots appear automatically (older notebooks write `%matplotlib inline` for this). For publication-quality or interactive plots, Seaborn and Plotly build on the same ideas.

**Read more:** [Chart visualization](https://pandas.pydata.org/docs/user_guide/visualization.html) (Pandas user guide)

## 9 · IO tools: reading and writing files

### 9.1 · Reading a CSV file

`pd.read_csv` has many parameters. The slides show how to rename the columns as they are read and fix their types.

```python run
import pandas as pd
import numpy as np

df = pd.read_csv("data/students1.csv")
print(df.columns.tolist())

df = pd.read_csv("data/students1.csv", header=0,                        # row 0 holds the old names...
                 names=['name', 'major', 'age', 'year', 'gpa', 'rank'])  # ...replace them with these
print(df.columns.tolist())

df = pd.read_csv("data/students1.csv", header=0,
                 names=['name', 'major', 'age', 'year', 'gpa', 'rank'],
                 dtype={'gpa': np.float64})                              # force a column's type

# old (slides): df.major = major_cat
df['major'] = pd.Categorical(df['major'], categories=pd.unique(df['major']))   # categories in order of appearance
print(df.dtypes)
```

```python run
import pandas as pd

small = pd.read_csv("data/students1.csv", usecols=['Name', 'GPA'], nrows=3)   # only some columns and rows
print(small)

by_name = pd.read_csv("data/students1.csv", index_col='Name')                 # a column as the row index
print(by_name.loc['Hiba Khalil', 'GPA'])
```

| `read_csv` parameter | Meaning |
|---|---|
| `header` | the row number that holds the column names |
| `names` | your own list of column names |
| `dtype` | a dictionary of column types |
| `index_col` | which column becomes the row index |
| `usecols` | read only these columns |
| `nrows` | read only this many rows |
| `na_values` | extra text to read as missing, such as `["unknown"]` |
| `parse_dates` | columns to read as dates |

> **Side note: assigning a column.** The slide says `df.major = major_cat`. That works only because `major` already exists; `df.major_code = …` with a new name creates a Python attribute, **not** a column (Pandas only prints a `UserWarning`). Always write `df['col'] = …`, as above. Read more: [Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html).

> **Look out.** Always check `df.dtypes` after reading a file. A number column read as text, or a date read as text, gives wrong or failing calculations later, often without an error message.

> **Beyond the slides: fixing types while reading.** Most type surprises can be fixed in the `read_csv` call itself. `na_values=["unknown"]` turns a marker word into `NaN`, so the column is numeric straight away; `dtype={"Year": "Int64"}` keeps whole numbers whole even with gaps (shown as `<NA>`); `parse_dates=["date"]` reads dates as dates. For IDs and codes with leading zeros, use `dtype={"student_id": str}`. Read more: [pandas.read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html).

```python run
import pandas as pd

print(pd.read_csv("data/students.csv", na_values=["unknown"])["gpa"].dtype)
print(pd.read_csv("data/students1.csv", dtype={"Year": "Int64"})["Year"].tolist()[:5])
print(pd.read_csv("data/sales_2025.csv", parse_dates=["date"])["date"].dtype)
```

### 9.2 · Writing files

The `to_...` methods mirror the `read_...` functions. With a file name, such as `df.to_csv("output.csv", index=False)`, they write a file; without one, `to_csv` and `to_json` return the text, which lets you see exactly what would be written.

```python run
import io
import pandas as pd

df = pd.read_csv("data/students1.csv").head(3)

text = df.to_csv(index=False)        # what df.to_csv("output.csv", index=False) would write
print(text)
print(df.to_json(orient="records"))  # one {...} per row; the slides' default (orient="columns") nests by column

back = pd.read_csv(io.StringIO(text))       # read the text back, as if from a file
print(back.equals(df))                      # True: nothing was lost
```

The slides also show `df.to_excel("output.xlsx", index=False)`. It works on your own computer once the `openpyxl` package is installed (`pip install openpyxl`); it is not run in this browser tutorial.

```python
df.to_excel("output.xlsx", index=False)    # needs: pip install openpyxl
```

| Format | Read | Write |
|---|---|---|
| CSV | `pd.read_csv()` | `df.to_csv()` |
| Excel | `pd.read_excel()` | `df.to_excel()` |
| JSON | `pd.read_json()` | `df.to_json()` |
| SQL | `pd.read_sql()` | `df.to_sql()` |
| Parquet, HDF5, HTML, … | `pd.read_parquet()`, … | `df.to_parquet()`, … |

> **Look out.** Write CSV and Excel files with `index=False` unless the index carries information. Otherwise the row numbers 0, 1, 2, … are saved as an extra unnamed column, which appears as `Unnamed: 0` when you read the file back.

**Read more:** [pandas.read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) (Pandas reference)

## 10 · Beyond the slides: pivot tables

> **Beyond the slides: pivot tables.** The course syllabus lists pivot tables, which the slides mention only as "reshaping and pivoting". A pivot table is a grouping by **two** columns shown as a grid: one key down the rows (`index=`), the other across the columns (`columns=`), and a summary of the matching rows in each cell (`aggfunc=`). `sales.pivot_table(values='revenue', index='city', columns='product', aggfunc='sum')` gives the same grid as `sales.groupby(['city', 'product'])['revenue'].sum().unstack()`, in a form that says directly what goes where. The default `aggfunc` is the **mean**, so write `aggfunc='sum'` for totals and counts. **Read more:** [Pivot Tables](https://jakevdp.github.io/PythonDataScienceHandbook/03.09-pivot-tables.html) (textbook); [Reshaping and pivot tables](https://pandas.pydata.org/docs/user_guide/reshaping.html) (Pandas user guide)

![A long table with one row per city and product is turned into a wide grid with one row per city and one column per product.](figures/pivot.svg)

<p class="caption">Long on the left, wide on the right. Each cell of the grid is the total of the rows with that city and that product.</p>

```python run
import pandas as pd

sales = pd.read_csv("data/sales_2025.csv")
sales["revenue"] = sales["units"] * sales["unit_price"]

sales.pivot_table(values="revenue", index="city", columns="product",
                  aggfunc="sum", margins=True, margins_name="Total").round(0)
```

:::exercise id=q8 title="Units sold: city by product"
Complete `units_grid(sales)` so that it returns a pivot table with one row per `city`, one column per `product`, and the **total** `units` in each cell. A city that never sold a product should show `0`, not `NaN`. The starter uses the default `aggfunc`.

```python
import pandas as pd

def units_grid(sales):
    return sales.pivot_table(values="units", index="city", columns="product")

demo = pd.read_csv("data/sales_2025.csv")
units_grid(demo)
```

```python check
import pandas as pd
d = pd.DataFrame({"city": ["Amman", "Amman", "Irbid", "Amman", "Irbid"],
                  "product": ["Laptop", "Phone", "Laptop", "Laptop", "Laptop"],
                  "units": [3, 5, 2, 1, 7]})
r = units_grid(d)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert sorted(r.index) == ["Amman", "Irbid"] and sorted(r.columns) == ["Laptop", "Phone"], "rows are cities, columns are products"
assert r.loc["Amman", "Laptop"] == 4, f"Amman sold 3 + 1 laptops; got {r.loc['Amman', 'Laptop']} (the default aggfunc is the mean)"
assert r.loc["Irbid", "Laptop"] == 9 and r.loc["Amman", "Phone"] == 5
assert r.loc["Irbid", "Phone"] == 0, "Irbid sold no phones: show 0 (fill_value=0)"
```
:::

## 11 · Summary and key takeaways

The slides close the Pandas unit with this overview of both weeks.

| Area | What you can now do |
|---|---|
| Foundations | create Series and DataFrames; access, inspect and describe them |
| Statistics | descriptive statistics, correlation, covariance, ranking, `value_counts()` |
| Data cleaning | detect (`isnull`), fill (`fillna`), drop (`dropna`) and replace missing values |
| GroupBy | split-apply-combine: aggregation, transformation, filtration |
| Combining data | `merge()` for SQL-like joins, `concat()` for stacking |
| Time and categories | `datetime`, `date_range`, Timedelta arithmetic, categorical data |
| Visualisation | line, bar, scatter, pie, box, area and histogram via `df.plot` |
| IO tools | read and write CSV, Excel, JSON, SQL, Parquet and more |

The slides' key takeaways that are not repeated in this lesson's Summary below:

- Pandas is built on NumPy; use vectorised operations instead of Python `for` loops.
- Master `loc` (labels) and `iloc` (positions): they are the gateway to selecting data.
- Handle missing data early: detect with `isnull()`, then `fillna()`, `dropna()` or `replace()`.
- Practise on real datasets, for example from Kaggle or the UCI repository.

## 12 · Mini project and Project Stage 1

### 12.1 · The slides' mini project

The slides end with a project that uses everything from the two weeks: choose a real dataset and analyse it in five steps.

| Step | Tools |
|---|---|
| 1 · Load and inspect | `read_csv()`, `head()`, `info()`, `describe()`, `shape`, `dtypes` |
| 2 · Clean | `isnull().sum()`, `fillna()`, `dropna()`, `replace()`, fix types |
| 3 · Explore | `groupby()`, `agg()`, `filter()`, `sort_values()`, `value_counts()` |
| 4 · Visualise | `plot.bar()`, `plot.scatter()`, `plot.box()`, `plot.hist()`, `plot.pie()` |
| 5 · Report | findings, key insights, patterns, recommendations |

### 12.2 · Project Stage 1: the EDA deliverable

This is exactly the shape of **Project Stage 1**, due at the end of Week 5: a short **proposal** (your dataset, its source, and the questions you want to answer) and a **working exploratory data analysis (EDA) notebook**. Your notebook should follow the five steps above, each with a sentence of commentary and the code that supports it. Here they are on the course dataset `students.csv`, a messier file than the class list: some GPAs are the word `unknown`, some majors have stray spaces, city names are spelled inconsistently and a few rows are duplicated.

```python run
import pandas as pd
import matplotlib.pyplot as plt

raw = pd.read_csv("data/students.csv")

# 1 Load and inspect
print(raw.shape)
print(pd.DataFrame({"type": raw.dtypes.astype(str), "missing": raw.isnull().sum(), "distinct": raw.nunique()}))
print("duplicate rows:", raw.duplicated().sum())

# 2 Clean (and say what you did)
df = raw.copy()
df["major"] = df["major"].str.strip()
df["city"] = df["city"].str.title()
df["gpa"] = pd.to_numeric(df["gpa"], errors="coerce")   # alternative: read_csv(..., na_values=["unknown"])
df = df.drop_duplicates().reset_index(drop=True)
print(len(raw), "rows ->", len(df), "rows;", df["gpa"].isnull().sum(), "GPAs missing")

# 3 Explore
print(df[["gpa", "credits", "year"]].describe().round(2))
print(df.groupby("major")["gpa"].agg(["count", "mean", "std"]).round(2))
print(df[["gpa", "credits", "year"]].corr().round(2))

# 4 Visualise
df["gpa"].plot.hist(bins=15, title="GPA distribution")
plt.xlabel("GPA")
plt.show()
```

Step 5 is writing. A finding is a sentence with a number in it, for example: "The file has 205 rows, of which 5 are exact duplicates, leaving 200 students." Write three to five findings from the output above, and state every cleaning decision you made and why.

## Summary

- `groupby` splits; then `agg` gives one row per group, `transform` one value per original row, and `filter` keeps or drops whole groups. Pass function names as strings (`'mean'`), use `.size()` for counts, and remember that rows with a missing key are left out unless `dropna=False`.
- Filter rows with masks, `query()`, `isin()`, `.str` conditions, or GroupBy `filter`.
- `pd.merge` joins on a key; `how` decides what happens to rows without a partner. Check key types, the row count and unmatched rows every time (`validate=`, `indicator=True`).
- `pd.concat` stacks tables: `axis=0` for rows, `axis=1` for columns, `ignore_index=True` for a fresh index, `join='inner'` for shared columns only.
- `datetime` and `strftime` for single moments; `pd.date_range` with the new codes `'ME'`, `'h'`, `'min'`, `'s'`; `pd.to_datetime` to convert text and `resample` to summarise by period.
- Timedelta is a duration: datetime − datetime = timedelta; datetime ± timedelta = datetime.
- Categoricals save memory and can carry an order; values outside the categories are lost, so check first.
- `df.plot` and `df.plot.<kind>()` draw with Matplotlib.
- Check `dtypes` after every read (`na_values`, `dtype`, `parse_dates` fix most problems); create columns with `df['col'] = …`; write with `index=False`.
- `pivot_table(..., aggfunc='sum')` is a two-key grouping shown as a grid; write `aggfunc` explicitly.
- Project Stage 1: load, clean, explore, visualise, report, in a notebook with a sentence for every step.
