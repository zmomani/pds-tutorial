# Multithreading and Parallelism

<p class="lesson-intro">Week 6 · Programming for Data Science (606315)</p>

At the end of each semester the Registration Department sends every faculty a CSV file of marks. Loading them one after another means each file waits for the previous one, although the computer has several CPU cores sitting idle and most of the time is spent waiting for the disk or the network. This lesson is about doing several things **at once**: when that helps, when it does not, and how to do it safely in Python.

> **About this lesson.** It follows the Week 6 lecture slides section by section, using their examples, with explanation, diagrams and timing experiments added; threads, `concurrent.futures`, `Queue` and `Lock` also come from the course's threading notebook. Under the code, **Why** gives the reason for a choice, **Look out** warns of a common mistake, and **Old vs new** shows where the slides' form differs from current Python. **Side note** corrects a claim on a slide, and **Beyond the slides** adds a short extra, each with a link.
>
> **Two kinds of code box.** A browser cannot start threads or processes, so most examples here are marked **Colab**: each opens as its own Google Colab notebook (Linux, Python 3.12), which first writes the helper file `workers.py` and the course data next to it, so the snippet runs on its own. The few boxes with **▶ Try it** need no concurrency and run here in the browser, as in the other lessons. The same material also exists as Codespaces notebooks: [week06-parallelism](https://github.com/zmomani/pds-606315/tree/main/week06-parallelism).
>
> **Timings.** Colab machines vary, so treat every time in the text as approximate: the *pattern* (no faster, about half, about the time of one task) is what to look for.

## 1 · What is multiprocessing?

**Multiprocessing** is a system's ability to run more than one process at the same time: an application is divided into smaller, independent routines, and the operating system places them on different CPU **cores**. A modern laptop has 4, 8 or 16 cores; a free Colab machine usually has 2. A plain Python script uses one of them.

Why data scientists care (slide 4):

- **faster data loading**, by reading many files or API responses at once;
- **near-linear speed-up** for CPU-bound work (maths, feature engineering, model training) as you add cores;
- **larger datasets** processed in the same time.

Typical uses: loading many CSV or JSON files, engineering features on large tables, training several models in a hyper-parameter search, scraping many pages, and preprocessing images.

> **Definition: embarrassingly parallel.** A problem is embarrassingly parallel when its tasks can run to completion without exchanging information, and only their final results (if needed) are combined afterwards.

The first thing to check is how many cores you have (slide 7):

```python colab
import multiprocessing

print(multiprocessing.cpu_count())
```

> **Old vs new.** Older code and the slides write `multiprocessing.cpu_count()`, which counts every core in the machine; Python 3.13 and later also have `os.process_cpu_count()`, because a program may be allowed fewer cores than the machine has (in containers and on shared servers), and pools now use it as their default size. Colab runs Python 3.12, so the box keeps the slide's call. [Read more](https://docs.python.org/whatsnew/3.13.html)

The `multiprocessing` module has four kinds of building blocks (slide 7), and this lesson uses all of them.

| Component | What it does | Section |
|---|---|---|
| `Process` | one child process running one function, with its own interpreter and memory | 5 |
| `Pool` | a team of worker processes that share out many tasks | 6–7 |
| `Queue` / `Pipe` | pass data safely between processes (inter-process communication, IPC) | 5, 9 |
| `Lock` / `Value` | coordinate access to a shared resource | 9 |

:::exercise id=t1 title="How many workers?"
`pool_size(n_tasks, cores)` returns how many worker processes to start for `n_tasks` tasks on a machine with `cores` usable cores: never more than the cores (slide 15: too many processes only add overhead), never more than the tasks, and at least 1.

```python
def pool_size(n_tasks, cores):
    return ...

print(pool_size(100, 2), pool_size(1, 8))
```

```python check
assert pool_size(1, 8) == 1, "one task needs one worker"
assert pool_size(0, 4) == 1, "always start at least one worker"
assert pool_size(1000, 2) == 2, "never more workers than cores"
assert pool_size(3, 8) == 3 and pool_size(8, 8) == 8
```
:::

## 2 · Concurrency vs parallelism

Think of a bank, the classic textbook picture (the supermarket checkout is its twin). **Concurrency** is one teller serving several customers: while one customer waits for head office to approve a transfer, she serves the next. The customers' transactions *overlap in time*, but at any instant she does one thing. **Parallelism** is several tellers at several windows, each serving a customer at the same moment. (The slides draw the same contrast with a kitchen: one chef juggling dishes is concurrency, several chefs cooking at once is parallelism.)

![Threads are tellers in one bank branch who share one ledger and one stamp, the GIL, so only the teller holding the stamp can record a change. Processes are separate branches, each with its own teller, ledger and stamp, joined by a courier labelled Queue or Pipe through which documents are copied.](figures/bank.svg)

<p class="caption">Threads share one branch: the same ledger (memory) and one stamp (the GIL, Section 3). Processes each have their own branch, ledger and GIL, and pass data by courier.</p>

| | Concurrency | Parallelism |
|---|---|---|
| Meaning | tasks overlap in time; one core switches between them | tasks run at the same instant on different cores |
| Needs | one core is enough | several cores |
| Best for | **I/O-bound** work: waiting for disk, network, databases | **CPU-bound** work: maths, ML, transforms |
| Python module | `threading` | `multiprocessing` |
| Bank | one teller serving several customers | several tellers at several windows |

A **process** is a running program with its own memory: its own branch, with its own ledger. A **thread** is a line of execution *inside* a process, and all threads of a process share its memory, like tellers in the same branch working from one ledger. Here are two threads from the course's threading notebook. Each spends almost all its time waiting (`sleep`), which is exactly the I/O-bound situation.

```python colab
import threading
import time

def print_numbers():
    for i in range(5):
        time.sleep(0.5)
        print(f"Number: {i}")

def print_letter():
    for letter in "abcde":
        time.sleep(0.5)
        print(f"Letter: {letter}")

t1 = threading.Thread(target=print_numbers)    # create
t2 = threading.Thread(target=print_letter)

t = time.time()
t1.start()                                     # start
t2.start()
t1.join()                                      # wait
t2.join()
print(f"finished in {time.time() - t:.1f} s")
```

> **Why.** The course notebook sleeps for 2 s per step; the boxes in this lesson use shorter sleeps so that they finish quickly. The pattern is the same.

The output interleaves, and the total is about half of the 5 s that one after the other would need: while one thread sleeps, the other runs. Threads need no special set-up: functions defined in the notebook work as they are, because a thread lives in the same process and sees the same memory.

## 3 · The Global Interpreter Lock (GIL)

The **GIL** is a lock inside the standard Python interpreter that lets only **one thread execute Python bytecode at a time**. In the bank, the tellers of one branch share one stamp, and only the teller holding it can record a change in the ledger. Waiting for head office or the card network does not need the stamp, so I/O-bound threads overlap well, but CPU-bound threads just take turns. Processes do not have this problem: each process has its own interpreter and its own GIL, like a branch with its own ledger and stamp, which is how multiprocessing **bypasses** it.

![Three timelines. Two CPU-bound threads take turns running Python code, never at the same moment, so they take about as long as one after the other. Two I/O-bound threads overlap their waiting, because waiting releases the GIL. Two processes run at the same time on two cores.](figures/gil.svg)

<p class="caption">Orange: running Python code, which needs the GIL. Dashed grey: waiting for the disk or the network, during which the GIL is free for another thread.</p>

| Feature | `threading` | `multiprocessing` |
|---|---|---|
| True parallelism | no, in the standard build (the GIL prevents it) | yes (separate processes) |
| Memory space | shared | separate (isolated) |
| Best for | I/O-bound tasks | CPU-bound tasks |
| Overhead | low | higher (creating a process) |
| Data sharing | easy (shared memory) | needs IPC (`Queue`, `Pipe`) |

Do not take the table on trust: measure it. `workers.cpu_task` is pure arithmetic (CPU-bound), and `workers.fake_download` only waits (I/O-bound).

> **Predict first.** On a 2-core machine, roughly how long will two CPU-bound tasks take with 2 threads, and with 2 processes, compared with one after the other? And four I/O-bound tasks with 4 threads?

```python colab
import multiprocessing, threading, time
import workers

def run_threads(func, args_list):
    threads = [threading.Thread(target=func, args=(a,)) for a in args_list]
    for t in threads: t.start()
    for t in threads: t.join()

N = 10_000_000
t0 = time.perf_counter(); [workers.cpu_task(N) for _ in range(2)];  seq = time.perf_counter() - t0
t0 = time.perf_counter(); run_threads(workers.cpu_task, [N, N]);     thr = time.perf_counter() - t0
t0 = time.perf_counter()
with multiprocessing.Pool(processes=2) as pool:
    pool.map(workers.cpu_task, [N, N])
prc = time.perf_counter() - t0
print(f"CPU-bound, 2 tasks:  one after the other {seq:.2f} s | 2 threads {thr:.2f} s | 2 processes {prc:.2f} s")

urls = [f"https://example.org/page{i}" for i in range(4)]
t0 = time.perf_counter(); [workers.fake_download(u) for u in urls]; seq = time.perf_counter() - t0
t0 = time.perf_counter(); run_threads(workers.fake_download, urls);  thr = time.perf_counter() - t0
print(f"I/O-bound, 4 tasks:  one after the other {seq:.2f} s | 4 threads {thr:.2f} s")
```

The pattern on a 2-core machine: the two threads are **no faster** than one after the other for the CPU-bound work (sometimes slower); the two processes take clearly less time, a little over half, because starting the pool is included in the timing; and the four I/O-bound threads finish in about the time of a single download.

> **Beyond the slides: when threads do help with computation.** The GIL limits only *Python bytecode*. NumPy, the C parts of pandas (such as the CSV parser), compression libraries and all I/O release it while they work, so threads can speed up work whose heavy part happens inside such libraries, without copying data to other processes. Measure before you choose. Read more: [glossary: global interpreter lock](https://docs.python.org/3/glossary.html#term-global-interpreter-lock).

> **Beyond the slides: Python without the GIL.** Python 3.13 added an optional *free-threaded* build without the GIL (`python3.13t`), and since Python 3.14 it is officially supported. On it, CPU-bound threads really do run in parallel, although an extension that has not been updated still switches the GIL back on when it is imported, with a warning. This course uses the standard build. Read more: [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html).

> **Rule of thumb (slide 19; in full in Section 11).** Waiting for disk, network or a database (I/O-bound) → threads. Heavy Python computation (CPU-bound) → processes. Many small independent tasks → a pool with `map`.

## 4 · Before you start a process: start methods, pickling and the `__main__` guard

A thread lives inside your process. A **child process** is a separate program, so Python must somehow give it the function to run and the arguments. How depends on the **start method**:

| Start method | How the child begins | Default on |
|---|---|---|
| `fork` | a copy of the parent, including every function you defined in the notebook | Linux (and Colab), up to Python 3.13 |
| `spawn` | a fresh Python that **imports** the function by name | Windows, macOS |
| `forkserver` | fresh children made from a small server process; functions imported by name | Linux, from Python 3.14 |

With `spawn` and `forkserver`, the function and its arguments are sent to the child by **pickling**: turned into bytes and back. A function is pickled only as its *name*, such as `__main__.square`, and a notebook's functions exist only inside the notebook, so the child cannot find them. The next box shows this on any machine, by asking explicitly for `spawn`.

```python colab
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
import workers

def square(x):                       # defined in the notebook
    return x ** 2

spawn = multiprocessing.get_context("spawn")

try:
    with ProcessPoolExecutor(max_workers=2, mp_context=spawn) as ex:
        print(list(ex.map(square, [1, 2, 3])))
except BrokenProcessPool as err:
    print("notebook function under spawn ->", type(err).__name__)

with ProcessPoolExecutor(max_workers=2, mp_context=spawn) as ex:
    print("workers.square under spawn   ->", list(ex.map(workers.square, [1, 2, 3])))
```

The first line shows the pool breaking. The children's own error report, `AttributeError: Can't get attribute 'square' on <module '__main__'>`, may also appear in red below the cell, or only in the runtime's log, depending on the notebook environment. The same function, imported from `workers.py`, works.

With **every** start method, `fork` included, a pool also pickles each *task* to send it to a worker, and some objects cannot be pickled at all: a `lambda`, a function defined inside another function, an open file, a lock. That part needs no processes, so you can see it right here. A function from a module is pickled as just its module and name; a `lambda` has no name to look up:

```python run
import math
import pickle

data = pickle.dumps(math.sqrt)
print(data)
print(pickle.loads(data)(16))
try:
    pickle.dumps(lambda x: x * 2)
except Exception as err:
    print(type(err).__name__, "->", str(err)[:60])
```

So `pool.map(lambda x: x * 2, data)` fails even on Linux. Use a named function from a module.

> **Look out: notebook functions and child processes.** In Colab (Linux, Python 3.12, `fork`), a function defined in a notebook *does* work in a child process. On Windows and macOS (`spawn`), and on Linux from Python 3.14 (`forkserver`), it does not: a `ProcessPoolExecutor` fails with `BrokenProcessPool`, and a `multiprocessing.Pool` is worse, because it **hangs** forever. The robust habit, used in every process example below, is to put the functions that child processes run in a `.py` file (here `workers.py`) and import them. Threads do not have this problem. If a cell with a pool never finishes, interrupt it and restart the runtime.
>
> Two more `fork` traps. `fork` copies the parent at the moment the pool is created, so a function you define *after* creating the pool does not exist in the workers, and the pool waits forever. And forking a program that runs threads, as every Jupyter kernel does, can deadlock the child, which is why Python 3.12 warns about it and Python 3.14 switched Linux to `forkserver`. Finally, after editing `workers.py`, restart the runtime (or run `importlib.reload(workers)`), so that the notebook and its workers use the same code. Read more: [Contexts and start methods](https://docs.python.org/3/library/multiprocessing.html#contexts-and-start-methods).

> **Side note: the `__main__` guard.** The slides write process code under `if __name__ == "__main__":` and say it is "required on Windows to prevent recursive spawning". Current Python needs it wherever the start method is `spawn` or `forkserver`: Windows, macOS since Python 3.8, and Linux from Python 3.14. A child imports your **script** as a module; without the guard, that import runs the process-starting code again. In a notebook the guard is harmless (`__name__` is `"__main__"`); in a `.py` script it is essential. Read more: [Programming guidelines](https://docs.python.org/3/library/multiprocessing.html#multiprocessing-programming).

## 5 · The `Process` class

### 5.1 · Define, create, start, join (slides 8–9)

Four steps: **define** a worker function, **create** `Process` objects with `target=` (the function) and `args=` (a tuple of arguments), **start** them, and **join** them (wait for them to finish).

| Method | What it does | Must you call it? |
|---|---|---|
| `start()` | creates the child process and runs the target in it | yes |
| `join()` | blocks the parent until the child has finished | recommended |
| `is_alive()` | `True` while the child is still running | optional |

The slide's worker function, as it appears in `workers.py`:

```python
def count_numbers(nums):
    """Slide 9: print 0 .. nums-1, half a second apart."""
    for i in range(0, nums):
        print(i, "/", nums, flush=True)
        time.sleep(0.5)
```

```python colab
import multiprocessing
from workers import count_numbers

if __name__ == "__main__":
    w1 = multiprocessing.Process(target=count_numbers, args=(5,))
    w2 = multiprocessing.Process(target=count_numbers, args=(6,))

    w1.start()  # Spawn process 1
    w2.start()  # Spawn process 2
    print("alive?", w1.is_alive(), w2.is_alive())
    w1.join()   # Wait for process 1
    w2.join()   # Wait for process 2
    print("alive?", w1.is_alive(), w2.is_alive(), "| exit codes:", w1.exitcode, w2.exitcode)
    print("Done!")
```

The two counts interleave because the two processes run at the same time, so the whole box takes about as long as the longer count (about 3 s), not the sum of both. The lines may even come out jumbled: both processes write to the same screen at the same moment, and nothing coordinates them. An `exitcode` of 0 means the child finished normally. Note the comma in `args=(5,)`: `(5)` is just the number 5, and `args` must be a tuple.

> **Look out.** Output printed by child processes appears in the notebook in Colab. With `spawn` it may appear late, interleaved, or (on some systems) only in the terminal that runs Jupyter, so do not rely on `print` inside workers to get results back: **return** them (with a pool, Section 6) or send them through a `Queue` (Section 5.2).

The course notebook's version runs two different functions, so you can see which process prints what:

```python colab
import multiprocessing, time
from workers import square_numbers, cube_numbers

if __name__ == "__main__":
    p1 = multiprocessing.Process(target=square_numbers)
    p2 = multiprocessing.Process(target=cube_numbers)
    t = time.time()
    p1.start(); p2.start()
    p1.join();  p2.join()
    print(f"finished in {time.time() - t:.1f} s")
```

### 5.2 · Each process has its own memory (slide 15)

A child process gets its **own copy** of the data. Changing a variable in the child does not change the parent's variable: they are separate branches, each with its own ledger.

> **Predict first.** `workers.append_to_list(values, x)` appends `x` to the list and prints it. The child appends 99 to `values`. What does the parent print afterwards?

```python colab
import multiprocessing
import workers

values = [1, 2, 3]
p = multiprocessing.Process(target=workers.append_to_list, args=(values, 99))
p.start(); p.join()
print("in the parent:", values)
```

The parent's list is unchanged. To get data **back** from a child, send it by courier between the branches: a `multiprocessing.Queue` (slide 7). The child calls `queue.put(item)`; the parent calls `queue.get()`, which waits until an item arrives. Here each child runs `workers.square_to_queue(n, queue)`, which puts the pair `(n, n * n)` into the queue.

```python colab
import multiprocessing
import workers

q = multiprocessing.Queue()
procs = [multiprocessing.Process(target=workers.square_to_queue, args=(n, q)) for n in [2, 3, 4]]
for p in procs: p.start()
results = [q.get() for _ in procs]       # one item per process
for p in procs: p.join()
print(sorted(results))
```

> **Look out.** Take the items out of the queue **before** you `join()` the processes, as above. A child that has put a large item into a queue may not finish until someone reads it, so joining first can wait forever.

:::challenge title="Try it in Colab: processes and a Queue"
Complete `squares_via_processes(numbers)`: start **one `multiprocessing.Process` per number**, each running `workers.square_to_queue(n, q)` with a shared `multiprocessing.Queue` `q`; collect one item per process, join the processes, and return a dict `{n: n * n}`. Run the box in Colab: the checks at the bottom print ✓ when your function is right.

```python colab starter id=processes_queue
import multiprocessing
import workers

def squares_via_processes(numbers):
    ...

# ---- checks (do not edit) ----
r = squares_via_processes([2, 3, 7])
assert isinstance(r, dict), "return a dict {n: n * n}"
assert r == {2: 4, 3: 9, 7: 49}, f"expected {{2: 4, 3: 9, 7: 49}}, got {r}"
assert squares_via_processes([10]) == {10: 100}
print("✓ squares_via_processes")
```
---
```python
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
```
:::

## 6 · Process pools

### 6.1 · The idea (slide 10)

Creating one `Process` per task is fine for two tasks and wasteful for two hundred. A **pool** creates a fixed number of worker processes once and hands them tasks one after another: when a worker finishes a task, it takes the next.

![Six tasks, square of 1 to 6, are submitted to a pool of two worker processes. Each worker takes the next task when it is free, and the results 1, 4, 9, 16, 25 and 36 are collected in the order of the tasks.](figures/pool.svg)

<p class="caption">A pool reuses its workers for many tasks. <code>multiprocessing.Pool</code> and <code>concurrent.futures.ProcessPoolExecutor</code> (Section 8) both work this way.</p>

The lifecycle has four steps: **create** `Pool(processes=N)`, **submit** tasks with `apply()` or `apply_async()`, **close** the pool with `close()` (no more tasks accepted), and **wait** with `join()`. The slides' worker for this section returns a value:

```python
def count_total(nums):
    """Slides 11-12: print the running total and return it."""
    total = 0
    for i in range(0, nums):
        print(total, flush=True)
        total += i
        time.sleep(0.5)
    return total
```

### 6.2 · `Pool.apply()`: synchronous (slide 11)

```python colab
import multiprocessing
import time
from workers import count_total

if __name__ == "__main__":
    t = time.time()
    pool = multiprocessing.Pool(processes=2)
    result1 = pool.apply(count_total, args=(5,))
    result2 = pool.apply(count_total, args=(6,))
    pool.close()
    pool.join()
    print("Done!", result1, result2, f"in {time.time() - t:.1f} s")
```

`apply()` **blocks**: it waits for the result before your program continues, so task 2 starts only when task 1 has finished. The pool has two workers, but only one is ever busy, and the total is the sum of both tasks, about 5.5 s.

### 6.3 · `Pool.apply_async()`: asynchronous (slide 12)

```python colab
import multiprocessing
import time
from workers import count_total

if __name__ == "__main__":
    t = time.time()
    pool = multiprocessing.Pool(processes=2)
    result1 = pool.apply_async(count_total, args=(5,))
    result2 = pool.apply_async(count_total, args=(6,))
    print("submitted; result1 is a", type(result1).__name__)
    pool.close()
    pool.join()
    print("Done!", result1.get(), result2.get(), f"in {time.time() - t:.1f} s")
```

`apply_async()` returns **immediately** with an `AsyncResult` object, a receipt for a result that does not exist yet, so both tasks start at once on the two workers. `.get()` waits for the result and returns it. The total is about the length of the longer task, about 3 s. (Python prints the class name as `ApplyResult`; `AsyncResult` is its documented name.)

![Two timelines. With apply, count_total(6) starts only after count_total(5) has finished, about 5.5 seconds in total. With apply_async, both start at once on the two workers, about 3 seconds in total.](figures/apply.svg)

<p class="caption"><code>apply()</code> blocks until each result is ready. <code>apply_async()</code> returns an <code>AsyncResult</code> at once; <code>.get()</code> waits later.</p>

| Feature | `pool.apply()` | `pool.apply_async()` |
|---|---|---|
| Blocking? | yes: waits for the result | no: returns immediately |
| Return value | the result itself | an `AsyncResult`; call `.get()` |
| Parallelism | no: tasks run one after another | yes |
| Errors | raised at once | raised when you call `.get()` |
| Use when | each task needs the previous result | the tasks are independent |

The slides' best practice: **almost always prefer `apply_async()`**; `apply()` throws away the point of having a pool.

> **Side note: `close()` before `join()`.** The slides warn that `join()` "will hang forever" if `close()` has not been called. Current Python does not hang: `join()` on a pool that is still open raises `ValueError: Pool is still running`, as the next box shows. The advice is the same: `close()`, then `join()`. Read more: [multiprocessing.pool.Pool](https://docs.python.org/3/library/multiprocessing.html#multiprocessing.pool.Pool).

```python colab
import multiprocessing

pool = multiprocessing.Pool(processes=2)
try:
    pool.join()
except ValueError as err:
    print("ValueError:", err)
pool.close()
pool.join()
print("closed, then joined: fine")
```

:::challenge title="How long does it take?"
Each call `count_total(n)` takes about `n × 0.5` seconds. With `Pool(processes=2)`, roughly how long does each version take for the tasks 4, 4, 4, 4?

1. four `pool.apply(...)` calls;
2. four `pool.apply_async(...)` calls, then `.get()` on each;
3. `pool.map(count_total, [4, 4, 4, 4])` (Section 7).
---
1. About 8 s: one task after another, 4 × 2 s.
2. About 4 s: two workers, so two rounds of two tasks.
3. About 4 s, for the same reason. `map` is the shortest way to write case 2 when every task uses the same function.
:::

:::challenge title="Try it in Colab: apply_async() instead of apply()"
Complete `totals_async(sizes)`: use a `multiprocessing.Pool` with **2** processes to run `workers.count_total_quiet(n)` for every `n` in `sizes` **asynchronously**, and return the list of results in the order of `sizes`. Each call takes about `n × 0.2` s, so for `[6, 6]` the synchronous version needs at least 2.4 s and the asynchronous one about half that. The time check leaves a wide margin.

```python colab starter id=totals_async
import multiprocessing, time
import workers

def totals_async(sizes):
    ...

# ---- checks (do not edit) ----
t0 = time.perf_counter()
r = totals_async([6, 6])
elapsed = time.perf_counter() - t0
assert r == [15, 15], f"count_total_quiet(6) is 0+1+2+3+4+5 = 15; got {r}"
assert elapsed < 2.2, f"took {elapsed:.1f} s: the tasks ran one after the other (apply?), which takes at least 2.4 s"
assert totals_async([3, 4, 5]) == [3, 6, 10], "return the results in the order of sizes"
print(f"✓ totals_async - {elapsed:.1f} s")
```
---
```python
import multiprocessing, time
import workers

def totals_async(sizes):
    with multiprocessing.Pool(processes=2) as pool:
        pending = [pool.apply_async(workers.count_total_quiet, args=(n,)) for n in sizes]
        return [r.get() for r in pending]       # collect inside the with block
```
:::

## 7 · The context manager, `map` and friends, and errors

### 7.1 · `with Pool(...) as pool:` (slides 16–17)

Forgetting `close()` and `join()` is easy. A `with` block cleans the pool up for you, even when an exception occurs:

```python colab
import multiprocessing
from workers import count_total_quiet

if __name__ == "__main__":
    with multiprocessing.Pool(processes=2) as pool:
        r1 = pool.apply_async(count_total_quiet, args=(3,))
        r2 = pool.apply_async(count_total_quiet, args=(4,))
        print(r1.get(), r2.get())        # inside the block
```

> **Side note: what the `with` block really does.** The slides say the context manager gives "automatic close & join". Current Python's `Pool.__exit__` calls **`terminate()`**: it stops the workers at once, finished or not. The slides' example is safe only because it calls `.get()` inside the block. Ask for a result after the block and that task has been killed: the next box waits 2 seconds and gives up. Rule: **collect every result inside the `with` block.** Read more: [multiprocessing.pool.Pool](https://docs.python.org/3/library/multiprocessing.html#multiprocessing.pool.Pool).

```python colab
import multiprocessing, time

with multiprocessing.Pool(processes=2) as pool:
    late = pool.apply_async(time.sleep, args=(1,))     # a 1-second task
try:
    late.get(timeout=2)
except multiprocessing.TimeoutError:
    print("TimeoutError: the result never arrived")
```

### 7.2 · Other useful pool methods (slide 18)

| Method | What it does | Returns |
|---|---|---|
| `map(func, iterable)` | parallel `map()`: `func` on every element; blocks until all are done | list of results |
| `map_async(func, iterable)` | non-blocking `map()` | `AsyncResult` |
| `starmap(func, iterable)` | like `map()`, but each element is a tuple of arguments | list of results |
| `imap(func, iterable)` | lazy `map()`: results come out one by one, in order | iterator |

```python colab
import multiprocessing
from workers import square, power, whoami

with multiprocessing.Pool(processes=4) as pool:
    results = pool.map(square, [1, 2, 3, 4, 5, 6, 7, 8])
    print(results)

    pending = pool.map_async(square, range(5))
    print("map_async:", pending.get())

    print("starmap:", pool.starmap(power, [(2, 3), (3, 2), (10, 4)]))   # power(2, 3), ...

    for value, worker in pool.imap(whoami, range(4)):
        print("imap:", value, "handled by", worker)
```

> **Look out.** `processes=4` is the slide's value. More workers than cores only add overhead (slide 15), so on a 2-core Colab machine `processes=2` is enough.

The results of `map` always come back **in the order of the input**, whichever worker finished first.

### 7.3 · Errors in workers (slide 16)

An exception inside a worker does not appear when it happens. It is stored, and **re-raised when you call `.get()`**, so wrap `.get()` in `try`/`except`. `workers.reciprocal(x)` returns `1 / x` and raises `ZeroDivisionError` for 0.

```python colab
import multiprocessing
import workers

with multiprocessing.Pool(processes=2) as pool:
    tasks = [pool.apply_async(workers.reciprocal, args=(x,)) for x in [4, 0, 2]]
    for x, task in zip([4, 0, 2], tasks):
        try:
            print(x, "->", task.get())
        except ZeroDivisionError as err:
            print(x, "-> failed in the worker:", type(err).__name__, err)
```

:::challenge title="Try it in Colab: starmap and errors"
Complete both functions, using a `Pool` as a **context manager**. `powers(bases, exponent)` returns `[b ** exponent for b in bases]` computed with `pool.starmap` and `workers.power(base, exponent)`. `safe_reciprocals(xs)` computes `workers.reciprocal(x)` for every `x` with `pool.apply_async` and returns the list of results, with `None` where the worker raised `ZeroDivisionError`.

```python colab starter id=starmap_errors
import multiprocessing
import workers

def powers(bases, exponent):
    ...

def safe_reciprocals(xs):
    ...

# ---- checks (do not edit) ----
r = powers([1, 2, 3, 10], 3)
assert isinstance(r, list) and r == [1, 8, 27, 1000], f"expected [1, 8, 27, 1000], got {r}"
assert powers([], 2) == [] and powers([5], 0) == [1]
r = safe_reciprocals([4, 0, 2, 0])
assert r == [0.25, None, 0.5, None], f"expected [0.25, None, 0.5, None], got {r}"
print("✓ powers and safe_reciprocals")
```
---
```python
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
```
:::

## 8 · `concurrent.futures`: one interface for threads and processes

The slides list `concurrent.futures` under further reading (slide 20), and the course's threading notebook uses it: it gives threads and processes the **same** high-level interface. An *executor* is a pool; `submit()` is like `apply_async()` and returns a `Future` (call `.result()`); `map()` works as in a `Pool`.

From the course notebook, a thread pool for I/O-bound work:

```python colab
from concurrent.futures import ThreadPoolExecutor
import time

def print_number(number):
    time.sleep(0.3)
    return f"Number: {number}"

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2, 3]

t = time.time()
with ThreadPoolExecutor(max_workers=3) as executor:
    results = executor.map(print_number, numbers)

for result in results:
    print(result)
print(f"{len(numbers)} tasks, 3 threads: {time.time() - t:.1f} s")
```

The course notebook's process-pool example: only the class name changes, and the function comes from `workers.py`. Note that `square_number` only *sleeps* for half a second, so it behaves like I/O: it shows the interface, not a CPU speed-up.

```python colab
from concurrent.futures import ProcessPoolExecutor
from workers import square_number

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 2, 3, 12, 14]
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as executor:
        results = executor.map(square_number, numbers)
        for result in results:
            print(result)
