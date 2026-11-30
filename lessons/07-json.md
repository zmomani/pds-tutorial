# Working with JSON Files

<p class="lesson-intro">Week 7 · Programming for Data Science (606315)</p>

Your Project Stage 2 has to fetch data from an API or a file. Ask almost any web service for data (weather, countries, a university's course list) and what comes back is not a table and not a Python object: it is **text**, written in a format called JSON. This lesson is about that text: how to read it, how to turn it into Python dictionaries and lists, how to write it back, and how to move between JSON and a Pandas DataFrame, including the nested JSON that real APIs return.

> **About this lesson.** It follows the Week 7 lecture slides ("Working with JSON Files") section by section: what JSON is, the `json` module, `dumps` and `dump`, `loads`, `load`, DataFrames to and from JSON, and JSON in the real world. The examples and values are the slides' own, with explanation, diagrams and practice added; the slides' five practice tasks are exercises or challenges here, and their self-assessment quiz is at the end. Boxes marked **Side note** show where current Python or Pandas differs from a slide, and boxes marked **Beyond the slides** add a short extra; both end with a link.
>
> **Running the code.** Everything runs here in the browser except one example that calls a live web API, which opens in Google Colab. Examples that write a file delete it again in their last line, so each one starts clean. Words in the code with a dotted underline have a short note: hover over one (or tap it).

## 1 · What is JSON?

### 1.1 · A text format for exchanging data

**JSON** stands for **JavaScript Object Notation**. It is a lightweight, **text-based** data interchange format: easy for people to read and write, and easy for programs to parse and generate. Its key characteristics (slide 4):

- it is **language-independent**: the same JSON text can be read by Python, JavaScript, Java, R, …;
- it is built from **key-value pairs**;
- it is what **web APIs and web services** send and receive;
- most languages support it out of the box.

| Format | Character | Typical use |
|---|---|---|
| JSON | lightweight, widely adopted | APIs, data exchange |
| XML | more verbose, supports attributes | documents, older services |
| YAML | very human-friendly | configuration files |

JSON has become the de facto standard for data exchange on the web, replacing XML in most places.

### 1.2 · Syntax rules and data types

Six rules cover the whole syntax (slide 5):

1. Data is in **key-value pairs**, and keys must be strings in **double quotes**.
2. Pairs and values are **separated by commas**.
3. **Curly braces** `{ }` hold an **object**.
4. **Square brackets** `[ ]` hold an **array**, an ordered list of values.
5. **No trailing comma**: the last element must not have a comma after it.
6. **No comments**: JSON has no `//` and no `/* */`.

And there are exactly six kinds of value (slide 6):

| Type | Example | Notes |
|---|---|---|
| string | `"Hello World"` | text in **double** quotes |
| number | `42`, `3.14`, `-7` | integer or decimal |
| boolean | `true`, `false` | lower case |
| null | `null` | "no value" |
| object | `{ "key": "val" }` | a collection of key-value pairs |
| array | `[1, 2, "abc"]` | an ordered list of values |

> **Look out.** JSON strings use double quotes (`"`); single quotes (`'`) are **not** valid JSON. JSON also has no `undefined`, no date type and no functions: those belong to JavaScript, not to JSON.

### 1.3 · Anatomy of a JSON object

The slide's example shows every type at once. An object may contain objects and arrays, to any depth: that is what "nested" means.

```json
{
  "name": "Ahmad",
  "age": 20,
  "isStudent": true,
  "address": {
    "work": null,
    "home": "Amman"
  },
  "friends": [
    {
      "name": "Zaid",
      "hobbies": ["eating", "reading"]
    }
  ]
}
```

| Part | Value | Type |
|---|---|---|
| `"name"` | `"Ahmad"` | string |
| `"age"` | `20` | number |
| `"isStudent"` | `true` | boolean |
| `"address"` → `"work"` | `null` | null, inside a **nested object** |
| `"friends"` | `[ { … } ]` | an **array of objects** |
| `"hobbies"` | `["eating", "reading"]` | an array, inside an object, inside an array |

### 1.4 · JSON is not a Python dictionary

It looks like one, which is exactly why the differences matter (slide 8):

| Feature | JSON | Python dict |
|---|---|---|
| Syntax | `{ "key": "value" }` | `{ 'key': 'value' }` |
| Keys | strings only, in double quotes | any hashable type |
| Strings | double quotes only | single or double quotes |
| Boolean | `true` / `false` | `True` / `False` |
| Null | `null` | `None` |
| Comments | not supported | supported (`#`) |
| Trailing comma | not allowed | allowed |
| What it is | **text** (a string or a file) | an **object in memory** |

The last row is the important one. JSON is a *text format for exchanging data*; a dictionary is a *data structure in memory*. A JSON document is like a letter in an envelope: you cannot do arithmetic on a letter, you have to open it and read the numbers out first. Python's `json` module converts between the two.

:::challenge title="Practice 1: find the JSON errors"
Each snippet below is **invalid** JSON. Find the error in each, then check your answers. The box under the snippets lets Python's parser confirm that all four are rejected.

1. `{ 'name': 'Ahmad', 'age': 20 }`
2. `{ "name": "Ahmad", "age": 20, }`
3. `{ "valid": True, "count": None }`
4. `{ "name": "Ahmad" // student }`

```python run
import json

snippets = [
    "{ 'name': 'Ahmad', 'age': 20 }",
    '{ "name": "Ahmad", "age": 20, }',
    '{ "valid": True, "count": None }',
    '{ "name": "Ahmad" // student }',
]
for n, text in enumerate(snippets, start=1):
    try:
        json.loads(text)
        print(n, "valid")
    except json.JSONDecodeError as err:
        print(n, "invalid ->", err.msg)
```
---
1. **Single quotes.** JSON strings and keys need double quotes.
2. **Trailing comma** after `20`.
3. **`True` and `None` are Python**, not JSON. JSON writes `true` and `null`.
4. **Comments** are not allowed in JSON.

The corrected versions: `{ "name": "Ahmad", "age": 20 }`, the same again, `{ "valid": true, "count": null }` and `{ "name": "Ahmad" }`.
:::

:::exercise id=j1 title="Is it valid JSON?"
Complete `is_valid_json(text)` so that it returns `True` if `text` is valid JSON and `False` if it is not. Let the parser decide: try `json.loads` and catch `json.JSONDecodeError`.

```python
import json

def is_valid_json(text):
    return True

print(is_valid_json('{ "name": "Ahmad", "age": 20 }'), is_valid_json("{ 'name': 'Ahmad' }"))
```

```python check
import json
assert is_valid_json('{ "name": "Ahmad", "age": 20 }') is True, "this one is valid JSON"
assert is_valid_json('[1, 2, "abc", true, null]') is True, "an array is valid JSON too"
assert is_valid_json("{ 'name': 'Ahmad', 'age': 20 }") is False, "single quotes are not valid JSON"
assert is_valid_json('{ "name": "Ahmad", "age": 20, }') is False, "a trailing comma is not valid JSON"
assert is_valid_json('{ "valid": True, "count": None }') is False, "True and None are Python, not JSON"
assert is_valid_json('{ "name": "Ahmad" // student }') is False, "comments are not valid JSON"
```
:::

**Read more:** [Introducing JSON](https://www.json.org/json-en.html) (the whole format on one page, with syntax diagrams)

## 2 · The `json` module

Python includes a built-in `json` module: no installation needed, just `import json`. It does two things (slide 11):

- **Serialisation**: a Python object → JSON text.
- **Deserialisation** (parsing): JSON text → a Python object.

Each direction comes in two versions, one for a **string** in memory and one for a **file**, which gives four functions (slide 12):

![A Python object on the left. json.dumps turns it into a JSON string in memory and json.loads turns the string back into an object. json.dump writes it to a JSON file on disk and json.load reads the file back into an object.](figures/json-functions.svg)

<p class="caption">Left to right is serialising; right to left is parsing. The top pair works with a string, the bottom pair with a file.</p>

| Function | Direction | Works with |
|---|---|---|
| `json.dumps(obj)` | Python object → JSON | a **string** (returned) |
| `json.dump(obj, file)` | Python object → JSON | a **file** (written) |
| `json.loads(string)` | JSON → Python object | a **string** |
| `json.load(file)` | JSON → Python object | a **file** |

The slides' way to remember it: the functions with an **s** (`dumps`, `loads`) work with **s**trings; without the s (`dump`, `load`) they work with files. So the function that converts a Python dictionary straight to a JSON *file* is `json.dump()`.

**Read more:** [json — JSON encoder and decoder](https://docs.python.org/3/library/json.html) (Python documentation)

## 3 · Serialising: Python to JSON

### 3.1 · `json.dumps()`: to a string (slide 14)

```python run
import json

student = {
    "name": "Rama Saed",
    "major": "CS",
    "age": 21,
    "GPA": 3.0
}
student_json = json.dumps(student)
print(student_json)
print(type(student_json))  # <class 'str'>

print(json.dumps(student, indent=4))          # pretty printing
print(json.dumps(student, sort_keys=True))    # keys in alphabetical order
```

`dumps` returns an ordinary Python **string**. It looks like the dictionary, but it is text: `student_json["name"]` would fail. `indent=4` puts each pair on its own line, indented by 4 spaces, and `sort_keys=True` orders the keys alphabetically.

> **Side note: what `dumps` accepts.** The slide says "input must be a Python dict". Current Python serialises any JSON-compatible object: a list becomes a JSON array, and a single string, number, `True`, `False` or `None` is valid input too, so `json.dumps([1, 2, 3])` gives `'[1, 2, 3]'`. Read more: [json.dumps](https://docs.python.org/3/library/json.html#json.dumps).

### 3.2 · How Python types become JSON types (slide 15)

| Python | JSON | Python example | JSON result |
|---|---|---|---|
| `dict` | object | `{"a": 1}` | `{"a": 1}` |
| `list` | array | `[1, 2, 3]` | `[1, 2, 3]` |
| `tuple` | array | `(1, 2, 3)` | `[1, 2, 3]` |
| `str` | string | `"hello"` | `"hello"` |
| `int` | number | `42` | `42` |
| `float` | number | `3.14` | `3.14` |
| `True` | true | `True` | `true` |
| `False` | false | `False` | `false` |
| `None` | null | `None` | `null` |

Python's `None` becomes JSON's **`null`**: JSON has no `None`, no `nil` and no `undefined`.

> **Predict first.** The dictionary below holds a tuple, a `True` and a `None`. What will the JSON text look like, and what comes back after `json.loads`?

```python run
import json

data = {"scores": (90, 85), "passed": True, "advisor": None}
text = json.dumps(data)
print(text)

back = json.loads(text)
print(back)
print(type(data["scores"]).__name__, "->", type(back["scores"]).__name__)
```

Both `list` and `tuple` become a JSON array, and an array always comes back as a `list`: **the tuple's identity is lost** in the round trip. `True` and `None` come back unchanged, because `true` and `null` map straight back.

### 3.3 · `json.dump()`: to a file (slide 16)

`dump` (no s) takes a second argument, an open file, and writes the JSON text into it instead of returning it.

```python run
import json, os

student_data = {
    "name": "Rama Saed",
    "major": "CS",
    "age": 21,
    "GPA": 3.0,
    "Friends": [
        {"name": "Zain", "hobbies": ["Shopping", "Running"]},
        {"name": "Lina", "hobbies": ["Movies", "Swimming"]}
    ],
    "address": {"work": "amman", "company": "Orange"}
}
# Write to file using json.dump()
filename = open("rama_data.json", mode="w", encoding="utf-8")
json.dump(student_data, filename)
filename.close()

with open("rama_data.json", encoding="utf-8") as f:
    print(f.read())               # the file now holds this text
os.remove("rama_data.json")       # tidy up
```

| | `json.dumps(obj)` | `json.dump(obj, file)` |
|---|---|---|
| Result | **returns** a string | **writes** to a file; returns `None` |
| Use it for | printing, sending over a network | saving to disk |

Swapping the two gives a `TypeError` that names the problem: `json.dump(data)` says `dump() missing 1 required positional argument: 'fp'` (the file), and `json.dumps(data, f)` says `dumps() takes 1 positional argument but 2 were given`.

Always pass `encoding="utf-8"` when you open the file, so that it reads the same on every computer, and close the file when you have finished writing.

> **Look out: `str(data)` is not JSON.** `str(data)` and `print(data)` show Python's own notation, with `'single quotes'`, `True` and `None`. Writing that to a file with `f.write(str(data))`, or copying printed output into a `.json` file, gives text that `json.loads` rejects. To get JSON text, always go through `json.dumps` or `json.dump`.

### 3.4 · Formatting parameters and the `with` statement (slide 17)

```python run
import json, os

data = {"name": "Ahmad", "age": 20}

# Pretty-print to file with indent
with open("pretty.json", "w", encoding="utf-8") as f:   # the slide omits encoding; always give it
    json.dump(data, f, indent=4)

# Sort keys and use separators
with open("sorted.json", "w", encoding="utf-8") as f:
    json.dump(data, f, sort_keys=True, separators=(", ", ": "))

for name in ("pretty.json", "sorted.json"):
    with open(name, encoding="utf-8") as f:
        print(f.read())

city = {"city": "عمّان"}
print(json.dumps(city))                       # non-ASCII characters are escaped by default
print(json.dumps(city, ensure_ascii=False))   # keep them readable

os.remove("pretty.json"); os.remove("sorted.json")
```

| Parameter | What it does |
|---|---|
| `indent` | number of spaces per level; turns on pretty printing |
| `sort_keys` | `True` sorts the keys alphabetically (all keys must be of one type) |
| `separators` | `(item separator, key separator)`; `(",", ":")` gives the most compact text |
| `ensure_ascii` | `True` (default) escapes non-ASCII characters as `\uXXXX`; `False` writes them as they are |

The same four parameters work in `dumps` and in `dump`. The examples above also use the **`with` statement**, the slides' best practice for files: it closes the file automatically when the block ends, even if an error occurs, so there is no `close()` to forget. Section 5.2 comes back to it.

> **Look out.** For Arabic text, write with `ensure_ascii=False` **and** open the file with `encoding="utf-8"`. Without the first you get escapes such as `\u0639\u0645\u0651\u0627\u0646` for `عمّان` (still valid JSON, but unreadable); without the second the file may be written in your computer's local encoding and break on another machine.

:::exercise id=j2 title="Save your favourite movies"
The slide's "Try it": a list of your three favourite movies, each a dictionary with `title`, `year` and `rating`, written to a file with `indent=2`. Complete `save_movies(movies, path)` so that it writes `movies` to the file `path` as JSON with `indent=2`, using a `with` block, UTF-8 encoding, and non-ASCII characters kept readable.

```python
import json, os

def save_movies(movies, path):
    ...

movies = [{"title": "Theeb", "year": 2014, "rating": 7.2},
          {"title": "Inception", "year": 2010, "rating": 8.8},
          {"title": "فرحة", "year": 2021, "rating": 8.1}]
save_movies(movies, "movies.json")
if os.path.exists("movies.json"):
    with open("movies.json", encoding="utf-8") as f:
        print(f.read())
```

```python check
import json, os
m = [{"title": "Theeb", "year": 2014, "rating": 7.2}, {"title": "فرحة", "year": 2021, "rating": 8.1}]
save_movies(m, "movies_check.json")
assert os.path.exists("movies_check.json"), "the file was not written"
with open("movies_check.json", encoding="utf-8") as f:
    text = f.read()
os.remove("movies_check.json")
if os.path.exists("movies.json"): os.remove("movies.json")
assert json.loads(text) == m, "the file must contain the movies as JSON"
assert '\n  {' in text and '\n    "title"' in text, "use indent=2"
assert "فرحة" in text, "keep non-ASCII characters readable: ensure_ascii=False"
```
:::

### 3.5 · Keys that JSON cannot have (slide 18)

A JSON key is always a string. A Python dictionary key can be any hashable object, including a tuple, and that is where serialising can fail:

```python run
import json

student = {("first", "second"): "Rama", "GPA": 3.0}
try:
    json.dumps(student)
except TypeError as err:
    print("TypeError:", err)
```

So **a Python tuple cannot be used as a JSON key**: the answer is simply no, and `json.dumps` raises `TypeError`. The same is true for any key that is not one of the five types named in the message. (If you build a string yourself first, for example `"first-second"`, that works, but then the key *is* a string, and nothing turns it back into a tuple.)

| Key type in Python | `json.dumps` |
|---|---|
| `str` | written as it is |
| `int`, `float`, `bool`, `None` | accepted, but **converted to a string** |
| `tuple` (and any other type) | **`TypeError`** |

> **Side note: non-string keys.** The slide says "JSON keys MUST be strings. Non-string Python keys will raise a TypeError", next to a list of valid key types: `str`, `int`, `float`, `bool`, `None`. Current Python resolves this as follows: only keys *outside* that list (such as a tuple) raise `TypeError`; an `int`, `float`, `bool` or `None` key is silently **converted to a string**, so it does not come back as it went in, as the next box shows. Read more: [json: encoders and decoders](https://docs.python.org/3/library/json.html#json.JSONEncoder).

```python run
import json

by_id = {1: "Ahmad", 2: "Sara", None: "unknown"}
text = json.dumps(by_id)
print(text)                      # the keys are now the strings "1", "2" and "null"

back = json.loads(text)
print(back)
print(1 in back, "1" in back)    # the integer key is gone
```

> **Look out: values that JSON cannot hold.** The mapping table is the complete list. A `set`, a `date` or `datetime`, and a NumPy number such as `df["age"].sum()` (an `int64`) all raise `TypeError: Object of type … is not JSON serializable`. Convert them first (`list(s)`, `d.isoformat()`, `int(n)`), or pass `default=str` to `dumps`, which turns anything unknown into its text form: `json.dumps({"exported": date(2024, 12, 1)}, default=str)` gives `{"exported": "2024-12-01"}`.

> **Beyond the slides: `NaN` is not JSON.** Python writes a missing number as `NaN`: `json.dumps({"gpa": float("nan")})` gives `{"gpa": NaN}`, which is **not** valid JSON, and other languages may refuse to read it. Pandas' own `to_json` writes `null` instead, which is one reason to export DataFrames with Pandas (Section 6). `allow_nan=False` makes `dumps` raise an error rather than write `NaN`. Read more: [json: infinite and NaN number values](https://docs.python.org/3/library/json.html#infinite-and-nan-number-values).

## 4 · Parsing: JSON strings to Python

### 4.1 · `json.loads()`: the round trip (slide 20)

`loads` is the reverse of `dumps`: it reads JSON text and builds the Python object.

```python run
import json

# Step 1: Create a Python dictionary
student_data = {"name": "Rama Saed", "major": "CS",
                "age": 21, "GPA": 3.0,
                "Friends": [{"name": "Zain", "hobbies": ["Shopping", "Running"]},
                            {"name": "Lina", "hobbies": ["Movies", "Swimming"]}],
                "address": {"work": "amman", "company": "Orange"}}

# Step 2: Serialize to JSON string
student_json = json.dumps(student_data)
print(type(student_json))  # <class 'str'>

# Step 3: Deserialize back to Python dict
student_data_d = json.loads(student_json)
print(type(student_data_d))  # <class 'dict'>
print(student_data_d)
print(student_data_d == student_data)
```

Python dict → `json.dumps()` → JSON string → `json.loads()` → Python dict. The types follow the mapping table read from right to left: object → `dict`, array → `list`, string → `str`, a number written without a decimal point or exponent → `int`, otherwise → `float`, `true`/`false` → `True`/`False`, `null` → `None`.

### 4.2 · Reaching into nested data (slide 21)

Once parsed, JSON is ordinary dictionaries and lists, so you reach a value by chaining keys and positions, one step per level.

```python run
import json

json_string = '''
{
  "name": "Rama Saed",
  "age": 21,
  "Friends": [
    {"name": "Zain", "hobbies": ["Shopping"]}
  ],
  "address": {"work": "amman"}
}
'''
data = json.loads(json_string)

# Access nested values
print(data["name"])             # Rama Saed
print(data["Friends"][0])       # {'name': 'Zain', 'hobbies': ['Shopping']}
print(data["address"]["work"])  # amman

print(data.get("email", "N/A")) # a key that is missing: no error, a default instead
```

| Pattern | Meaning |
|---|---|
| `data["key"]` | direct access |
| `data["list"][0]` | an element of an array, by position |
| `data["obj"]["key"]` | a key inside a nested object |
| `data.get("key", default)` | safe access: the default instead of an error |

> **Look out.** `data["email"]` on a missing key raises `KeyError` and stops your program. Real JSON often has optional fields, so use `data.get("email", "N/A")` wherever a key might be absent. Read a path such as `data["Friends"][0]["hobbies"][0]` from left to right, asking at every step: *is this a dict (use a key) or a list (use a position)?*

:::exercise id=j3 title="The first friend's first hobby"
The slide's "Try it". Complete `first_friend(json_string)`: parse the JSON text and return a tuple `(name, hobby)` with the **first** friend's name and that friend's **first** hobby. If the student has no `"Friends"` key, or the list is empty, return `("N/A", "N/A")`.

```python
import json

def first_friend(json_string):
    ...

text = '{"name": "Rama Saed", "Friends": [{"name": "Zain", "hobbies": ["Shopping", "Running"]}]}'
print(first_friend(text))
```

```python check
import json
t = '{"name": "Rama Saed", "age": 21, "Friends": [{"name": "Zain", "hobbies": ["Shopping", "Running"]}, {"name": "Lina", "hobbies": ["Movies"]}]}'
assert first_friend(t) == ("Zain", "Shopping"), f"expected ('Zain', 'Shopping'), got {first_friend(t)}"
assert first_friend('{"name": "Omar"}') == ("N/A", "N/A"), "no Friends key: return ('N/A', 'N/A')"
assert first_friend('{"name": "Omar", "Friends": []}') == ("N/A", "N/A"), "an empty list of friends: return ('N/A', 'N/A')"
```
:::

**Read more:** [Working with JSON data in Python](https://realpython.com/python-json/) (Real Python)

## 5 · Reading JSON files

### 5.1 · `json.load()`: from a file (slide 23)

`load` (no s) takes an open file, reads **all** of it, and parses it into a Python object. `data/rama_data.json` is the file that the `dump` example of Section 3.3 wrote.

```python run
import json

# Open and read the JSON file
jsonfile = open("data/rama_data.json", mode='r', encoding='utf-8')
student_data = json.load(jsonfile)
jsonfile.close()

print(student_data)
print(type(student_data))  # <class 'dict'>

# Iterate over key-value pairs
for k, v in student_data.items():
    print(f"{k}: {v}")

# Access nested values
print(student_data['address']['work'])  # amman
```

| | `json.loads(string)` | `json.load(file_object)` |
|---|---|---|
| Input | a string that is already in memory | an open file |
| Reads | the string | the whole file, then parses it |

> **Look out.** `load` and `loads` are easy to swap. `json.load("data.json")` fails with `AttributeError: 'str' object has no attribute 'read'`, because a file *name* is not an open file; `json.loads(file)` fails with `TypeError`, because a file is not a string. Remember the **s** for **s**tring.

### 5.2 · Best practice: the `with` statement (slide 24)

```python
# Without with (not recommended)
f = open("data.json", "r", encoding="utf-8")
data = json.load(f)
f.close()  # Easy to forget!
# If an error occurs before close(), the file stays open (a resource leak)

# With with (recommended)
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
# File auto-closed here, even if an error occurred inside the block
```

Three reasons to use `with`: **automatic clean-up** (the file is closed when the block ends), **exception safety** (it is closed even after an error), and **cleaner code** (no explicit `close()`). The complete pattern for changing a JSON file is read, modify, write back:

```python run
import json, os, shutil

shutil.copyfile("data/rama_data.json", "rama_copy.json") # work on a copy of the file

with open("rama_copy.json", "r", encoding="utf-8") as f:  # 1. read
    data = json.load(f)

data["GPA"] = 3.4                                         # 2. modify, as a normal dictionary
data["Friends"].append({"name": "Omar", "hobbies": ["Chess"]})

with open("rama_copy.json", "w", encoding="utf-8") as f:  # 3. write back
    json.dump(data, f, indent=2)

with open("rama_copy.json", encoding="utf-8") as f:
    print(f.read())
os.remove("rama_copy.json")
```

### 5.3 · When things go wrong (slide 25)

Three errors account for almost every JSON problem: the file is not there, the text is not valid JSON, or a key is missing.

```python run
import json

# Handle missing file
try:
    with open("nonexistent.json", "r", encoding="utf-8") as f:
        data = json.load(f)
except FileNotFoundError:
    print("Error: File not found!")

# Handle invalid JSON
try:
    bad_json = '{"name": "Ahmad", age: 20}'  # Missing quotes around 'age'
    data = json.loads(bad_json)
except json.JSONDecodeError as e:
    print(f"JSON Error: {e}")

# Handle missing keys safely
data = {"name": "Ahmad"}
email = data.get("email", "not provided")
print(email)
```

The `JSONDecodeError` message says what the parser expected and **where**: line 1, column 19 is the `a` of the unquoted `age`. Always wrap file and parsing operations in `try`/`except` in code that others will run; the usual exceptions are `FileNotFoundError`, `json.JSONDecodeError` and `KeyError`.

### 5.4 · Iterating over JSON data (slide 26)

```python run
import json

with open("data/rama_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# 1. Iterate over all keys
for key in data:
    print(key)

# 2. Iterate over key-value pairs
for key, value in data.items():
    print(f"{key}: {value}")

# 3. Iterate over a nested array
for friend in data["Friends"]:
    print(f"Name: {friend['name']}")
    for hobby in friend["hobbies"]:
        print(f"  - {hobby}")

# 4. Check if key exists
if "address" in data:
    print(data["address"])
```

| Dictionary tool | Gives |
|---|---|
| `.keys()` | all keys |
| `.values()` | all values |
| `.items()` | (key, value) pairs |
| `.get(k, d)` | the value for `k`, or `d` if `k` is missing |
| `k in data` | `True` if the key exists |

When the top-level element of a file is an array `[ ]`, `json.load()` returns a Python **list**, and you loop over it directly: `for student in data:`.

:::exercise id=j4 title="Practice 2: read and process students.json"
`data/students.json` is the slide's file: a JSON array of five students, each with `name`, `gpa` and `major`. Complete `summarise(path)`: read the file with `json.load()` and return a dictionary with these keys:

- `"names"`: the list of all student names, in file order;
- `"average"`: the average GPA, rounded to 2 decimals;
- `"above"`: the names of the students with GPA **greater than** 3.5;
- `"per_major"`: a dictionary `{major: number of students}`;
- `"top"`: the name of the student with the highest GPA.

```python
import json

def summarise(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {"names": [], "average": 0, "above": [], "per_major": {}, "top": None}

print(summarise("data/students.json"))
```

```python check
import json
r = summarise("data/students.json")
assert r["names"] == ["Ahmad", "Sara", "Zaid", "Lina", "Omar"], f"names: {r['names']}"
assert r["average"] == 3.42, f"the average GPA is (3.5+3.8+2.9+3.2+3.7)/5 = 3.42, got {r['average']}"
assert r["above"] == ["Sara", "Omar"], f"GPA > 3.5 (3.5 itself does not count): {r['above']}"
assert r["per_major"] == {"CS": 2, "AI": 2, "DS": 1}, f"per_major: {r['per_major']}"
assert r["top"] == "Sara", f"top: {r['top']}"
```
:::

**Read more:** [json — JSON encoder and decoder](https://docs.python.org/3/library/json.html) (Python documentation: `load`, `JSONDecodeError`)

## 6 · Writing a DataFrame to JSON

### 6.1 · `to_json()` (slide 29)

A DataFrame writes itself to JSON with `to_json`. The slide's example reads a CSV file, renaming its columns and fixing a type on the way, and saves it as JSON.

```python run
import os
import pandas as pd
import numpy as np

# Read CSV into DataFrame
students = pd.read_csv("data/students5.csv",
    names=['id', 'name', 'major', 'age', 'year', 'gpa'],
    header=0,
    dtype={'year': np.int16}
)
print(students)

# Write DataFrame to JSON file
students.to_json("students.json")
with open("students.json", encoding="utf-8") as f:
    print(f.read())

print(students.to_json(orient="records"))    # without a file name, to_json returns the text
os.remove("students.json")
```

Look at the first output: it is organised **by column**. Each column name maps to an object whose keys are the row labels `"0"`, `"1"`, … That is the default, `orient='columns'`. The second output, `orient='records'`, is organised **by row**, which is usually what you want.

| `to_json()` parameter | Meaning |
|---|---|
| `orient` | the shape of the JSON: `'columns'` (default), `'records'`, `'index'`, … |
| `lines` | `True` writes JSON Lines: one record per line (needs `orient='records'`) |
| `indent` | spaces for pretty printing |
| `force_ascii` | `True` (default) escapes non-ASCII characters; `False` keeps them (Pandas' name for `ensure_ascii`) |
| `date_format` | `'iso'` writes date columns as text such as `2024-12-01T00:00:00.000`; without it they are written as a number of milliseconds, a default that Pandas 3 deprecates |

> **Side note: `index=False`.** The slide writes `students.to_json("./students.json", index=False)` and says it "excludes row numbers". Current Pandas ignores `index=False` with the default `orient='columns'`: the row labels `"0"`, `"1"`, … are still written, because in that shape they are the keys. To leave the row labels out, choose a shape that has none, `orient='records'`; `index=False` has an effect only with `orient='split'` and `'table'`. Read more: [DataFrame.to_json](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_json.html).

### 6.2 · The `orient` options (slide 30)

![A small table with the columns name, age and gpa and the rows Ahmad and Sara. With orient records the JSON is a list with one object per row. With orient columns it is one object per column, keyed by the row labels. With orient index it is one object per row label.](figures/json-orient.svg)

<p class="caption">The same six values in three shapes. <code>orient="records"</code> gives row-based output: a list with one object per row.</p>

```python run
import pandas as pd

df = pd.DataFrame({"name": ["Ahmad", "Sara"], "age": [20, 22], "gpa": [3.5, 3.8]})

print(df.to_json(orient="records"))   # row-based: most common for APIs
print(df.to_json(orient="columns"))   # the default: column-based
print(df.to_json(orient="index"))     # row labels as keys
print(df.to_json(orient="records", lines=True))   # JSON Lines: one object per line
```

| `orient` | Shape | Use it for |
|---|---|---|
| `"records"` | `[{row}, {row}, …]`: a list of row objects | web APIs, JavaScript, most exchanges |
| `"columns"` | `{column: {row label: value}}` | the default; column-wise storage |
| `"index"` | `{row label: {column: value}}` | lookups by row label |

So the orient that gives **row-based** JSON is `"records"`. Use it when you build a REST API or send data to a JavaScript front end.

:::challenge title="Practice 3: CSV data to two JSON formats"
The slide's practice. Run the box, compare the two outputs, and answer: **which format would you use for a web API, and why?**

```python run
import pandas as pd

# Sample CSV data
data = {
    "Product": ["Laptop", "Phone", "Tablet"],
    "Price": [999, 699, 399],
    "Stock": [50, 200, 100]
}
df = pd.DataFrame(data)

# Task 1: records-oriented JSON
print(df.to_json(orient="records", indent=2))

# Task 2: columns-oriented JSON
print(df.to_json(orient="columns", indent=2))
```
---
**`orient="records"`.** Each product is one complete object, `{"Product": "Laptop", "Price": 999, "Stock": 50}`, so the receiver can loop over the list and handle one product at a time, add or remove a product without touching the others, and never needs the row labels `"0"`, `"1"`, `"2"`, which mean nothing outside Pandas. In the columns format a single product is spread over three places. With a file name as the first argument, as on the slide (`df.to_json("products_records.json", orient="records", indent=2)`), the same text is written to a file.
:::

:::exercise id=j5 title="Practice 3 bonus: export the expensive items"
Complete `expensive_json(df)`: keep the rows whose `Price` is **greater than 500** and return them as a JSON **string** with `orient="records"` and `indent=4`.

```python
import pandas as pd

def expensive_json(df):
    return df.to_json()

products = pd.DataFrame({"Product": ["Laptop", "Phone", "Tablet"],
                         "Price": [999, 699, 399],
                         "Stock": [50, 200, 100]})
print(expensive_json(products))
```

```python check
import json
import pandas as pd
p = pd.DataFrame({"Product": ["Laptop", "Phone", "Tablet", "Monitor"], "Price": [999, 699, 399, 500], "Stock": [50, 200, 100, 30]})
text = expensive_json(p)
assert isinstance(text, str), "return the JSON text (to_json without a file name)"
rows = json.loads(text)
assert isinstance(rows, list), "use orient='records': the result should be a list of row objects"
assert rows == [{"Product": "Laptop", "Price": 999, "Stock": 50}, {"Product": "Phone", "Price": 699, "Stock": 200}], f"keep only Price > 500 (500 itself does not count): {rows}"
assert '\n        "Product"' in text, "use indent=4"
```
:::

## 7 · Reading JSON into a DataFrame

### 7.1 · `pd.read_json()` (slide 33)

```python run
import os
import pandas as pd

pd.read_csv("data/students5.csv").head(3).to_json("students.json", orient="records")   # the file to read

# Read JSON file into DataFrame
students = pd.read_json("students.json")
print(students)
students.info()
os.remove("students.json")
```

| `read_json()` parameter | Values | Purpose |
|---|---|---|
| `orient` | `"records"`, `"columns"`, … | say which shape the JSON has |
| `lines` | `True` / `False` | read JSON Lines |
| `dtype` | a dict of types | override column types |
| `convert_dates` | `True` / `False` | detect date columns automatically |

Pandas detects the shape of simple JSON by itself; state `orient` explicitly for anything unusual.

> **Look out: JSON text is not a file name.** `pd.read_json` expects a **path** (or a URL, or an open file). Handing it the JSON text itself, `pd.read_json('[{"a": 1}]')`, gives a `FutureWarning` in Pandas 2.2 and fails in Pandas 3, which looks for a file with that name. Wrap text in `io.StringIO`, as the next box does. Also check `dtypes` after reading: an ID such as `"007"` is read as the number 7 unless you pass `dtype={"id": str}`.

### 7.2 · Different JSON structures (slide 34)

```python run
import io
import pandas as pd

# Array of records
records = '[{"name": "A", "gpa": 3.5}, {"name": "B", "gpa": 3.2}]'
print(pd.read_json(io.StringIO(records), orient="records"))

# JSON Lines (.jsonl): each line is a separate JSON object
jsonl = '{"name": "A", "gpa": 3.5}\n{"name": "B", "gpa": 3.2}\n'
print(pd.read_json(io.StringIO(jsonl), lines=True))
```

> **Look out: "Extra data" and "Trailing data".** A JSON file holds **one** value. `Extra data` (from `json.load`) or `Trailing data` (from `pd.read_json`) means the file holds several: either it is JSON Lines (pass `lines=True`), or something was appended to it. To add a record, read the file, change the Python object and write the whole file again (Section 5.2).

With files, the calls are the slide's: `pd.read_json("records.json", orient="records")` and `pd.read_json("data.jsonl", lines=True)`. `read_json` can also read straight from a **URL**, `pd.read_json("https://api.example.com/data")`, which Section 8.1 does with a real API. The fourth structure, **nested** JSON, needs its own tool.

**Read more:** [pandas.read_json](https://pandas.pydata.org/docs/reference/api/pandas.read_json.html) (Pandas reference)

### 7.3 · `pd.json_normalize()`: flattening nested JSON (slide 35)

A DataFrame is flat: rows and columns. Real JSON is nested: objects inside objects, lists inside objects. `read_json` leaves the nested parts packed inside single cells. **`pd.json_normalize()`** is the Pandas function that flattens nested JSON into a flat table.

![Two nested records, Rama and Zaid, each with an address object and a list of courses. json_normalize of the data gives one row per record, with the address fields as columns address.city and address.country. With record_path courses and meta name it gives one row per course, three rows, with the student's name repeated on each.](figures/json-normalize.svg)

<p class="caption">Nested objects become columns named <code>parent.child</code>. A nested list is opened into rows with <code>record_path</code>, and <code>meta</code> copies fields of the parent onto each row.</p>

```python run
import pandas as pd

# Nested JSON data
data = [
    {
        "name": "Rama",
        "address": {"city": "Amman", "country": "Jordan"},
        "courses": [
            {"code": "CS101", "grade": "A"},
            {"code": "AI201", "grade": "B+"}
        ]
    },
    {
        "name": "Zaid",
        "address": {"city": "Irbid", "country": "Jordan"},
        "courses": [
            {"code": "DS301", "grade": "A-"}
        ]
    }
]

# Flatten nested objects (address fields become columns)
df1 = pd.json_normalize(data)
print(df1.columns.tolist())
print(df1[["name", "address.city", "address.country"]])

# Flatten nested array (courses) with parent meta
df2 = pd.json_normalize(data, record_path='courses', meta=['name'])
print(df2)

print(pd.json_normalize(data, sep='_').columns.tolist())   # address_city instead of address.city
```

`json_normalize` takes **Python objects** (the result of `json.load` or `json.loads`), not a file name. Two arguments do most of the work: `record_path` names the list to open into rows, and `meta` lists the parent's fields to repeat on every row. `sep='_'` changes the separator in the column names.

> **Side note: `record_path` with a clashing name.** The slide flattens Rama's friends with `pd.json_normalize(data, record_path='Friends', meta=['name', 'age'])`. Current Pandas raises `ValueError: Conflicting metadata name name, need distinguishing prefix`, because each friend has a `name` and so does the student. Give one side a prefix, as below: `record_prefix='friend_'` renames the friends' columns (`meta_prefix` would rename the student's). Read more: [pandas.json_normalize](https://pandas.pydata.org/docs/reference/api/pandas.json_normalize.html).

```python run
import json
import pandas as pd

with open("data/rama_data.json", encoding="utf-8") as f:
    data = json.load(f)

friends = pd.json_normalize(data, record_path='Friends', meta=['name', 'age'], record_prefix='friend_')
print(friends)
```

:::exercise id=j6 title="Practice 4: university.json to a DataFrame"
`data/university.json` is the slide's file: a university with a list of `departments`, each with a `name`, a number of `students` and a list of `courses`. The starter already loads it with `json.load()`. Complete `departments_summary(data)` so that it returns a DataFrame built with `pd.json_normalize(data["departments"])`, with a new column `course_count` (the number of courses of each department), keeping only the columns `name`, `students` and `course_count`, sorted so that the department with the **most students** comes first, with a fresh index.

```python
import json
import pandas as pd

def departments_summary(data):
    df = pd.json_normalize(data)
    return df

with open("data/university.json", encoding="utf-8") as f:
    university = json.load(f)
summary = departments_summary(university)
print(summary)
print(summary.to_json(orient="records"))      # what "departments_summary.json" would contain
```

```python check
import json
import pandas as pd
with open("data/university.json", encoding="utf-8") as f:
    u = json.load(f)
r = departments_summary(u)
assert isinstance(r, pd.DataFrame), "return a DataFrame"
assert list(r.columns) == ["name", "students", "course_count"], f"columns should be name, students, course_count; got {list(r.columns)}"
assert r["name"].tolist() == ["CS", "AI", "DS"], f"most students first: {r['name'].tolist()}"
assert r["course_count"].tolist() == [3, 3, 3], "course_count is the length of each courses list: df['courses'].apply(len)"
u2 = {"university": "X", "departments": [{"name": "A", "students": 5, "courses": ["c1"]}, {"name": "B", "students": 9, "courses": ["c1", "c2"]}]}
r2 = departments_summary(u2)
assert r2["name"].tolist() == ["B", "A"] and r2["course_count"].tolist() == [2, 1] and list(r2.index) == [0, 1], "sort by students, descending, and reset the index"
```
:::

## 8 · JSON in the real world

### 8.1 · Working with APIs (slide 38)

Most modern web APIs return their data as JSON, so collecting data from an API means: request a URL, receive JSON text, parse it. The slide uses the free test API `jsonplaceholder.typicode.com`. A browser page cannot call it from Python, so `data/users.json` holds a saved copy of what the API returns for its first three users, in exactly the API's structure:

```python run
import json
import pandas as pd

with open("data/users.json", encoding="utf-8") as f:    # a saved API response
    users = json.load(f)

data = users[0]                                         # what .../users/1 returns
print(f"Name: {data['name']}")
print(f"Email: {data['email']}")
print(f"City: {data['address']['city']}")

# With pandas
users_df = pd.read_json("data/users.json")
print(users_df[['name', 'email', 'phone']].head())

flat = pd.json_normalize(users)                         # address and company are nested objects
print(flat[['name', 'address.city', 'company.name']])
```

The same against the live API, which opens in Colab. In the first half, the slide's code, `urlopen` sends the request, `response.read()` returns the JSON as bytes, and `json.loads` parses it. The second half fetches all users with the `requests` library: `requests.get(url, timeout=10)` sends the request, `raise_for_status()` stops on an error status such as 404, and `.json()` parses the response, ready for `pd.json_normalize`. The slide's one-line alternative, `pd.read_json(url)`, also works, but it has no timeout.

```python colab
import json
import urllib.request
import pandas as pd
import requests

# Fetch JSON data from a public API (the slide's way, with the standard library)
url = "https://jsonplaceholder.typicode.com/users/1"
try:
    with urllib.request.urlopen(url, timeout=10) as response:   # urlopen raises HTTPError (an OSError) on a 404 or 500
        data = json.loads(response.read())
    print(f"Name: {data['name']}")
    print(f"Email: {data['email']}")
    print(f"City: {data['address']['city']}")
except OSError as err:                       # no connection, or the server did not answer
    print("Could not reach the API:", err)

# All users, with the requests library, into a DataFrame
url_all = "https://jsonplaceholder.typicode.com/users"
try:
    r = requests.get(url_all, timeout=10)    # give up after 10 s
    r.raise_for_status()                     # stop on 404, 500, ...
    users = r.json()                         # json.loads on the response text
    users_df = pd.json_normalize(users)
    print(users_df[['name', 'email', 'phone', 'address.city']].head())
except requests.RequestException as err:
    print("Could not reach the API:", err)
```

Free APIs to practise on (slide 38): `jsonplaceholder.typicode.com` (testing), `openweathermap.org` (weather; needs a free API key) and `restcountries.com` (countries).

> **Beyond the slides: the `requests` library.** Most Python code calls APIs with the third-party `requests` library rather than `urllib`, as the second half of the Colab example does; install it with `pip install requests` (Colab already has it). You will use it in the web-scraping weeks and can use it in Project Stage 2. Read more: [Requests: quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) and the test API itself, [JSONPlaceholder](https://jsonplaceholder.typicode.com/).

> **Look out.** A network call can fail for reasons your code does not control: no connection, a slow server, a limit on the number of requests. Always set a `timeout`, catch the error, and check that the response has the keys you expect before you use them.

### 8.2 · Validating JSON data (slide 39)

Valid JSON is not the same as *correct data*. `{"age": "twenty"}` parses without complaint. Before you trust data from a file or an API, check that the required fields are there and have the right types.

```python run
import json

def validate_student(data):
    """Validate student JSON has required fields and correct types"""
    required = ["name", "age", "gpa", "major"]
    errors = []

    # Check required fields
    for field in required:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    # Validate types
    if "age" in data and not isinstance(data["age"], int):
        errors.append("'age' must be an integer")
    if "gpa" in data and not isinstance(data["gpa"], (int, float)):
        errors.append("'gpa' must be a number")
    if "gpa" in data and isinstance(data["gpa"], (int, float)):
        if not (0 <= data["gpa"] <= 4.0):
            errors.append("'gpa' must be between 0 and 4.0")

    return errors if errors else "Valid!"

# Test validation
test = {"name": "Ahmad", "age": "twenty", "gpa": 5.0}
print(validate_student(test))
print(validate_student({"name": "Sara", "age": 22, "gpa": 3.8, "major": "AI"}))
```

The first test reports three problems: `major` is missing, `age` is text, and `gpa` is out of range. Collecting **all** the errors in a list, instead of stopping at the first, tells the person who sent the data everything they need to fix in one go.

### 8.3 · Pretty printing and compact output (slide 40)

```python run
import json

data = {"name": "Ahmad", "courses":
  [{"code": "CS101"}, {"code": "AI201"}],
  "address": {"city": "Amman"}}

# Pretty print with indent
formatted = json.dumps(data, indent=4)
print(formatted)

# Compact output (minimize size)
compact = json.dumps(data, separators=(',', ':'))
print(compact)

for label, text in [("indent=4", formatted), ("indent=2", json.dumps(data, indent=2)),
                    ("default", json.dumps(data)), ("compact", compact)]:
    print(f"{label:9s} {len(text):4d} characters")
```

`indent=4` is for people: debugging and reading. `separators=(',', ':')` removes every optional space and is for machines: storing and sending. All four texts parse to exactly the same object; the size difference grows with the data and can be large for big files.

### 8.4 · A complete workflow: CSV → process → JSON (slide 41)

A typical small pipeline: read a CSV file, clean and enrich it, wrap the rows in a JSON document with some metadata, and save it.

```python run
import os
import pandas as pd
import json

# Step 1: Read CSV data
df = pd.read_csv("data/students5.csv")
print("Original shape:", df.shape)

# Step 2: Process and clean data
df['gpa'] = df['gpa'].round(2)
df['status'] = df['gpa'].apply(lambda x: 'Honor' if x >= 3.5 else 'Regular')

# Step 3: Convert to JSON-friendly format
records = df.to_dict(orient='records')

# Step 4: Add metadata and save
output = {
    "university": "University of Petra",
    "exported_date": "2024-12-01",
    "total_students": len(records),
    "students": records
}

# Step 5: Write with formatting
with open("student_report.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=4, ensure_ascii=False)

print("Export complete! Saved to student_report.json")
with open("student_report.json", encoding="utf-8") as f:
    print(f.read()[:330], "...")
os.remove("student_report.json")
```

`df.to_dict(orient='records')` is the in-memory twin of `to_json(orient='records')`: it gives a Python **list of dictionaries**, one per row, with ordinary Python numbers, which you can put inside a larger dictionary and hand to `json.dump`.

> **Beyond the slides: missing values and dates in the workflow.** `to_dict` keeps a missing value as `NaN`, which `json.dump` then writes as invalid JSON (Section 3.5), and a date column makes `json.dump` fail with `TypeError`. When your data has either, build the records through Pandas instead: `records = json.loads(df.to_json(orient="records", date_format="iso"))` gives `None` for missing values and text for dates. Passing `allow_nan=False` to `json.dump` makes a stray `NaN` raise an error rather than produce a broken file. Read more: [DataFrame.to_json](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_json.html).

:::challenge title="Practice 5: the Student Grade Analyzer mini project"
The slides' mini project brings the whole lesson together. Build a program that:

1. creates a JSON file with at least 10 students (name, ID, major, courses with grades);
2. reads the JSON file and loads it into Python;
3. calculates each student's GPA from their course grades;
4. finds the highest GPA, the lowest GPA, and the average GPA per major;
5. identifies the students on the Dean's List (GPA ≥ 3.5);
6. creates a Pandas DataFrame from the processed data;
7. exports two files, `deans_list.json` and `grade_report.json`;
8. pretty-prints a summary.

Bonus: add error handling and input validation. Which tool from this lesson does each step need? Decide, then compare with the plan. The exercise below is steps 3, 5 and 7 in miniature.
---
| Step | Tools |
|---|---|
| 1 | a list of dictionaries; `json.dump(students, f, indent=2)` in a `with` block |
| 2 | `with open(...) as f: students = json.load(f)`, inside `try`/`except FileNotFoundError, json.JSONDecodeError` |
| 3 | a loop or comprehension over each student's `"courses"` list: `sum(...) / len(...)` |
| 4 | `max(...)`, `min(...)` with `key=`, or a DataFrame and `groupby("major")["gpa"].mean()` |
| 5 | a list comprehension with `if s["gpa"] >= 3.5` |
| 6 | `pd.DataFrame(processed)`, or `pd.json_normalize(students, record_path="courses", meta=["name", "major"])` for one row per course |
| 7 | `df.to_json("deans_list.json", orient="records", indent=2)`; `json.dump(report, f, indent=4)` |
| 8 | `print(json.dumps(summary, indent=2))` |
| Bonus | a `validate_student` function like Section 8.2; `.get()` for optional fields |
:::

:::exercise id=j7 title="Practice 5 in miniature: the Dean's List"
Each student is a dictionary with a `name`, a `major` and a list of `courses`, and each course has a `code` and a `points` value from 0 to 4. Complete `deans_list(students)`:

1. compute each student's GPA as the **mean** of their course points, rounded to 2 decimals;
2. keep the students with GPA **≥ 3.5**;
3. return them as a JSON **string**: a list of objects `{"name": …, "gpa": …}`, highest GPA first, with `indent=2`.

```python
import json

def deans_list(students):
    return json.dumps([])

students = [
    {"name": "Ahmad", "major": "CS", "courses": [{"code": "CS101", "points": 4.0}, {"code": "CS102", "points": 3.0}]},
    {"name": "Sara",  "major": "AI", "courses": [{"code": "AI201", "points": 4.0}, {"code": "AI202", "points": 3.7}]},
]
print(deans_list(students))
```

```python check
import json
s = [
    {"name": "Ahmad", "major": "CS", "courses": [{"code": "CS101", "points": 4.0}, {"code": "CS102", "points": 3.0}]},
    {"name": "Sara", "major": "AI", "courses": [{"code": "AI201", "points": 4.0}, {"code": "AI202", "points": 3.7}]},
    {"name": "Zaid", "major": "CS", "courses": [{"code": "CS101", "points": 2.0}]},
    {"name": "Lina", "major": "AI", "courses": [{"code": "AI201", "points": 4.0}, {"code": "AI202", "points": 4.0}, {"code": "AI203", "points": 3.7}]},
]
text = deans_list(s)
assert isinstance(text, str), "return a JSON string"
rows = json.loads(text)
assert rows == [{"name": "Lina", "gpa": 3.9}, {"name": "Sara", "gpa": 3.85}, {"name": "Ahmad", "gpa": 3.5}], f"expected Lina 3.9, Sara 3.85, Ahmad 3.5 (3.5 counts), highest first; got {rows}"
assert '\n  {' in text, "use indent=2"
```
:::

## 9 · Quick reference and self-check

### 9.1 · Quick reference (slide 44)

| Function | Converts |
|---|---|
| `json.dumps(obj)` | Python object → JSON string |
| `json.dump(obj, file)` | Python object → JSON file |
| `json.loads(string)` | JSON string → Python object |
| `json.load(file)` | JSON file → Python object |
| `pd.read_json(path)` | JSON file or URL → DataFrame |
| `df.to_json(path)` | DataFrame → JSON |
| `pd.json_normalize(data)` | nested JSON (as Python objects) → flat DataFrame |

| Task | Pattern |
|---|---|
| Read a JSON file | `with open(path, encoding="utf-8") as f:` then `data = json.load(f)` |
| Write with indentation | `json.dump(d, f, indent=4)` |
| Safe key access | `data.get("key", default)` |
| Iterate over the items | `for k, v in data.items():` |
| API to DataFrame | `pd.read_json(url)` |

### 9.2 · Self-check quiz (slide 46)

:::challenge title="Self-assessment quiz"
Answer all five before you look.

**Q1.** Which function converts a Python dict to a JSON **file**?
a) `json.dumps()`   b) `json.dump()`   c) `json.loads()`   d) `json.load()`

**Q2.** What does JSON use instead of Python's `None`?
a) `undefined`   b) `nil`   c) `null`   d) `nothing`

**Q3.** Which Pandas function flattens nested JSON?
a) `pd.read_json()`   b) `pd.melt()`   c) `pd.json_normalize()`   d) `pd.flatten()`

