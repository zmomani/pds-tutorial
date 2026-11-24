# Fixture lesson for the Colab snippet tests

This file is not a lesson. `tests/run_colab.py` checks that the site (colab.js) and the
generator (tools/build_colab.py) find the same snippets here, in the same order.

## 1 · A plain snippet

```python colab
import threading
print(threading.active_count() >= 1)
```

A normal example keeps its Try-it button:

```python run
print("runs in the browser")
```

## 2 · Fences that are not snippets

````markdown
```python colab
this is an example of the syntax, not a snippet
```
````

```python
print("highlighted only")
```

~~~text
```python colab
still inside a tilde fence
~~~

### 2.1 · A tilde-fenced snippet ###

~~~python colab
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as ex:
    print(list(ex.map(abs, [-1, -2])))
~~~

:::challenge title="Inside a challenge"
The question.

```python colab
print("snippet in a challenge question")
```
---
The answer.

```python colab
print("snippet in a challenge answer")
```
:::

## 3 · Indented and longer fences

  ```python colab
  for i in range(2):
      print(i)
  ```

`````python colab
print("five backticks")
`````

:::exercise id=fx1 title="Exercise with a snippet in its description"
Run this in Colab first:

```python colab
print("snippet in an exercise description")
```

```python
def f():
    ...
```

```python check
assert f() is None
```
:::

## C# is a heading with a hash

```python colab
print("last")
```