```

The course notebook's CPU-bound example computes large factorials. `workers.factorial_digits(n)` returns the number of digits of `n!` rather than the factorial itself, which would fill the screen:

```python colab
from concurrent.futures import ProcessPoolExecutor
import time
import workers

numbers = [5000, 6000, 700, 8000]
t = time.time()
with ProcessPoolExecutor(max_workers=2) as executor:
    futures = [executor.submit(workers.factorial_digits, n) for n in numbers]
    digits = [f.result() for f in futures]
print(dict(zip(numbers, digits)), f"in {time.time() - t:.2f} s")
```

Each factorial takes only milliseconds, so here the pool's start-up costs more than it saves: profile first (slide 16). Real CPU-bound work looks like this: four runs of the pure-Python arithmetic in `workers.cpu_task`, one after the other and then on two processes.

```python colab
from concurrent.futures import ProcessPoolExecutor
import time
import workers

N = [5_000_000] * 4
t0 = time.perf_counter(); seq = [workers.cpu_task(n) for n in N]; s = time.perf_counter() - t0
t0 = time.perf_counter()
with ProcessPoolExecutor(max_workers=2) as ex:
    par = list(ex.map(workers.cpu_task, N))
p = time.perf_counter() - t0
print(f"CPU-bound x4: one after the other {s:.2f} s | 2 processes {p:.2f} s | same results: {seq == par}")
```

On a 2-core machine the two processes take a little over half the time. This is the case processes are for.

**When some tasks fail.** `future.result()` re-raises the worker's exception, like `.get()` in Section 7.3. Iterating over `executor.map` stops at the **first** failing item and loses the rest, so when some tasks may fail (one bad URL should not lose the other 99), use `submit` with `as_completed`, which hands you each future as soon as it finishes:

```python colab
from concurrent.futures import ProcessPoolExecutor, as_completed
import workers