**Q4.** Can a Python tuple be used as a JSON key?
a) Yes   b) No   c) Only if converted to string   d) Only in Python 3.10+

**Q5.** What `orient` gives row-based JSON output?
a) `"columns"`   b) `"index"`   c) `"records"`   d) `"values"`
---
**Q1: b) `json.dump()`.** No s: it writes to a file. `dumps` returns a string; `loads` and `load` go the other way, from JSON to Python. (Section 2, Section 3.3)

**Q2: c) `null`.** `None` → `null`, `True` → `true`, `False` → `false`. (Section 3.2)

**Q3: c) `pd.json_normalize()`.** `read_json` reads JSON but leaves nested parts packed in cells; `melt` reshapes a table from wide to long; `pd.flatten` does not exist. (Section 7.3)

**Q4: b) No.** `json.dumps` raises `TypeError: keys must be str, int, float, bool or None, not tuple`, in every Python version. JSON keys are always strings. (Section 3.5)

**Q5: c) `"records"`.** A list with one object per row. `"columns"` (the default) and `"index"` are keyed by column name and by row label; `"values"` gives only the values as nested lists, without column names. (Section 6.2)
:::

## Summary

The slides' key takeaways:

- **JSON is the standard data interchange format**: text built from objects, arrays, strings, numbers, `true`/`false` and `null`, used by virtually every web API. It looks like a Python dictionary but is not one: double quotes only, no trailing commas, no comments.
- **The `json` module has four functions**: `dumps` and `loads` for **s**trings, `dump` and `load` for files.
- **Type mapping is automatic but has nuances**: tuple → array (and back as a list), `None` → `null`, `True` → `true`; keys become strings, and a tuple key raises `TypeError`.
- **Pandas integrates with JSON**: `to_json()` (choose `orient="records"` for row-based output), `read_json()`, and `json_normalize()` to flatten nested data.
- **Handle errors and validate data**: `try`/`except` for `FileNotFoundError` and `json.JSONDecodeError`, `.get()` for optional keys, type checks for the fields you rely on.
- **Use the `with` statement** for files: automatic clean-up, exception safety, cleaner code.

**Project Stage 2** needs JSON integration from an external API or file: the API example of Section 8.1, `json_normalize` from Section 7.3 and the workflow of Section 8.4 are the patterns to start from.
