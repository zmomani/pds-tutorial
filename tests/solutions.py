"""Reference solutions for every exercise, keyed by "<lesson-id>/<exercise-id>".

Used by tests/run_lessons.py to verify that each hidden check passes with a
correct answer (and fails with the untouched starter). Students never see this file
through the site; it lives only in the repository.
"""

SOLUTIONS = {
# ---------------------------------------------------------------- 01
"01-python-1/ex1": """
def honours_pct(pairs):
    return {name: round(g / 4 * 100, 1) for name, g in pairs if g >= 3.0}
""",
"01-python-1/ex2": """
def running_mean(values):
    total, n = 0.0, 0
    for v in values:
        total += v; n += 1
        yield total / n
""",
"01-python-1/ex3": """
def warning_users(path):
    with open(path) as f:
        for line in f:
            if " WARNING " in line:
                yield int(line.split("user=")[1].split()[0])
""",
"01-python-1/ex4": """
def rank(rows):
    return sorted(rows, key=lambda r: (r[1], -r[2], r[0]))
""",
"01-python-1/ex5": """
import csv
def top_per_major(path):
    best = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                g = float(r["gpa"])
            except ValueError:
                continue
            m = r["major"].strip()
            if m not in best or g > best[m][0]:
                best[m] = (g, r["name"])
    return {m: name for m, (gpa, name) in best.items()}
""",
"01-python-1/s21": """
class Countdown:
    def __init__(self, k):
        self.current = k
    def __iter__(self):
        return self
    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value
""",
"01-python-1/s24a": """
import types
cubes = (x**3 for x in range(1, 11))
cube_list = list(cubes)
print(cube_list)
""",
"01-python-1/s24b": """
def emails(names):
    for name in names:
        yield f"{name.lower()}@uop.edu.jo"
""",
# ---------------------------------------------------------------- 02
"02-python-2/ex0": """
def only_even(func):
    def wrapper(n):
        if n % 2 != 0:
            print("odd number, skipped")
            return None
        return func(n)
    return wrapper
""",
"02-python-2/ex1": """
from functools import wraps
def count_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper
""",
"02-python-2/ex2": """
def to_float(s, default=None):
    if s is None:
        return default
    try:
        return float(str(s).replace(",", "."))
    except ValueError:
        return default
""",
"02-python-2/ex3": """
from dataclasses import dataclass
@dataclass
class Course:
    code: str
    title: str
    credits: int
    def __post_init__(self):
        if not (len(self.code) == 6 and self.code.isdigit()):
            raise ValueError("bad code")
        if not 1 <= self.credits <= 6:
            raise ValueError("bad credits")
""",
"02-python-2/ex4": """
from contextlib import contextmanager
_MISSING = object()
@contextmanager
def override(d, key, value):
    old = d.get(key, _MISSING)
    d[key] = value
    try:
        yield
    finally:
        if old is _MISSING:
            d.pop(key, None)
        else:
            d[key] = old
""",
# ---------------------------------------------------------------- 03
# ---------------------------------------------------------------- 04
# ---------------------------------------------------------------- 05
# ---------------------------------------------------------------- 07
"07-json/j1": """
import json

def is_valid_json(text):
    try:
        json.loads(text)
        return True
    except json.JSONDecodeError:
        return False
""",
"07-json/j2": """
import json

def save_movies(movies, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(movies, f, indent=2, ensure_ascii=False)
""",
"07-json/j3": """
import json

def first_friend(json_string):
    data = json.loads(json_string)
    friends = data.get("Friends", [])
    if not friends:
        return ("N/A", "N/A")
    return (friends[0]["name"], friends[0]["hobbies"][0])
""",
"07-json/j4": """
import json

def summarise(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    per_major = {}
    for s in data:
        per_major[s["major"]] = per_major.get(s["major"], 0) + 1
    return {"names": [s["name"] for s in data],
            "average": round(sum(s["gpa"] for s in data) / len(data), 2),
            "above": [s["name"] for s in data if s["gpa"] > 3.5],
            "per_major": per_major,
            "top": max(data, key=lambda s: s["gpa"])["name"]}
""",
"07-json/j5": """
import pandas as pd

def expensive_json(df):
    return df[df["Price"] > 500].to_json(orient="records", indent=4)
""",
"07-json/j6": """
import json
import pandas as pd

def departments_summary(data):
    df = pd.json_normalize(data["departments"])
    df["course_count"] = df["courses"].apply(len)
    return (df[["name", "students", "course_count"]]
            .sort_values("students", ascending=False).reset_index(drop=True))
""",
"07-json/j7": """
import json

def deans_list(students):
    rows = []
    for s in students:
        points = [c["points"] for c in s["courses"]]
        gpa = round(sum(points) / len(points), 2)
        if gpa >= 3.5:
            rows.append({"name": s["name"], "gpa": gpa})
    rows.sort(key=lambda r: r["gpa"], reverse=True)
    return json.dumps(rows, indent=2)
""",
# ---------------------------------------------------------------- 13
"13-sklearn/ex1": """
from sklearn.preprocessing import StandardScaler
def scale_split(X_train, X_test):
    scaler = StandardScaler().fit(X_train)
    return scaler.transform(X_train), scaler.transform(X_test)
""",
"13-sklearn/ex2": """
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression
def make_pipeline():
    pre = ColumnTransformer([("num", StandardScaler(), ["units", "unit_price"]),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), ["product", "city"])])
    return Pipeline([("pre", pre), ("model", LinearRegression())])
""",
"13-sklearn/ex3": """
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
def evaluate(model, X, y):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)
    p = model.fit(X_train, y_train).predict(X_test)
    return {"mae": round(mean_absolute_error(y_test, p), 2),
            "rmse": round(root_mean_squared_error(y_test, p), 2),
            "r2": round(r2_score(y_test, p), 2)}
""",

"03-numpy/n1": """
import numpy as np

def evens(n):
    return np.arange(0, 2 * n, 2)
""",

"03-numpy/n2": """
import numpy as np

def inside(table):
    return table[1:-1, 1:-1].copy()
""",

"03-numpy/n3": """
import numpy as np

def rescale(x):
    return (x - x.min()) / (x.max() - x.min())
""",

"03-numpy/n4": """
import numpy as np

def hardest_exam(scores):
    return scores.mean(axis=0).argmin()
""",

"03-numpy/n5": """
import numpy as np

def row_shares(x):
    totals = x.sum(axis=1, keepdims=True)
    return x / totals
""",

"03-numpy/n6": """
import numpy as np

def count_between(x, low, high):
    return np.sum((x >= low) & (x <= high))
""",

"03-numpy/n7": """
import numpy as np

def ranking(names, totals):
    order = np.argsort(totals)
    return names[order][::-1]
""",

"04-pandas-1/p1": """
import pandas as pd

def add_total(marks):
    out = marks.copy()
    out["Total"] = out["Midterm"] + out["Final"]
    del out["Quiz"]
    return out
""",

"04-pandas-1/p2": """
import pandas as pd

def student_means(marks):
    return marks.mean(axis=1)
""",

"04-pandas-1/p3": """
import pandas as pd

def sort_students(df):
    return df.sort_values(by=["GPA", "Age"], ascending=[False, True])
""",

"04-pandas-1/p4": """
import pandas as pd

def top_in_major(df, major, minimum):
    return df.loc[(df["Major"] == major) & (df["GPA"] >= minimum), ["Name", "GPA"]]
""",

"04-pandas-1/p5": """
import pandas as pd

def add_rank(df):
    out = df.copy()
    out["GPA_Rank"] = out["GPA"].rank(ascending=False, method="min")
    return out
""",

"04-pandas-1/p6": """
import pandas as pd

def tidy_names(df):
    out = df.copy()
    out["Name"] = out["Name"].str.strip().str.upper()
    out["Major"] = out["Major"].str.strip()
    out["NameLength"] = out["Name"].str.len()
    return out
""",

"04-pandas-1/p7": """
import pandas as pd

def fill_missing(df):
    out = df.copy()
    out["GPA"] = out["GPA"].fillna(round(out["GPA"].mean(), 2))
    out["Credits"] = out["Credits"].fillna(out["Credits"].median())
    return out
""",

"05-pandas-2/q1": """
import pandas as pd

def above_major_mean(df):
    major_mean = df.groupby("Major")["GPA"].transform("mean")
    return df[df["GPA"] > major_mean]
""",

"05-pandas-2/q2": """
import pandas as pd

def strong_majors(df):
    return df.groupby("Major").filter(lambda x: len(x) >= 4 and x["GPA"].mean() > 3.0)
""",

"05-pandas-2/q3": """
import pandas as pd

def average_by_title(enrollments, courses):
    joined = pd.merge(enrollments, courses, left_on="course_code", right_on="code")
    return joined.groupby("title")["grade"].mean()
""",

"05-pandas-2/q4": """
import pandas as pd

def combine_sections(a, b):
    return pd.concat([a, b], ignore_index=True, join="inner")
""",

"05-pandas-2/q5": """
import pandas as pd

def count_late(df):
    delay = df["submitted"] - df["deadline"]
    return (delay > pd.Timedelta(0)).sum()
""",

"05-pandas-2/q6": """
import pandas as pd

def size_order(s):
    order = pd.CategoricalDtype(["S", "M", "L", "XL"], ordered=True)
    return s.astype(order).sort_values()
""",

"05-pandas-2/q7": """
import pandas as pd

def monthly_revenue(sales):
    df = sales.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["revenue"] = df["units"] * df["unit_price"]
    return df.set_index("date")["revenue"].resample("ME").sum()
""",

"05-pandas-2/q8": """
import pandas as pd

def units_grid(sales):
    return sales.pivot_table(values="units", index="city", columns="product", aggfunc="sum", fill_value=0)
""",

"06-parallelism/t1": """
def pool_size(n_tasks, cores):
    return max(1, min(n_tasks, cores))
""",

"06-parallelism/t2": """
def drain(tasks):
    results = []
    while True:
        item = tasks.get()
        if item is None:
            break
        results.append(item.upper())
    return results
""",

"06-parallelism/t3": """
def split_tasks(items, n_workers):
    size, extra = divmod(len(items), n_workers)
    out, start = [], 0
    for k in range(n_workers):
        end = start + size + (1 if k < extra else 0)
        out.append(items[start:end])
        start = end
    return out
""",

"06-parallelism/processes_queue": """
import multiprocessing
import workers

def squares_via_processes(numbers):
    q = multiprocessing.Queue()
    procs = [multiprocessing.Process(target=workers.square_to_queue, args=(n, q)) for n in numbers]
    for p in procs:
        p.start()
    pairs = [q.get() for _ in procs]      # read before joining
    for p in procs:
        p.join()
    return dict(pairs)

# ---- checks (do not edit) ----
r = squares_via_processes([2, 3, 7])
assert isinstance(r, dict), "return a dict {n: n * n}"
assert r == {2: 4, 3: 9, 7: 49}, f"expected {{2: 4, 3: 9, 7: 49}}, got {r}"
assert squares_via_processes([10]) == {10: 100}
print("✓ squares_via_processes")
""",

"06-parallelism/totals_async": """
import multiprocessing, time
import workers

def totals_async(sizes):
    with multiprocessing.Pool(processes=2) as pool:
        pending = [pool.apply_async(workers.count_total_quiet, args=(n,)) for n in sizes]
        return [r.get() for r in pending]       # collect inside the with block

# ---- checks (do not edit) ----
t0 = time.perf_counter()
r = totals_async([6, 6])
elapsed = time.perf_counter() - t0
assert r == [15, 15], f"count_total_quiet(6) is 0+1+2+3+4+5 = 15; got {r}"
assert elapsed < 2.2, f"took {elapsed:.1f} s: the tasks ran one after the other (apply?), which takes at least 2.4 s"
assert totals_async([3, 4, 5]) == [3, 6, 10], "return the results in the order of sizes"
print(f"✓ totals_async - {elapsed:.1f} s")
""",

"06-parallelism/starmap_errors": """
import multiprocessing
import workers

def powers(bases, exponent):
    with multiprocessing.Pool(processes=2) as pool:
        return pool.starmap(workers.power, [(b, exponent) for b in bases])

def safe_reciprocals(xs):
    out = []
    with multiprocessing.Pool(processes=2) as pool:
        pending = [pool.apply_async(workers.reciprocal, args=(x,)) for x in xs]
        for r in pending:
            try:
                out.append(r.get())          # the worker's exception is re-raised here
            except ZeroDivisionError:
                out.append(None)
    return out

# ---- checks (do not edit) ----
r = powers([1, 2, 3, 10], 3)
assert isinstance(r, list) and r == [1, 8, 27, 1000], f"expected [1, 8, 27, 1000], got {r}"
assert powers([], 2) == [] and powers([5], 0) == [1]
r = safe_reciprocals([4, 0, 2, 0])
assert r == [0.25, None, 0.5, None], f"expected [0.25, None, 0.5, None], got {r}"
print("✓ powers and safe_reciprocals")
""",

"06-parallelism/futures": """
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import math, sys, time
import workers

def download_all(urls):
    with ThreadPoolExecutor(max_workers=max(1, len(urls))) as ex:
        return list(ex.map(workers.fake_download, urls))

def factorial_sizes(numbers):
    with ProcessPoolExecutor(max_workers=2) as ex:
        return list(ex.map(workers.factorial_digits, numbers))

# ---- checks (do not edit) ----
urls = [f"https://example.org/page{i}" for i in range(6)]
t0 = time.perf_counter()
r = download_all(urls)
elapsed = time.perf_counter() - t0
assert isinstance(r, list) and [u for u, _ in r] == urls, "return one (url, size) per URL, in the order of urls"
assert elapsed < 1.5, f"took {elapsed:.1f} s: the downloads did not overlap (one after the other takes 1.8 s)"
sys.set_int_max_str_digits(0)
nums = [10, 100, 1000, 5000]
assert factorial_sizes(nums) == [len(str(math.factorial(n))) for n in nums], "wrong digit counts"
print(f"✓ download_all ({elapsed:.2f} s) and factorial_sizes")
""",

"06-parallelism/lock_queue": """
import queue, threading, time
from pathlib import Path
import pandas as pd
import workers

def deposit_all(n_threads, n_deposits):
    account = {"balance": 0}
    lock = threading.Lock()

    def deposit():
        for _ in range(n_deposits):
            with lock:
                current = account["balance"]
                time.sleep(0.0001)
                account["balance"] = current + 1

    threads = [threading.Thread(target=deposit) for _ in range(n_threads)]
    for t in threads: t.start()
    for t in threads: t.join()
    return account["balance"]

def count_rows(paths, n_workers=2):
    tasks, results = queue.Queue(), queue.Queue()

    def worker():
        while True:
            path = tasks.get()
            if path is None:
                break
            results.put((Path(path).name, len(pd.read_csv(path))))

    threads = [threading.Thread(target=worker) for _ in range(n_workers)]
    for t in threads: t.start()
    for p in paths: tasks.put(p)
    for _ in threads: tasks.put(None)
    for t in threads: t.join()
    return dict(results.get() for _ in range(results.qsize()))

# ---- checks (do not edit) ----
results = [deposit_all(4, 50) for _ in range(3)]
assert results == [200, 200, 200], f"expected 200 every time, got {results}: protect the read-and-write with a Lock"
paths = workers.make_student_files("data", n_files=4)
before = threading.active_count()
r = count_rows(paths, n_workers=2)
assert r == {p.name: len(pd.read_csv(p)) for p in paths}, f"wrong row counts: {r}"
assert threading.active_count() <= before, "every worker thread must stop (one sentinel per worker)"
print("✓ deposit_all and count_rows", r)
""",

"06-parallelism/load_parallel": """
import multiprocessing
import pandas as pd
import workers

def load_parallel(paths):
    with multiprocessing.Pool(processes=2) as pool:
        frames = pool.map(workers.read_csv_file, paths)
    return pd.concat(frames, ignore_index=True)

# ---- checks (do not edit) ----
paths = workers.make_student_files("data", n_files=4)
r = load_parallel(paths)
expected = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
pd.testing.assert_frame_equal(r, expected)          # same rows, same order, index 0..n-1
print("✓ load_parallel", r.shape)
""",

# ---------------------------------------------------------------- 09
"09-web-scraping/w1": """
import requests, practice_server
practice_server.start()
def report(paths):
    return {p: requests.get("https://shop.test" + p, timeout=5).status_code for p in paths}
""",
"09-web-scraping/w2": """
import requests, practice_server
practice_server.start()
def longest_name():
    users = requests.get("https://shop.test/api/users", timeout=5).json()
    return max(users, key=lambda u: len(u["name"]))["name"]
""",
"09-web-scraping/w3": """
import requests, practice_server
practice_server.start()
def add_student(name, age):
    return requests.post("https://shop.test/api/students", json={"name": name, "age": age}, timeout=5).json()["id"]
""",
"09-web-scraping/w4": """
import requests, practice_server
from pyquery import PyQuery as pq
practice_server.start()
def stock_rows():
    table = pq(requests.get("https://shop.test/stock", timeout=5).text)(".wikitable").eq(0)
    rows = []
    for tr in table("tr").items():
        cells = [td.text() for td in tr("td").items()]
        if cells:
            rows.append(cells)
    return rows
""",
"09-web-scraping/w5": """
import requests, practice_server
from pyquery import PyQuery as pq
practice_server.start()
def cheap(limit):
    titles = []
    for page in (1, 2):
        doc = pq(requests.get("https://shop.test/books", params={"page": page}, timeout=5).text)
        titles += [b.find("h2").text() for b in doc(".book").items() if int(b.find(".price").text()) < limit]
    return titles
""",
"09-web-scraping/w6": """
import requests, practice_server
from urllib.robotparser import RobotFileParser
practice_server.start()
def allowed(path):
    rules = RobotFileParser()
    rules.parse(requests.get("https://shop.test/robots.txt", timeout=5).text.splitlines())
    return rules.can_fetch("*", "https://shop.test" + path)
""",
}