with ProcessPoolExecutor(max_workers=2) as ex:
    futures = {ex.submit(workers.reciprocal, x): x for x in [4, 0, 2]}
    for fut in as_completed(futures):            # in finishing order
        x = futures[fut]
        try:
            print(x, "->", fut.result())
        except ZeroDivisionError as err:
            print(x, "-> failed:", err)
```

> **Look out.** A plain `threading.Thread` whose function raises an exception only *prints* the traceback; `join()` returns normally and your program carries on as if nothing happened. Run the function through a `ThreadPoolExecutor` and call `.result()` to get the exception back. Read more: [threading.excepthook](https://docs.python.org/3/library/threading.html#threading.excepthook).

| `multiprocessing.Pool` | `concurrent.futures` executor |
|---|---|
| `Pool(processes=N)` | `ProcessPoolExecutor(max_workers=N)` or `ThreadPoolExecutor(max_workers=N)` |
| `pool.apply_async(f, args=(x,))` → `.get()` | `executor.submit(f, x)` → `.result()` |
| `pool.map(f, xs)` | `executor.map(f, xs)` |
| leaving `with` terminates the pool | leaving `with` **waits** for all submitted tasks |

The last row matters: an executor's `with` block waits for its tasks, which avoids the trap of Section 7.1. Read more: [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html).

:::challenge title="Try it in Colab: threads for downloads, processes for computation"
Complete both functions. `download_all(urls)` "downloads" every URL with `workers.fake_download(url)` (it waits 0.3 s, then returns `(url, size)`) using a `ThreadPoolExecutor`, and returns the results **in the order of `urls`**. `factorial_sizes(numbers)` returns the digit counts of `n!` for every `n`, in order, using a `ProcessPoolExecutor` with 2 workers and `workers.factorial_digits`. Six downloads one after the other take 1.8 s; the check accepts anything in which they overlap.

```python colab starter id=futures
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import math, sys, time
import workers

