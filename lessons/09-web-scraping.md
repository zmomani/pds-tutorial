# Web Scraping and Web Crawling

<p class="lesson-intro">Week 9 · Programming for Data Science (606315)</p>

> **About this lesson.** It follows the Week 9 lecture slides section by section. Under the code, **Why** gives the reason for a choice, **Look out** warns of a common mistake, and **Side note** qualifies a claim on a slide.
>
> **Running the code.** Most examples use a **practice web server** built for this lesson, at `https://shop.test`. The line `practice_server.start()` makes `requests` answer that address inside your browser, so nothing goes on the internet. Examples that call real services say so.

## 1 · Introduction

### 1.1 · Scraping and crawling

**Web scraping** extracts chosen data from a page. **Web crawling** discovers pages by following links. Many projects do both, but neither requires the other.

| | Scraping | Crawling |
|---|---|---|
| Question | What data is on this page? | Which pages exist? |
| Input | pages you already chose | one or more starting URLs |
| Output | structured data | URLs and page information |
| Python tools | PyQuery, BeautifulSoup | Scrapy (which also scrapes) |

> **Side note.** Slide 5 calls crawling a component of scraping. Each can occur alone: you may scrape one known page, or crawl only to find broken links. [Olston and Najork (2010)](https://khoury.northeastern.edu/home/vip/teach/IRcourse/IR_surveys/olston-najork@web-crawling10.pdf) define a crawler by bulk downloading of pages, without extraction.

<div class="anim" data-anim="crawl"></div>

A small crawler on the practice site:

```python run
import requests
import practice_server
from urllib.parse import urljoin
from pyquery import PyQuery as pq

practice_server.start()
queue = ["https://shop.test/"]
seen = set(queue)

while queue:
    url = queue.pop(0)
    r = requests.get(url, timeout=5)
    print(r.status_code, url)
    if "/private/" in url or not r.ok:
        continue
    for a in pq(r.text)("a").items():
        link = urljoin(url, a.attr("href"))
        if link.startswith("https://shop.test/") and link not in seen:
            seen.add(link)
            queue.append(link)
```

> **Why.** `seen` stops the crawler visiting a page twice; `urljoin` turns `/about` into a full address; the domain test keeps it on one site.
>
> **Look out.** This crawler requests the disallowed staff page. Section 1.5 fixes that with robots.txt.

### 1.2 · How scraping works

<div class="anim" data-anim="pipeline"></div>

1. **Identify** the page and inspect its tags and classes.
2. **Request** it with `requests.get`.
3. **Receive** a status, headers and a body.
4. **Parse** the HTML into a tree of elements (the DOM).
5. **Extract** the elements with selectors and save them.

### 1.3 · HTTP methods and status codes

| Method | Meaning |
|---|---|
| GET | read |
| HEAD | read the headers only |
| POST | submit data, often to create |
| PUT | replace the whole record |
| PATCH | change part of a record |
| DELETE | remove |

```python run
import requests
import practice_server

practice_server.start()
student = "https://shop.test/api/students/5"

print(requests.head(student, timeout=5).headers["Content-Type"])
print(requests.patch(student, json={"age": 23}, timeout=5).json())
print(requests.put(student, json={"age": 24}, timeout=5).json())
print(requests.delete(student, timeout=5).status_code)
print(requests.get(student, timeout=5).status_code)
```

> **Look out.** PUT replaces: after it, the name is gone. PATCH keeps the fields you did not send.

| Code | Meaning |
|---|---|
| 200 / 201 / 204 | OK / created / done, nothing to return |
| 301 / 302 | moved permanently / temporarily |
| 400 / 401 / 403 / 404 | bad request / log in first / refused / not found |
| 405 / 429 | method not allowed / too many requests |
| 500 / 503 | server error / unavailable |

```python run
import requests
import practice_server

practice_server.start()
for code in [200, 404, 500]:
    r = requests.get(f"https://shop.test/status/{code}", timeout=5)
    print(r.status_code, r.ok)

r = requests.get("https://shop.test/old-about", timeout=5)
print(r.status_code, r.url, r.history)
```

> **Why.** `requests` followed the redirect, so you see 200 and the new address; `history` keeps the 301.

### 1.4 · Parts of a URL

<div class="anim" data-anim="url"></div>

| Part | Example | Sent to the server? |
|---|---|---|
| scheme | `https://` | used to connect |
| host and port | `shop.test:443` | yes |
| path | `/books` | yes |
| query | `?q=data&page=1` | yes |
| fragment | `#results` | **no**, the browser keeps it |

### 1.5 · robots.txt and good manners

`robots.txt` sits at the root of a site and tells crawlers which paths they are asked not to visit ([RFC 9309](https://rfc-editor.org/rfc/rfc9309)).

```python run
import requests
import practice_server
from urllib.robotparser import RobotFileParser

practice_server.start()
text = requests.get("https://shop.test/robots.txt", timeout=5).text
print(text)

rules = RobotFileParser()
rules.parse(text.splitlines())
print(rules.can_fetch("*", "https://shop.test/books"))
print(rules.can_fetch("*", "https://shop.test/private/prices"))
print("Wait", rules.crawl_delay("*"), "second(s) between requests")
```

> **Look out.** It is a request, not a lock: the server still sends the disallowed page. Your code has to obey it, with `time.sleep()` between requests. Terms of service and data protection law also apply.
>
> **Side note.** `Crawl-delay` (slide 9) is not part of RFC 9309, and some crawlers ignore it.

:::exercise id=w1 title="A polite check"
Write `allowed(path)` that returns `True` if robots.txt of the practice site lets any crawler fetch `https://shop.test` + `path`.

```python
import requests
import practice_server
from urllib.robotparser import RobotFileParser

practice_server.start()

def allowed(path):
    pass
```

```python check
assert allowed("/books") is True, "/books is allowed"
assert allowed("/private/prices") is False, "/private/ is disallowed"
```
:::

## 2 · The requests library

```python run
import requests
import practice_server

practice_server.start()
r = requests.get("https://shop.test/about", timeout=5)
print(r.status_code, r.ok)
print(r.url)
print(r.encoding)
print(r.headers["Content-Type"])
print(r.text[:80])
```

| Attribute | Holds |
|---|---|
| `status_code`, `ok` | the result; `ok` is true below 400 |
| `text` / `content` | body as `str` / `bytes` |
| `json()` | body converted from JSON |
| `headers`, `url`, `elapsed` | headers, final address, time taken |

### 2.1 · Errors and timeouts

```python run
import requests
import practice_server

practice_server.start()
try:
    r = requests.get("https://shop.test/missing", timeout=5)
    r.raise_for_status()
except requests.exceptions.HTTPError as e:
    print("HTTP error:", e)
except requests.exceptions.ConnectionError:
    print("Could not connect")
except requests.exceptions.Timeout:
    print("Timed out")
```

> **Look out.** `requests` has no default timeout; always set one. In this browser lesson a timeout is not enforced, but it is in Python on your computer.

### 2.2 · User-Agent, sessions and cookies

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/bots"
print(requests.get(url, timeout=5).status_code)
headers = {"User-Agent": "PDS-606315 student"}
print(requests.get(url, headers=headers, timeout=5).text)
```

```python run
import requests
import practice_server

practice_server.start()
session = requests.Session()
print(session.get("https://shop.test/account", timeout=5).status_code)

login = {"username": "student", "password": "practice"}
session.post("https://shop.test/login", data=login, timeout=5)
print(session.cookies.get("session"))
print(session.get("https://shop.test/account", timeout=5).status_code)
```

> **Why.** The session stores the cookie from the login and sends it with later requests.
>
> **Look out.** Use an honest User-Agent that says who you are. Never put real passwords in your code.

:::exercise id=w2 title="Status report"
Write `report(paths)` that returns a dictionary from each path to its status code on the practice site.

```python
import requests
import practice_server

practice_server.start()

def report(paths):
    pass
```

```python check
assert report(["/", "/missing", "/account"]) == {"/": 200, "/missing": 404, "/account": 401}
```
:::

## 3 · GET requests with parameters

```python run
import requests
import practice_server

practice_server.start()
r = requests.get("https://shop.test/books", params={"q": "data", "page": 1}, timeout=5)
print(r.url)
print(r.text)
```

> **Why.** `params` builds and encodes the query string. The names (`q`, `page`) are chosen by each site.

To save a file, write `r.content` in binary mode. For large files add `stream=True` and write it in pieces with `r.iter_content()`.

```python run
import os
import requests
import practice_server

practice_server.start()
r = requests.get("https://shop.test/api/books", timeout=5)
r.raise_for_status()
with open("books.json", "wb") as f:
    f.write(r.content)
print(os.path.getsize("books.json"), "bytes")
os.remove("books.json")
```

## 4 · Reading JSON

```python run
import requests
import pandas as pd
import practice_server

practice_server.start()
r = requests.get("https://shop.test/api/books", timeout=5)
books = r.json()
print(books[0]["title"])

df = pd.DataFrame(books)
print(df.groupby("category")["price"].mean())
```

> **Look out.** `r.json()` on an HTML page raises `JSONDecodeError` (a kind of `ValueError`). Check `Content-Type` first.

The slides' public API (needs the internet):

```python run live
import requests

url = "https://jsonplaceholder.typicode.com/users"
r = requests.get(url, timeout=10)
r.raise_for_status()
for user in r.json()[:3]:
    print(user["name"], "-", user["email"])
```

:::exercise id=w3 title="The dearest book"
Using `/api/books`, write `dearest()` that returns the title of the most expensive book.

```python
import requests
import practice_server

practice_server.start()

def dearest():
    pass
```

```python check
assert dearest() == "Deep Learning"
```
:::

## 5 · Sending data with POST

| Argument | Where the data goes | Typical use |
|---|---|---|
| `params=` | in the URL | searches, filters |
| `data=` | body, form-encoded | HTML forms |
| `json=` | body, as JSON | APIs |

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/echo"
for kwargs in [{"params": {"key": "UOP"}}, {"data": {"key": "UOP"}}, {"json": {"key": "UOP"}}]:
    seen = requests.post(url, timeout=5, **kwargs).json()
    print(seen["args"], seen["form"], seen["json"])
```

```python run
import requests
import practice_server

practice_server.start()
student = {"name": "Sara", "age": 21, "active": True, "courses": ["606315"]}
r = requests.post("https://shop.test/api/students", json=student, timeout=5)
print(r.status_code, r.headers["Location"])
print(r.json())
```

> **Look out.** The POST body is not shown in the address bar, but that does not make it secret. Only HTTPS encrypts it.
>
> **Side note.** Slide 31 gives a 2 KB limit for URLs and says POST is never cached. The limit varies between browsers and servers, and HTTP allows caching a POST reply in special cases, though it is rarely done.

The slides' echo service (needs the internet):

```python run live
import requests

r = requests.post("https://httpbin.org/post", json={"key": "UOP"}, timeout=10)
print(r.json()["json"])
```

:::exercise id=w4 title="Add a student"
Write `add_student(name, age)` that POSTs the student as JSON to `/api/students` and returns the new `id`.

```python
import requests
import practice_server

practice_server.start()

def add_student(name, age):
    pass
```

```python check
new_id = add_student("Lina", 20)
row = requests.get(f"https://shop.test/api/students/{new_id}", timeout=5).json()
assert row["name"] == "Lina" and row["age"] == 20
```
:::

## 6 · Parsing HTML with PyQuery

**PyQuery** turns HTML text into a tree you search with **CSS selectors**. A selector is a pattern that picks elements; it says nothing about which words are important.

<div class="anim" data-anim="selector"></div>

| Selector | Picks |
|---|---|
| `h2` | every `h2` |
| `.price` | class `price` |
| `#menu` | id `menu` |
| `div h2` | `h2` anywhere inside a `div` |
| `div > h2` | `h2` directly inside a `div` |
| `a[href="/about"]` | a link with that address |
| `li:nth-child(2)` | an `li` that is the second child |

```python run
from pyquery import PyQuery as pq

html = """
<div class="book"><h2>Clean Code</h2><span class="price">30</span></div>
<div class="book"><h2>Python Basics</h2><span class="price">20</span></div>
"""
doc = pq(html)
print(doc(".book").length)
for book in doc(".book").items():
    print(book.find("h2").text(), book.find(".price").text())
```

| Method | Gives |
|---|---|
| `.text()`, `.html()` | the text, the inner HTML |
| `.attr("href")` | an attribute |
| `.items()` | each match as a PyQuery object |
| `.find()`, `.children()`, `.parent()` | moves through the tree |

A whole listing, page by page, saved as a table:

```python run
import requests
import pandas as pd
import practice_server
from urllib.parse import urljoin
from pyquery import PyQuery as pq

practice_server.start()
url = "https://shop.test/books"
rows = []

while url:
    r = requests.get(url, timeout=5)
    r.raise_for_status()
    doc = pq(r.text)
    for book in doc(".book").items():
        rows.append({
            "title": book.find("h2").text(),
            "price": int(book.find(".price").text()),
            "category": book.attr("data-category"),
        })
    link = doc("a.next").attr("href")
    url = urljoin(url, link) if link else None

df = pd.DataFrame(rows)
print(df)
```

> **Why.** Reading one `.book` at a time keeps each title with its own price.
>
> **Look out.** `requests` does not run JavaScript. If an element is missing from `r.text`, look for the request that fetches the data in the browser's Network tab.

The slides' Wikipedia example needs a real Python, so it opens in Colab:

```python colab live
%pip install -q pyquery
import requests
from pyquery import PyQuery as pq

headers = {"User-Agent": "PDS-606315 student exercise"}
r = requests.get("https://en.wikipedia.org/wiki/Amman", headers=headers, timeout=15)
r.raise_for_status()
doc = pq(r.text)
print(doc("h1").text())
print("Wikitables:", doc(".wikitable").length)
```

:::exercise id=w5 title="Scrape the cheap books"
Write `cheap(limit)` that returns the titles of all books costing less than `limit`, from **both** pages of `/books`.

```python
import requests
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

def cheap(limit):
    pass
```

```python check
assert cheap(26) == ["Python Basics", "Statistics Primer", "Networks in Practice"]
```
:::

## 7 · Further tools

| Tool | Use it for |
|---|---|
| requests + PyQuery | a few pages, learning |
| [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) | the same job, with `find()` and `select()` |
| [Scrapy](https://docs.scrapy.org/) | large crawls: scheduling, throttling, export |

```python run
import requests
import practice_server
from bs4 import BeautifulSoup

practice_server.start()
r = requests.get("https://shop.test/books", timeout=5)
soup = BeautifulSoup(r.text, "html.parser")
for book in soup.select(".book"):
    print(book.h2.text.strip(), book.select_one(".price").text)
```

> **Look out.** A `429` means slow down: wait for the time in `Retry-After`.

```python run
import time
import requests
import practice_server

practice_server.start()
r = requests.get("https://shop.test/busy", timeout=5)
if r.status_code == 429:
    time.sleep(int(r.headers["Retry-After"]))
    r = requests.get("https://shop.test/busy", timeout=5)
print(r.status_code, r.text)
```

## Summary

- **Scraping** extracts data; **crawling** discovers pages.
- Set a `timeout`, check the status, then parse.
- `params=` goes in the URL; `data=` and `json=` go in the body.
- CSS selectors pick elements from the tree.
- Respect robots.txt, rate limits, terms and personal data.

**Run the practice site as a real server** (Codespaces or your computer): download [practice_server.py](practice/practice_server.py), run `python practice_server.py`, and open `http://localhost:8000`.