def download_all(urls):
    ...

def factorial_sizes(numbers):
    ...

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
```
---
```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import math, sys, time
import workers

def download_all(urls):
    with ThreadPoolExecutor(max_workers=max(1, len(urls))) as ex:
        return list(ex.map(workers.fake_download, urls))

def factorial_sizes(numbers):
    with ProcessPoolExecutor(max_workers=2) as ex:
        return list(ex.map(workers.factorial_digits, numbers))
```
:::

## 9 · Threads that share data: `Lock` and `Queue`

Threads share memory, which makes passing data easy (slide 6) and also dangerous. Slide 7 names the two tools that make sharing safe: a **Lock** and a **Queue**.

### 9.1 · A race condition, and a `Lock`

Four cashiers update one account. Each deposit reads the balance, does something else for a moment, and writes back balance + 1. If another thread writes in between, one of the two updates is lost. This is a **race condition**.

> **Predict first.** Four threads make 50 deposits each. What will the final balance be?

```python colab
import threading, time

def deposit_all(n_threads, n_deposits, lock=None):
    account = {"balance": 0}
    def deposit():
        for _ in range(n_deposits):
            if lock:
                lock.acquire()
            current = account["balance"]        # read
            time.sleep(0.0001)                  # another thread may run here
            account["balance"] = current + 1    # write
            if lock:
                lock.release()
    threads = [threading.Thread(target=deposit) for _ in range(n_threads)]
    for t in threads: t.start()
    for t in threads: t.join()
    return account["balance"]

print("without a lock:", deposit_all(4, 50), "(expected 200)")
print("with a lock   :", deposit_all(4, 50, lock=threading.Lock()))
```

Without the lock most deposits are lost; with it, the result is exact. A `Lock` lets only one thread at a time into the protected lines, the **critical section**. The usual way to write it is a `with` block, which always releases the lock, even after an error:

```python
lock = threading.Lock()
with lock:
    current = account["balance"]
    account["balance"] = current + 1
```

A `Lock` is not re-entrant: acquiring it again in the same thread (a nested `with lock:`) waits forever, a **deadlock**; use `threading.RLock` if you need that. With two locks, always acquire them in the same order in every thread. Read more: [Python thread locks](https://realpython.com/python-thread-lock/).

The GIL does **not** protect you here: it switches threads between bytecode instructions, and a read-then-write is several instructions. `multiprocessing` has the same tools for processes (`multiprocessing.Lock`, and `Value` for a shared number).

### 9.2 · A `Queue` of work

A `queue.Queue` is a thread-safe line of tasks: **producers** `put()` items in, **consumers** `get()` them out, and the queue does all the locking. A consumer usually loops until it receives a special value, a **sentinel** such as `None`, which means "no more work". The queue itself needs no threads, so its first-in, first-out behaviour can be seen here in the browser:

```python run
import queue

tasks = queue.Queue()
for name in ["students1.csv", "students2.csv", "students3.csv"]:
    tasks.put(name)                 # the producer
tasks.put(None)                     # the sentinel: no more work

while True:                         # the consumer
    item = tasks.get()
    if item is None:
        break
    print("processing", item)
print("items left:", tasks.qsize())
```

:::exercise id=t2 title="A consumer that stops at the sentinel"
`drain(tasks)` takes items from the `queue.Queue` `tasks` one at a time and returns a list of the items **upper-cased**, stopping at the first `None`. Items placed after the sentinel belong to another consumer: leave them in the queue. The starter's `Queue` raises an error when `get()` is called on an empty queue; in the browser a plain queue would wait for ever and freeze the page.

```python
import queue

def drain(tasks):
    results = []
    ...
    return results

class Queue(queue.Queue):
    def get(self, block=True, timeout=None):
        if self.empty():
            raise AssertionError("get() on an empty queue would wait forever: stop at the first None")
        return super().get(block, timeout)

q = Queue()
for item in ["a.csv", "b.csv", None, "c.csv"]:
    q.put(item)
print(drain(q), "| left:", q.qsize())
```

```python check
import queue
class Queue(queue.Queue):
    def get(self, block=True, timeout=None):
        if self.empty():
            raise AssertionError("get() on an empty queue would wait forever: stop at the first None")
        return super().get(block, timeout)
q = Queue()
for item in ["a.csv", "b.csv", None, "c.csv", None]:
    q.put(item)
r = drain(q)
assert r == ["A.CSV", "B.CSV"], f"expected ['A.CSV', 'B.CSV'], got {r}"
assert q.qsize() == 2, "stop at the first None and leave the later items in the queue"
q2 = Queue(); q2.put(None)
assert drain(q2) == [] and q2.qsize() == 0, "a queue that starts with the sentinel gives an empty list"
```
:::

> **Look out.** A real `Queue.get()` on an empty queue **blocks** until an item arrives; that is how a consumer waits for work. The exercise uses a small `Queue` subclass that raises an error instead, because in the browser a blocked `get()` would freeze the page.

With real threads, a few consumers take file names from the same queue and read the files at the same time. Each worker stops when it receives its own `None`, so the producer puts one sentinel per worker:

```python colab
import queue, threading
import pandas as pd
import workers

paths = workers.make_student_files("data", n_files=4)

tasks, results = queue.Queue(), queue.Queue()

def consumer():
    while True:
        path = tasks.get()
        if path is None:                      # sentinel: no more work
            break
        df = pd.read_csv(path)
        results.put((path.name, len(df), threading.current_thread().name))

readers = [threading.Thread(target=consumer, name=f"reader-{i}") for i in range(2)]
for t in readers: t.start()
for p in paths: tasks.put(p)                  # the producer
for _ in readers: tasks.put(None)             # one sentinel per worker
for t in readers: t.join()

while not results.empty():
    print(results.get())
```

> **Look out.** Online you will see `threading.Thread(target=f, daemon=True)` for workers that never stop. A daemon thread is killed abruptly when the program ends, so its work may be lost; stop workers explicitly, as here. [Read more](https://docs.python.org/3/library/threading.html#threading.Thread.daemon)

`queue.Queue` is for threads; `multiprocessing.Queue` (Section 5.2) is the version for processes. Both have `put()` and `get()`. Read more: [threading](https://docs.python.org/3/library/threading.html) and [queue](https://docs.python.org/3/library/queue.html).

> **Beyond the slides: other ways to finish a queue.** A producer can wait until every item has been *processed* (not just taken) with `tasks.join()`, if each consumer calls `tasks.task_done()` after finishing an item. Python 3.13 also added `tasks.shutdown()`: consumers then get a `queue.ShutDown` exception once the queue is empty, so no sentinels are needed. The sentinel pattern works on every version, including Colab's 3.12. Read more: [queue](https://docs.python.org/3/library/queue.html).

:::challenge title="Try it in Colab: a Lock and a Queue of files"
Complete both functions. `deposit_all` below has the race condition of Section 9.1: add a `threading.Lock` so the result is always exactly `n_threads * n_deposits` (keep the `time.sleep`). `count_rows(paths, n_workers)` starts `n_workers` threads that take paths from a `queue.Queue` (one `None` sentinel per worker), read each file with `pd.read_csv`, and return `{file name: number of rows}`. If the box never finishes, a worker is waiting for a sentinel: interrupt, restart the runtime, and put one `None` per worker.

```python colab starter id=lock_queue
import queue, threading, time
from pathlib import Path
import pandas as pd
import workers

def deposit_all(n_threads, n_deposits):
    account = {"balance": 0}

    def deposit():
        for _ in range(n_deposits):
            current = account["balance"]
            time.sleep(0.0001)                  # another thread may run here
            account["balance"] = current + 1

    threads = [threading.Thread(target=deposit) for _ in range(n_threads)]
    for t in threads: t.start()
    for t in threads: t.join()
    return account["balance"]

def count_rows(paths, n_workers=2):
    ...

# ---- checks (do not edit) ----
results = [deposit_all(4, 50) for _ in range(3)]
assert results == [200, 200, 200], f"expected 200 every time, got {results}: protect the read-and-write with a Lock"
paths = workers.make_student_files("data", n_files=4)
before = threading.active_count()
r = count_rows(paths, n_workers=2)
assert r == {p.name: len(pd.read_csv(p)) for p in paths}, f"wrong row counts: {r}"
assert threading.active_count() <= before, "every worker thread must stop (one sentinel per worker)"
print("✓ deposit_all and count_rows", r)
```
---
```python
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
```
:::

## 10 · Practical: parallel data loading with Pandas (slide 14)

The syllabus task for this week is to **parallelise a data loading task**. The course's `students.csv` is first split into four parts, `students1.csv` to `students4.csv`; then two processes read two of them with the slide's reader, `workers.read_student`, which reads a file one row at a time:

```python
def read_student(filename):
    """Slide 14 as written: read one row at a time and grow a DataFrame."""
    import pandas as pd
    students = pd.DataFrame()
    df = pd.read_csv(filename, chunksize=1)
    for d in df:
        students = pd.concat([students, d], axis=0, ignore_index=True)
    return students
```

> **Why.** `workers.py` imports Pandas inside this function, not at the top of the file, so that starting a worker process that does not need Pandas stays fast.

```python colab
import multiprocessing
import pandas as pd
import workers
from workers import read_student

paths = workers.make_student_files("data", n_files=4)
for p in paths:
    print(p, sum(1 for _ in open(p)) - 1, "rows")

if __name__ == "__main__":
    pool = multiprocessing.Pool(processes=2)
    df1 = pool.apply_async(read_student, args=("data/week06/students1.csv",))
    df2 = pool.apply_async(read_student, args=("data/week06/students2.csv",))
    pool.close()
    pool.join()
    students = pd.concat([df1.get(), df2.get()], axis=0, ignore_index=True)
    print(students.shape)
    print(students.head())
```

Two processes read two files at the same time, and `pd.concat` combines the results once both have finished.

> **Side note: reading row by row.** The slide reads with `chunksize=1` and grows the DataFrame with `pd.concat` once per row; current code uses `pd.read_csv(path)` for the whole file because it is far faster, as the slide itself notes. For files too big for memory, use a large `chunksize` (such as 100 000), collect the chunks in a list, and call `pd.concat` **once**. Read more: [pandas.read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html).

The modern version, for any number of files, is one `map` call; it is compared here with a plain loop and with threads:

```python colab
import multiprocessing, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import workers

paths = workers.make_student_files("data", n_files=4)

def load_sequential(paths):
    return pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)

def load_with_processes(paths):
    with multiprocessing.Pool(processes=2) as pool:
        return pd.concat(pool.map(workers.read_csv_file, paths), ignore_index=True)

def load_with_threads(paths):
    with ThreadPoolExecutor(max_workers=4) as ex:
        return pd.concat(list(ex.map(pd.read_csv, paths)), ignore_index=True)

for f in (load_sequential, load_with_processes, load_with_threads):
    t0 = time.perf_counter()
    df = f(paths)
    print(f"{f.__name__:20s} {df.shape}  {time.perf_counter() - t0:.3f} s")

pd.testing.assert_frame_equal(load_sequential(paths), load_with_processes(paths))
print("all three give the same table")
```

On these small files the plain loop is usually **fastest**: starting processes and copying DataFrames back from them costs more than reading 50 rows, and with `spawn` or `forkserver` (Windows, macOS, Python 3.14) each worker must also import pandas first. That is the slides' last best practice: **profile before you parallelise**. Parallel loading pays off when there are many files, the files are large, or each read waits on a slow disk or network. For network downloads (Project Stage 2), threads are the natural choice; for heavy per-file processing after the read, processes are.

:::challenge title="Try it in Colab: parallel data loading"
Complete `load_parallel(paths)`: read every CSV file in `paths` **in a process pool** (`pool.map` with `workers.read_csv_file`) and return one DataFrame with all the rows, in the order of `paths`, with a fresh index `0, 1, 2, …`.

```python colab starter id=load_parallel
import multiprocessing
import pandas as pd
import workers

def load_parallel(paths):
    ...

# ---- checks (do not edit) ----
paths = workers.make_student_files("data", n_files=4)
r = load_parallel(paths)
expected = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
pd.testing.assert_frame_equal(r, expected)          # same rows, same order, index 0..n-1
print("✓ load_parallel", r.shape)
```
---
```python
import multiprocessing
import pandas as pd
import workers

def load_parallel(paths):
    with multiprocessing.Pool(processes=2) as pool:
        frames = pool.map(workers.read_csv_file, paths)
    return pd.concat(frames, ignore_index=True)
```
:::

How does a pool share out the files? `Pool.map` cuts the list into chunks and gives each worker its share; when you start `Process` objects yourself, you do that cutting by hand.

:::exercise id=t3 title="Share out the files"
`split_tasks(items, n_workers)` returns a list of exactly `n_workers` lists that together hold every item once, in the original order. The first lists get one extra item when the items do not divide evenly, as with `np.array_split`: 10 items for 3 workers gives sizes 4, 3, 3. Do not import NumPy.

```python
def split_tasks(items, n_workers):
    return ...

print(split_tasks(list(range(10)), 3))
```

```python check
r = split_tasks(list(range(10)), 3)
assert r == [[0, 1, 2, 3], [4, 5, 6], [7, 8, 9]], f"expected sizes 4, 3, 3 in order, got {r}"
assert split_tasks(["a", "b"], 4) == [["a"], ["b"], [], []], "always return n_workers lists, some may be empty"
assert split_tasks([], 2) == [[], []]
assert sum(split_tasks(list(range(7)), 2), []) == list(range(7))
```
:::

## 11 · Choosing, pitfalls and best practices

### 11.1 · Decision guide (slide 19)

| Situation | Examples | Use |
|---|---|---|
| CPU-bound task | maths, ML training, data transforms, image processing | `multiprocessing` / `ProcessPoolExecutor` |
| I/O-bound task | web requests, file I/O, database queries, API calls | `threading` / `ThreadPoolExecutor` (or `asyncio`) |
| Many independent tasks | 100 files, 1000 URLs, batch predictions | `Pool.map()` / `map_async()` / `executor.map()` |
| A few heavy tasks | train 2–3 models, process 2–3 large files | `Pool.apply_async()` / `executor.submit()` |

### 11.2 · Common pitfalls (slide 15)

| Severity | Pitfall | Fix |
|---|---|---|
| critical | no `if __name__ == "__main__":` guard in a script | always guard process-starting code (Section 4) |
| critical | worker functions defined only in a notebook | put them in a `.py` module (Section 4) |
| high | a `lambda` or nested function in `pool.map` | a named function in a `.py` module (Section 4) |
| high | `apply()` instead of `apply_async()` | `apply_async()` or `map()` (Section 6) |
| high | `join()` before `close()` | `close()` then `join()`, or a `with` block (Section 6) |
| high | reading results after a `with Pool` block | collect every `.get()` inside the block (Section 7) |
| medium | many more processes than cores | `processes=` the number of cores, or fewer |
| medium | changing a variable in a child and expecting the parent to see it | return results, or use a `Queue` (Section 5) |
| medium | threads updating shared data without a lock | `threading.Lock` (Section 9) |

### 11.3 · Best practices (slide 16)

- **Use a pool for most tasks.** Manual `Process` objects are for long-running services.
- **Match the number of processes to the cores**, or leave `processes` out: `Pool()` and `ProcessPoolExecutor()` then start one worker per usable core, and `ThreadPoolExecutor()` starts `min(32, cores + 4)` threads, because I/O-bound threads mostly wait.
- **Keep worker functions simple** and their arguments picklable: numbers, strings, lists, DataFrames; not open files or database connections.
- **Use a context manager** (`with Pool(...) as pool:`) for automatic clean-up, and collect the results inside it.
- **Profile before parallelising**: for small jobs, the overhead outweighs the gain (Section 10).
- **Handle exceptions** around `.get()` and `.result()` (Sections 7.3 and 8).

### 11.4 · Further reading (slide 20)

- [**Celery**](https://docs.celeryq.dev/): a distributed task queue for running tasks on many machines, with scheduling, retries and monitoring.
- [**Apache Kafka**](https://kafka.apache.org/): a platform for streaming events and real-time data pipelines at very large scale.
- [**concurrent.futures**](https://docs.python.org/3/library/concurrent.futures.html): the unified thread and process pool interface of Section 8.
- [**Dask**](https://www.dask.org/): parallel NumPy- and Pandas-style computing on data larger than memory, with very few code changes.

## Summary

- **Concurrency** overlaps tasks in time (threads, best for I/O-bound work); **parallelism** runs them at the same instant on several cores (processes, best for CPU-bound work).
- The **GIL** lets one thread run Python code at a time; multiprocessing bypasses it with separate processes, each with its own interpreter.
- The `Process` class gives fine control over single child processes: `start()`, `join()`, `is_alive()`. Each process has its own memory; send data back through a `Queue`.
- A `Pool` manages workers for you: prefer `apply_async()` or `map()` to `apply()`, and in a `with Pool(...)` block collect every result inside the block. `concurrent.futures` offers the same ideas for threads and processes; use `submit` with `as_completed` when some tasks may fail.
- Put process worker functions in a `.py` module, keep the `__main__` guard in scripts, and never send a `lambda` to a pool.
- Protect shared data in threads with a `Lock`; hand out work with a `Queue` and one sentinel per worker.
- **Profile first**: parallelism adds overhead that pays off only for large or slow tasks.

**Project Stage 2** (due Week 9) asks for multithreaded or parallel data fetching or processing: the `ThreadPoolExecutor` and `Pool.map` patterns of Sections 8 and 10 are the templates to start from. Next week: JSON.
