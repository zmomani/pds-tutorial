# Web Scraping and Web Crawling

<p class="lesson-intro">Week 9 · Programming for Data Science (606315)</p>

In Project Stage 2 you collect your own data. Sometimes a site offers a file or an API; often the data is only on its web pages. This lesson shows how a Python program asks a web server for a page, reads the answer, and turns it into a table, and how to do that without harming the site.

> **About this lesson.** It follows the Week 9 lecture slides ("Web Scraping & Crawling") section by section; slide numbers give a slide's position in the deck. The examples are the slides' own, pointed at a practice site where the slide uses a real one. Under the code, **Why** gives the reason for a choice and **Side note** qualifies a claim on a slide. A **Look out** appears where the mistake would bite, usually right after the output that shows it.
>
> **Running the code.** Most examples talk to a **practice web server** built for this lesson, at `https://shop.test`. The line `practice_server.start()` makes `requests` answer that address inside your browser: nothing goes on the internet, and a slow page is simulated without waiting. A few examples call a real service and need the internet; two of them open in Google Colab.

## 1 · Introduction

### 1.1 · What is web scraping? (slide 4)

**Web scraping** (also called web harvesting or web data extraction) is the automated process of collecting data from websites. A program fetches a web page and extracts the meaningful information from its HTML, turning unstructured web content into structured data suitable for analysis.

| Term | Meaning |
|---|---|
| Web scraping | extracting data from web pages |
| Web crawling | discovering and following URLs |
| Parsing | analysing the HTML structure to find data |
| HTTP request | asking a server for a web page |

Typical uses: **price monitoring** (tracking and comparing e-commerce prices), **market research** (competitors and trends), **data journalism** (public data for reports) and **academic research** (datasets from online sources).

### 1.2 · Web scraping vs web crawling (slide 5)

| Feature | Web scraping | Web crawling |
|---|---|---|
| Purpose | extract specific data from pages | discover and index URLs/pages |
| Focus | data extraction from known pages | finding all URLs in a domain |
| Scope | one or a few specific pages | entire websites or several domains |
| Output | structured data (tables, lists) | list of URLs, page metadata |
| Analogy (the slide's) | mining gold from a specific location | exploring a map to find locations |
| Tools | BeautifulSoup, PyQuery, lxml | Scrapy, search engine bots |

They work together: the crawler finds the URLs, and the scraper extracts the data from each one.

<div class="anim" data-anim="crawl"></div>

You will write this crawler yourself in Section 6.7, once you can request a page and read its links.

> **Side note.** The slide says crawling "is a component of web scraping". Each can also be done alone: you can scrape one known page, or crawl only to find broken links. [Olston and Najork (2010)](https://khoury.northeastern.edu/home/vip/teach/IRcourse/IR_surveys/olston-najork@web-crawling10.pdf) define a crawler by bulk downloading of pages, without extraction. Scrapy, listed under crawling, does both jobs.

### 1.3 · How web scraping works (slide 6)

<div class="anim" data-anim="pipeline"></div>

1. **Identify the target.** Inspect the website to understand its structure: URL patterns, HTML tags, CSS classes.
2. **Send an HTTP request.** Python's `requests` library sends a GET request to the target URL.
3. **Receive the response.** The server replies with HTML, JSON or other content. Status 200 means success.
4. **Parse the HTML.** A parser (PyQuery, BeautifulSoup) converts the raw HTML into a tree you can navigate.
5. **Extract the data.** Select elements with CSS selectors or XPath, then store them as CSV, a DataFrame or a database.

Sections 2 to 5 cover steps 2 and 3; Section 6 covers steps 4 and 5.

### 1.4 · HTTP protocol basics (slide 7)

**HTTP** (HyperText Transfer Protocol) governs the conversation between a client (a browser, or your script) and a web server. It is a request-response model: the client sends a request, the server processes it, and the server sends back a response. Your browser does this behind the scenes for every page you visit.

Each request names a **method**, which says what you want done:

| Method | Purpose |
|---|---|
| GET | retrieve data from the server (most common) |
| POST | send data to the server (forms, JSON) |
| PUT | update existing data on the server |
| DELETE | remove data from the server |
| HEAD | same as GET, but returns only the headers |
| PATCH | partially update existing data |

Each response starts with a three-digit **status code**:

| Code | Status | Meaning | When you see it |
|---|---|---|---|
| 200 | OK | request succeeded | page loaded successfully |
| 301 | Moved Permanently | the resource has a new URL | URL redirect |
| 403 | Forbidden | access denied | the server refuses you |
| 404 | Not Found | the resource does not exist | wrong URL or deleted page |
| 500 | Internal Server Error | server-side error | the website is having issues |

<div class="anim" data-anim="status"></div>

The first digit names the family: **2xx** worked, **3xx** moved, **4xx** the request is at fault, **5xx** the server is. Later sections also meet 401 (log in first) and 429 (too many requests).

### 1.5 · Understanding URL structure (slide 8)

<div class="anim" data-anim="url"></div>

| Part | Example | Purpose |
|---|---|---|
| protocol / scheme | `https://` | HTTP or HTTPS (secure); use HTTPS when available |
| domain / host | `www.example.com` | the server's address, which DNS resolves to an IP address |
| port | `:443` | optional; default 80 for HTTP, 443 for HTTPS |
| path | `/products/search` | the specific resource or page on the server |
| query string | `?q=laptop&page=2` | parameters for the server: `key=value` pairs separated by `&` |
| fragment | `#results` | points to a section within the page; **not** sent to the server |

### 1.6 · Ethics and legal considerations (slide 9)

A scraper can send thousands of requests in the time a person reads one page, so a site needs a way to state its rules. That is **robots.txt**: a file at the root of a website (for example `example.com/robots.txt`) that tells crawlers which pages they may or may not access.

```
User-agent: *
Disallow: /private/
Disallow: /admin/
Allow: /public/
Crawl-delay: 10
```

Read it as: for every crawler (`*`), stay out of `/private/` and `/admin/`, `/public/` is fine, and wait 10 seconds between requests.

**Best practices (the slide's list):**

- Always check robots.txt before scraping.
- Respect rate limits: add delays between requests.
- Do not overload servers with too many requests.
- Check the website's Terms of Service.
- Use APIs when they are available.
- Identify your scraper with a User-Agent string.
- Store only the data you actually need.
- Do not scrape personal or private data.

Always respect a website's terms and local laws. Unauthorised scraping of personal data may violate privacy regulations such as GDPR. When in doubt, use the official API.

> **Look out.** robots.txt is a request, not a lock. Nothing in it stops a program technically, so obeying it is your code's job. It is also public, so it hides nothing.
>
> **Side note.** Slide 7 lists robots.txt beside 403. The file itself never produces a 403: that code comes from the server's own access rules. `Crawl-delay` is widely written but is not part of the robots.txt standard ([RFC 9309](https://rfc-editor.org/rfc/rfc9309)), and some crawlers ignore it.

:::challenge title="Practice (slide 9): compare two robots.txt files"
Open `https://www.google.com/robots.txt` and `https://www.uop.edu.jo/robots.txt` in your browser. Compare what each site allows and disallows. What patterns do you notice?
---
Look for three things: which **paths** are disallowed (often search results, account pages and admin areas), whether there are **separate groups** for named crawlers (`User-agent: Googlebot`) beside the general `*` group, and whether a **Sitemap** line points crawlers to a list of pages. A large site usually has a long, detailed file; a small one may have a few lines or none.
:::

### 1.7 · Section 1 quiz (slide 10)

:::challenge title="Quick quiz"
**Q1.** What is the difference between web scraping and web crawling?

**Q2.** What HTTP status code indicates success?

**Q3.** What does the query string in a URL contain?

**Q4.** Name two ethical guidelines for web scraping.

**Q5.** What file tells crawlers which pages not to access?
---
**Q1.** Scraping extracts data from specific pages; crawling discovers URLs across websites. Real projects often combine them. (Section 1.2)

**Q2.** 200 (OK). (Section 1.4)

**Q3.** Parameters sent to the server, as `key=value` pairs separated by `&`. (Section 1.5)

**Q4.** Any two of the eight in Section 1.6, for example: check robots.txt, and add delays between requests.

**Q5.** `robots.txt`. (Section 1.6)
:::

## 2 · The Python requests library

### 2.1 · Installing, importing and a first request (slide 12)

`requests` is the most popular HTTP library for Python. On your own computer, install and check it once (in this browser lesson it is already installed):

```bash
pip install requests
python -c "import requests; print(requests.__version__)"
```

**Why use requests?**

- **Simple and intuitive API.** One function per HTTP method: `requests.get`, `requests.post`, and so on.
- **JSON decoding built in.** `r.json()` converts a JSON reply into Python data (Section 4).
- **Session handling and cookies.** A session remembers cookies between requests (Section 2.6).
- **SSL verification by default.** For `https://` addresses, the server's certificate is checked.
- **Connection pooling and keep-alive.** A session reuses its connection to a server instead of opening a new one each time.

The slide's first request asks the University of Petra site for its home page, then for a page that does not exist. Here are the same two requests on the practice site:

```python run
import requests
import practice_server

practice_server.start()

get_response = requests.get("https://shop.test/")
print(get_response.status_code)

get_response = requests.get("https://shop.test/error")
print(get_response.status_code)
```

`requests.get(url)` sends a GET request and returns a **Response** object; `.status_code` is the HTTP status.

> **Look out.** The second request failed with 404, yet Python raised no error and the program carried on. `requests` reports the failure only in the status code, so check `.status_code` before you use a response.

### 2.2 · The Response object (slide 13)

The response holds much more than the page:

| Attribute | Type | Description |
|---|---|---|
| `.status_code` | int | HTTP status (200, 404, …) |
| `.text` | str | response body as Unicode text |
| `.content` | bytes | response body as raw bytes |
| `.json()` | dict / list | the body parsed as JSON |
| `.headers` | dict | response HTTP headers |
| `.url` | str | the final URL (after redirects) |
| `.encoding` | str | response character encoding |
| `.ok` | bool | `True` if status < 400 |
| `.elapsed` | timedelta | time taken for the request |

```python run
import requests
import practice_server

practice_server.start()
resp = requests.get("https://shop.test/old-about")

print("Status:", resp.status_code)
print("OK?", resp.ok)
print("URL:", resp.url)
print("Encoding:", resp.encoding)
print("Time:", resp.elapsed)
print("Headers:", resp.headers["Content-Type"])
```

> **Look out.** You asked for `/old-about`, but `resp.url` says `/about`. The server answered 301 (moved) and `requests` followed the redirect for you, so the status you see is the final 200. `resp.history` keeps the steps on the way.

### 2.3 · HTTP request methods in Python (slide 14)

Every HTTP method has a function of the same name. The practice site keeps a small list of students to try them on:

```python run
import requests
import practice_server

practice_server.start()
base = "https://shop.test/api/students"

resp = requests.get(base + "/5")
print("GET   ", resp.status_code, resp.json())

resp = requests.post(base, json={"name": "Sara", "age": 21})
print("POST  ", resp.status_code, resp.json())

resp = requests.put(base + "/5", json={"name": "Ahmad", "age": 23})
print("PUT   ", resp.status_code, resp.json())

resp = requests.patch(base + "/5", json={"age": 24})
print("PATCH ", resp.status_code, resp.json())

resp = requests.delete(base + "/6")
print("DELETE", resp.status_code)

resp = requests.head(base + "/5")
print("HEAD  ", resp.status_code, resp.headers["Content-Type"], repr(resp.text))
```

| Method | When to use it |
|---|---|
| GET | reading web pages, search queries, fetching API data |
| POST | submitting forms, sending JSON to APIs, uploading files |
| PUT / PATCH | updating records through REST APIs |
| HEAD | checking that a page exists without downloading its content |

**GET** puts its parameters in the URL, where they are visible, and browsers may cache the result. **POST** sends its data in the request body, not in the URL.

PUT and PATCH both "update", and both worked above. The difference shows when you send only part of a record:

```python run
import requests
import practice_server

practice_server.start()
student = "https://shop.test/api/students/5"

print(requests.patch(student, json={"age": 30}).json())
print(requests.put(student, json={"age": 31}).json())
```

> **Look out.** After the PUT, the name is gone. PUT **replaces the whole record** with what you send; PATCH changes only the fields you send. With PUT, always send every field.

The slide's practice task uses httpbin, a real service that echoes your request back:

```python run live
import requests

resp = requests.get("https://httpbin.org/get", timeout=10)
print(resp.status_code, resp.json()["url"])

resp = requests.post("https://httpbin.org/post", json={"course": "606315"}, timeout=10)
print(resp.status_code, resp.json()["json"])
```

### 2.4 · Error handling and timeouts (slide 15)

Section 2.1 showed that a failed request passes silently. The slide gives three ways to catch it:

```python run
import requests
import practice_server

practice_server.start()

resp = requests.get("https://shop.test/")
if resp.status_code == 200:
    print("Success! Page loaded.")
    print("Content length:", len(resp.text))
else:
    print(f"Error: {resp.status_code}")

if resp.ok:
    print("Response is OK")

try:
    resp = requests.get("https://shop.test/error")
    resp.raise_for_status()
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e}")
```

> **Why.** Method 3, `raise_for_status()`, turns a 4xx or 5xx reply into an exception. In a long scraping script that is the safest habit: the program stops at the bad page instead of parsing an error message as if it were data.

A bad status is only one way to fail. The server may be unreachable, or may never answer:

```python run
import requests
import practice_server

practice_server.start()
urls = ["https://shop.test/error", "https://offline.test/", "https://shop.test/slow"]

for url in urls:
    try:
        resp = requests.get(url, timeout=2)
        resp.raise_for_status()
        print("OK", url)
    except requests.exceptions.HTTPError as e:
        print("HTTP Error:", e)
    except requests.exceptions.ConnectionError:
        print("Could not connect to server:", url)
    except requests.exceptions.Timeout:
        print("Request timed out:", url)
```

| Exception | When it occurs |
|---|---|
| `ConnectionError` | network problem, DNS failure, refused connection |
| `Timeout` | the server did not respond within the timeout period |
| `HTTPError` | an HTTP error response (4xx, 5xx), after `.raise_for_status()` |
| `TooManyRedirects` | too many HTTP redirects (an endless redirect loop) |

> **Look out.** The `/slow` page was abandoned after 2 seconds only because the code says `timeout=2`. `requests` has **no default timeout**: without that argument, a script can hang forever on one silent server. From here on, every request in this lesson sets one.

### 2.5 · Custom headers (slide 15)

Some websites refuse requests that do not say who is asking. The practice site has such a page:

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/bots"

resp = requests.get(url, timeout=5)
print(resp.status_code, resp.text)

headers = {"User-Agent": "PDS-606315 student (practice)"}
resp = requests.get(url, headers=headers, timeout=5)
print(resp.status_code, resp.text)
```

> **Why.** Without a header of your own, the request announces itself as `python-requests/…`, which some sites block. The `headers=` argument sends any request headers you choose.
>
> **Side note.** The slide's example sends `"Mozilla/5.0"`, which makes the script look like a browser. Slide 9 asks for the opposite, to *identify* your scraper, and that is the better habit: a name the site's owner can recognise, as above.

### 2.6 · Sessions, cookies and authentication (slide 16)

A **session** keeps parameters (cookies, headers) across several requests, like a browser that remembers your login. The practice site has an account page for logged-in visitors only:

```python run
import requests
import practice_server

practice_server.start()

session = requests.Session()
session.headers.update({"User-Agent": "PDS-606315 student (practice)"})

print(session.get("https://shop.test/account", timeout=5).status_code)

login = {"username": "student", "password": "practice"}
session.post("https://shop.test/login", data=login, timeout=5)
print(session.cookies.get_dict())

print(session.get("https://shop.test/account", timeout=5).status_code)
print(requests.get("https://shop.test/account", timeout=5).status_code)
```

> **Why.** The login reply carried a **cookie**. The session stored it and sent it with the next request, so the third line prints 200.
>
> **Look out.** The last line prints 401 again. A plain `requests.get` is not part of the session and knows nothing of its cookie. Once you log in with a session, make every later request through that same `session`.

Sessions are also more efficient for scraping: they reuse the connection to the server (keep-alive) when you make many requests to the same site.

Cookies can also be read and sent by hand:

```python run
import requests
import practice_server

practice_server.start()

login = {"username": "student", "password": "practice"}
resp = requests.post("https://shop.test/login", data=login, timeout=5)
print(resp.cookies.get_dict())

cookies = {"session": "abc123"}
resp = requests.get("https://shop.test/account", cookies=cookies, timeout=5)
print(resp.status_code)

jar = requests.cookies.RequestsCookieJar()
jar.set("session", "abc123")
print(requests.get("https://shop.test/account", cookies=jar, timeout=5).status_code)
```

Many APIs identify you on every request instead: with a user name and password (**Basic** authentication) or with a **token**:

```python run
import requests
import practice_server
from requests.auth import HTTPBasicAuth

practice_server.start()
url = "https://shop.test/api/me"

print(requests.get(url, timeout=5).status_code)

resp = requests.get(url, auth=HTTPBasicAuth("student", "practice"), timeout=5)
print(resp.json())

resp = requests.get(url, auth=("student", "practice"), timeout=5)
print(resp.json())

headers = {"Authorization": "Bearer practice-token"}
resp = requests.get(url, headers=headers, timeout=5)
print(resp.json())
```

> **Look out.** These are practice credentials. Basic authentication sends the password merely encoded, not encrypted, so use it over `https://` only, and never write a real password or token in code you share: read it from an environment variable or a file kept out of the repository.

### 2.7 · Practice and summary (slides 17–18)

:::exercise id=w1 title="Check several pages"
Slide 17 asks for a script that tries several URLs and reports each result. Write `report(paths)` that returns a dictionary from each path to its status code on the practice site, for example `{"/": 200}`.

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

| Method / feature | Code | Purpose |
|---|---|---|
| GET request | `requests.get(url)` | retrieve a web page or API data |
| POST request | `requests.post(url, json=data)` | send data to a server |
| Status code | `resp.status_code` | check that the request succeeded (200) |
| Response text | `resp.text` | the response content as a string |
| JSON parse | `resp.json()` | parse the response as JSON |
| Error handling | `resp.raise_for_status()` | raise an exception on HTTP errors |
| Headers | `resp.headers` | access the response headers |
| Timeout | `requests.get(url, timeout=5)` | set the maximum wait |
| Session | `session = requests.Session()` | keep cookies across requests |
| Custom headers | `requests.get(url, headers=h)` | set User-Agent and others |

:::challenge title="Quick quiz (slide 18)"
What is the difference between `resp.text` and `resp.content`? When would you use `resp.json()` instead of `resp.text`?
---
`resp.text` is the body decoded into a string (`str`); `resp.content` is the same body as raw `bytes`. Use `.text` for HTML and other text, `.content` for images, PDFs and other binary files. Use `resp.json()` when the server sends JSON, as APIs do: it gives you dictionaries and lists directly instead of one long string. Section 3.2 shows all three.
:::

## 3 · GET requests

### 3.1 · GET requests with parameters (slide 20)

GET retrieves information from a URI, with optional **query parameters**. The slide searches Google for "UOP" with `params={"q": "UOP"}`; the practice shop has a search of its own:

```python run
import requests
import practice_server

practice_server.start()

get_response = requests.get("https://shop.test/books", params={"q": "data"}, timeout=5)
print(get_response.status_code)
print(get_response.url)
print(get_response.content[:60])
print(get_response.text[:60])
```

`params={"q": "data"}` adds `?q=data` to the URL for you, which is cleaner than building the string by hand. Several parameters go in one dictionary:

```python run
import requests
import practice_server

practice_server.start()

params = {"q": "Data Science", "page": 1, "hl": "en"}
resp = requests.get("https://shop.test/books", params=params, timeout=5)
print(resp.url)
```

- Parameters are URL-encoded automatically: the space became `+`.
- `params=` builds `?key=val&key2=val2`.
- The parameter names (`q`, `page`) are chosen by each site: search by hand once and read them from the address bar.

> **Look out.** Everything in `params` is printed in `resp.url`, in plain sight. URLs are stored in browser histories and server logs, so passwords and tokens never belong in them.
>
> **Side note.** Some websites, Google among them, may block automated requests (the slide's own warning). Use appropriate headers, respect robots.txt, and prefer the site's API.

### 3.2 · Understanding response content (slide 21)

The same response can be read three ways:

| Format | Returns | Use when |
|---|---|---|
| `.text` | `str` | scraping HTML pages, reading XML/RSS feeds |
| `.content` | `bytes` | downloading images, saving PDF files |
| `.json()` | `dict` / `list` | working with REST APIs, fetching structured data |

```python run
import requests
import practice_server

practice_server.start()

page = requests.get("https://shop.test/about", timeout=5)
print(page.text[:40])

image = requests.get("https://shop.test/logo.png", timeout=5)
print(image.content[:12])

api = requests.get("https://shop.test/api/books", timeout=5)
data = api.json()
print(data[0]["title"])
```

`.json()` works only on a reply that really is JSON. Ask it to read a web page instead:

```python run
import requests
import practice_server

practice_server.start()

resp = requests.get("https://shop.test/books", timeout=5)
print(resp.headers["Content-Type"])

try:
    resp.json()
except ValueError as e:
    print("Not JSON:", e)
```

> **Look out.** The page is HTML and starts with `<`, which no JSON document can start with, so `.json()` raised a `ValueError` at the first character. The same happens when an API sends back an HTML error page. Check the `Content-Type` header first, as the first `print` does.

### 3.3 · Downloading files (slide 22)

A file is downloaded like a page; the difference is in how you save it:

```python run
import os
import requests
import practice_server

practice_server.start()
url = "https://shop.test/logo.png"

resp = requests.get(url, timeout=5)
with open("logo.png", "wb") as f:
    f.write(resp.content)
print(f"Downloaded {len(resp.content)} bytes")

resp = requests.get(url, stream=True, timeout=5)
with open("logo_stream.png", "wb") as f:
    for chunk in resp.iter_content(chunk_size=8192):
        f.write(chunk)
print("Download complete!")

os.remove("logo.png")
os.remove("logo_stream.png")
```

> **Why.** The file is opened in mode `"wb"` (write **binary**) and receives `resp.content`, the raw bytes. Method 2, `stream=True` with `iter_content`, writes the file piece by piece, so a large file never has to fit in memory at once.

Several files take a loop. One address in this list is wrong:

```python run
import os
import shutil
import requests
import practice_server

practice_server.start()
image_urls = [
    "https://shop.test/logo.png",
    "https://shop.test/missing.png",
    "https://shop.test/logo.png",
]

os.makedirs("images", exist_ok=True)
for i, url in enumerate(image_urls):
    resp = requests.get(url, timeout=10)
    if resp.ok:
        filename = f"images/image_{i+1}.png"
        with open(filename, "wb") as f:
            f.write(resp.content)
        print(f"Saved {filename} ({len(resp.content)} bytes)")
    else:
        print(f"Failed to download {url}: {resp.status_code}")

shutil.rmtree("images")
```

> **Look out.** Remove the `if resp.ok` test and the loop saves three files without complaint, but the second "image" would contain the text `Not found`. The 404 reply has a body too. Check before saving, or you collect corrupt files.

**Best practices (slide 22):** use `stream=True` for large files; open files in binary mode (`"wb"`) for non-text content; check `resp.ok` before saving; add timeouts; create output folders with `os.makedirs()` first.

### 3.4 · Practice: a simple page analyzer (slide 23)

The slide's third exercise combines everything so far into one function:

```python run
import requests
import practice_server

practice_server.start()

def analyze_page(url):
    """Analyze a web page and report basic statistics"""
    try:
        resp = requests.get(url, timeout=10,
                            headers={"User-Agent": "PDS-606315 student (practice)"})
        print(f"\n=== Analysis of {url} ===")
        print(f"Status Code: {resp.status_code}")
        print(f"Content Type: {resp.headers.get('Content-Type', 'Unknown')}")
        print(f"Page Size: {len(resp.content):,} bytes ({len(resp.content)/1024:.1f} KB)")
        print(f"Response Time: {resp.elapsed.total_seconds():.3f} seconds")
        print(f"Server: {resp.headers.get('Server', 'Not disclosed')}")
        print(f"Number of lines: {resp.text.count(chr(10)):,}")
    except Exception as e:
        print(f"Error analyzing {url}: {e}")

analyze_page("https://shop.test/")
analyze_page("https://shop.test/books")
```

> **Why.** `resp.headers.get("Server", "Not disclosed")` uses `.get` with a default because a header may be absent; `resp.headers["Server"]` would then raise `KeyError`.

## 4 · Reading JSON with requests

### 4.1 · What is JSON? (slide 25)

**JSON** (JavaScript Object Notation) is the universal data exchange format: key-value pairs whose values are strings, numbers, booleans, arrays, objects or `null`. Lesson 07 covers it in full. It matters here for three reasons:

- **APIs return JSON.** Most modern web APIs answer with JSON, not HTML.
- **It is easy to parse.** Python's dictionary and list operations work on it directly.
- **It is already structured.** Keys and values need little cleaning.

| JSON | Python |
|---|---|
| object `{}` | `dict` |
| array `[]` | `list` |
| string | `str` |
| number | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

### 4.2 · Reading JSON using requests (slide 26)

`response.json()` deserialises the body of an API response into Python objects. The slide reads a list of users from a test API; the practice site serves one of the same shape:

```python run
import requests
import pandas as pd
import practice_server

practice_server.start()

get_response = requests.get("https://shop.test/api/users", timeout=5)
if get_response:
    json_data = get_response.json()
    df = pd.DataFrame(json_data)
    df.info()
    print(df.head(10))
else:
    print("Error reading", get_response.url)
```

1. `requests.get()` fetches the JSON.
2. `.json()` parses the response into a Python list or dictionary.
3. `pd.DataFrame()` converts it to a table.
4. `.info()` and `.head()` show the structure and a preview.

> **Why.** `if get_response:` works because a Response counts as true when its status is below 400, the same test as `.ok`. And `get_response.json()` gives the same result as `json.loads(get_response.text)` from Lesson 07: `requests` does the parsing step for you.
>
> **Side note.** The slide writes `print(df.info())`. `info()` prints by itself and returns `None`, so that form prints the report and then a stray `None`.

The parsed data is ordinary Python, so you navigate it with indexes and keys:

```python run
import requests
import practice_server

practice_server.start()

resp = requests.get("https://shop.test/api/users", timeout=5)
users = resp.json()

first_user = users[0]
print("Name:", first_user["name"])
print("Email:", first_user["email"])

for user in users:
    print(f'{user["name"]} - {user["email"]}')

names = [user["name"] for user in users]
print("All names:", names)
```

**Common JSON patterns:**

- **Array of objects** `[{...}, {...}]`: the most common API format; each object is one record.
- **Nested objects** `{"user": {"name": "..."}}`: use chained keys, `data["user"]["name"]`.
- **Paginated results** `{"data": [...], "next": "url"}`: request the `"next"` URL for more results.

### 4.3 · Working with public APIs (slide 27)

The slide's examples call real, free APIs, so these need the internet. JSONPlaceholder serves fake posts and users for testing:

```python run live
import requests
import pandas as pd

url = "https://jsonplaceholder.typicode.com/posts"
resp = requests.get(url, timeout=10)
posts = resp.json()
print(f"Total posts: {len(posts)}")
print(f"First post title: {posts[0]['title']}")

df = pd.DataFrame(posts)
print(df[["id", "title"]].head())
```

REST Countries returns facts about a country, in nested JSON. This call may be refused inside a browser lesson, so it opens in Colab:

```python colab live
import requests

url = "https://restcountries.com/v3.1/name/jordan"
resp = requests.get(url, timeout=10)
data = resp.json()
country = data[0]
print(f"Name: {country['name']['common']}")
print(f"Capital: {country['capital'][0]}")
print(f"Population: {country['population']:,}")
print(f"Region: {country['region']}")
```

Two endpoints can be combined with the Pandas tools of Lesson 05, here to count the posts of each user:

```python run live
import requests
import pandas as pd

base = "https://jsonplaceholder.typicode.com"
users = requests.get(f"{base}/users", timeout=10).json()
posts = requests.get(f"{base}/posts", timeout=10).json()

df_users = pd.DataFrame(users)
df_posts = pd.DataFrame(posts)

post_counts = df_posts.groupby("userId").size().reset_index(name="post_count")
result = df_users[["id", "name", "email"]].merge(post_counts, left_on="id", right_on="userId")
print(result[["name", "email", "post_count"]])
```

> **Look out.** A live API is outside your control: it can be slow, change its format, or limit how often you may call it. If one of these examples fails for you, read the status code before you suspect your own code.

### 4.4 · Practice (slide 28)

:::exercise id=w2 title="API data explorer"
From slide 28, exercise 1. Using `/api/users` on the practice site, write `longest_name()` that returns the name of the user with the longest name.

```python
import requests
import practice_server

practice_server.start()

def longest_name():
    pass
```

```python check
assert longest_name() == "Rania Abdelrahman", "use max(users, key=lambda u: len(u['name']))"
```
:::

## 5 · Sending parameters

### 5.1 · Sending data with POST (slide 30)

So far your requests only asked. A **POST** request also carries data, in the request **body**. The practice site's `/echo` page replies with what it received, like the slide's httpbin:

```python run
import requests
import practice_server

practice_server.start()

get_response = requests.post("https://shop.test/echo", json={"key": "UOP"}, timeout=5)
if get_response:
    print(get_response.text)
else:
    print("Error reading", get_response.url)
```

There are three ways to send data, and they put it in three different places:

| Argument | Sends | Content-Type | Best for |
|---|---|---|---|
| `json=` | a JSON body | `application/json` | APIs |
| `data=` | form data in the body | `application/x-www-form-urlencoded` | HTML forms |
| `params=` | URL parameters (`?q=search`) | none (no body) | GET queries |

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/echo"

seen = requests.post(url, json={"name": "Ahmad"}, timeout=5).json()
print("json=  ", seen["json"], seen["content_type"])

seen = requests.post(url, data={"name": "Ahmad"}, timeout=5).json()
print("data=  ", seen["form"], seen["content_type"])

seen = requests.get(url, params={"q": "search"}, timeout=5).json()
print("params=", seen["args"])
```

> **Look out.** Compare the first two lines: the same dictionary reached the server in two different formats. A server that expects JSON will not find form data, and the reverse, so a wrong choice between `json=` and `data=` often earns a 400 or a 415 reply. The API's documentation says which one it wants.

The slide's own example, on the real httpbin (needs the internet):

```python run live
import requests

get_response = requests.post("https://httpbin.org/post", json={"key": "UOP"}, timeout=10)
if get_response:
    print(get_response.json()["json"])
else:
    print("Error reading", get_response.url)
```

> **Side note.** The slide writes `http://httpbin.org`. Use `https://`: the request is then encrypted, and a browser page such as this one refuses plain `http://` requests.

### 5.2 · POST vs GET: when to use which? (slide 31)

| Aspect | GET | POST |
|---|---|---|
| Purpose | retrieve / read data | send / create data |
| Data location | in the URL query string | in the request body |
| Data visibility | visible in the URL bar and logs | not visible in the URL |
| Data size | limited by the URL length | no practical limit |
| Caching | can be cached by the browser | normally not cached |
| Idempotent? | yes (same result each time) | no (may create new data) |
| Bookmarkable? | yes (the full URL is saved) | no (the body is not saved) |
| Use case | search, fetching pages, API reads | forms, login, API writes |

**Idempotent** means that repeating the request leaves the server as it was after the first one. Watch what a repeated POST does:

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/api/students"
student = {"name": "Sara", "age": 21}

print(requests.post(url, json=student, timeout=5).json())
print(requests.post(url, json=student, timeout=5).json())

resp = requests.get(url, params={"age": 21}, timeout=5)
print(f"Got {len(resp.json())} students aged 21")
```

> **Look out.** The second POST created a second Sara, with a new `id`. If a POST fails halfway (a timeout, say), do not simply send it again: check first whether the server already acted on it. A GET can be repeated safely.
>
> **Side note.** The slide gives "about 2 KB" as the URL limit and says POST is "never cached". HTTP sets no fixed limit; [RFC 9110](https://rfc-editor.org/rfc/rfc9110) recommends that software accept URLs of at least 8000 bytes, and real limits vary. A POST reply may be cached in special cases, though it rarely is. The slide also calls the body "hidden": it is absent from the URL, but only HTTPS keeps it from being read on the way.

### 5.3 · Sending complex data structures (slide 32)

The `json=` argument takes nested dictionaries and lists as they are:

```python run
import json
import requests
import practice_server

practice_server.start()

student_data = {
    "name": "Ahmad Al-Omari",
    "student_id": "2024001",
    "courses": [
        {"code": "606315", "name": "Programming for Data Science", "grade": "A"},
        {"code": "605346", "name": "Information Security", "grade": "B+"},
    ],
    "contact": {
        "email": "ahmad@students.uop.edu.jo",
        "phone": "+962-79-XXXXXXX",
    },
    "active": True,
}

resp = requests.post("https://shop.test/echo", json=student_data, timeout=5)
response_data = resp.json()
print(json.dumps(response_data["json"], indent=2))
```

When you use `json=`, four things happen:

1. The Python dictionary is serialised to a JSON string, as `json.dumps()` does.
2. The `Content-Type` header is set to `application/json`.
3. Python's `True`, `False` and `None` become JSON's `true`, `false` and `null`.
4. The JSON string is sent as the request body.

That is much cleaner than calling `json.dumps()` and setting the header yourself. The same pair of values sent as a form and as JSON:

```python run
import requests
import practice_server

practice_server.start()
url = "https://shop.test/echo"
login = {"username": "admin", "password": "secret"}

resp = requests.post(url, data=login, timeout=5)
print(resp.request.headers["Content-Type"])
print(resp.request.body)

resp = requests.post(url, json=login, timeout=5)
print(resp.request.headers["Content-Type"])
print(resp.request.body)
```

Use `json=` for REST APIs (most modern services). Use `data=` when submitting an HTML form, or when the server expects form-encoded data.

> **Look out.** The printed bodies show the password in readable text: neither format hides it. `admin` and `secret` are the slide's made-up values; never send real credentials to an echo service, which exists to repeat what it receives.

### 5.4 · Practice (slide 33)

:::exercise id=w3 title="Create a record with POST"
After slide 33, exercise 2. Write `add_student(name, age)` that POSTs the student as JSON to `/api/students` on the practice site and returns the new `id` from the reply.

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
assert row["name"] == "Lina" and row["age"] == 20, "send json={'name': name, 'age': age}"
```
:::

The slide's third exercise logs several methods through one function, `requests.request(method, url, ...)`:

```python run
import requests
import practice_server

practice_server.start()

def test_api_methods(base_url):
    """Test different HTTP methods and log the results"""
    tests = [
        ("GET",  base_url + "/echo", {"params": {"test": "true"}}),
        ("POST", base_url + "/echo", {"json": {"action": "create", "data": [1, 2, 3]}}),
        ("PUT",  base_url + "/echo", {"json": {"action": "update", "id": 42}}),
    ]
    for method, url, kwargs in tests:
        resp = requests.request(method, url, timeout=5, **kwargs)
        print(f"\n{method} {url}")
        print(f"  Status: {resp.status_code}")
        print(f"  Response keys: {list(resp.json().keys())}")

test_api_methods("https://shop.test")
```

## 6 · Parsing HTML with PyQuery

### 6.1 · What is PyQuery? (slide 35)

A response's `.text` is one long string of HTML. Finding a price in it with string methods would break at the first change of spacing. **PyQuery** is a Python library that reads the HTML into a tree and lets you pick elements from it with a jQuery-like syntax:

- concise CSS selector support;
- operations that chain easily;
- built on lxml, so it is fast and reliable;
- DOM traversal and manipulation;
- loads from a URL, a string or a file.

```bash
pip install pyquery
```

```python
from pyquery import PyQuery as pq
```

A quick HTML refresher, since selectors are written in its terms:

```html
<!DOCTYPE html>
<html>
  <head><title>My Page</title></head>
  <body>
    <h1 class="title">Welcome</h1>
    <div id="content">
      <p>Paragraph 1</p>
      <p class="highlight">Paragraph 2</p>
      <table class="data">
        <tr><th>Name</th><th>Age</th></tr>
        <tr><td>Ahmad</td><td>22</td></tr>
      </table>
    </div>
  </body>
</html>
```

| Element | Meaning |
|---|---|
| `<tag>` | an HTML element (`div`, `p`, `table`, …) |
| `class="name"` | a CSS class; select with `.name` |
| `id="name"` | a unique ID; select with `#name` |
| `<a href="...">` | a hyperlink |
| `<table>` | a table, with `<tr>` rows and `<td>` cells |
| `<th>` | a table header cell |

### 6.2 · CSS selectors: the key to HTML parsing (slide 36)

A **selector** is a pattern that says which elements you want. They are the same selectors used in web design, where they choose what to style; a scraper uses them to choose what to collect.

<div class="anim" data-anim="selector"></div>

| Selector | Syntax | Selects | Example |
|---|---|---|---|
| Tag | `tag` | all elements of that type | `p` → all `<p>` elements |
| Class | `.classname` | elements with that class | `.highlight` |
| ID | `#idname` | the element with that ID | `#content` |
| Descendant | `parent child` | a child anywhere inside the parent | `div p` → `<p>` inside a `<div>` |
| Direct child | `parent > child` | direct children only | `ul > li` |
| Attribute | `[attr=val]` | elements with that attribute | `[href='link']` |
| Multiple | `sel1, sel2` | elements matching either | `h1, h2` |
| Nth child | `:nth-child(n)` | the nth child element | `tr:nth-child(2)` → 2nd row |
| First / last | `:first` / `:last` | the first or last match | `li:first` |

Try them on the refresher page:

```python run
from pyquery import PyQuery as pq

html = """
<html><body>
  <h1 class="title">Welcome</h1>
  <div id="content">
    <p>Paragraph 1</p>
    <p class="highlight">Paragraph 2</p>
    <table class="data">
      <tr><th>Name</th><th>Age</th></tr>
      <tr><td>Ahmad</td><td>22</td></tr>
    </table>
  </div>
</body></html>
"""
doc = pq(html)

for selector in ["p", ".highlight", "#content > p", "tr:nth-child(2)", "h1, th", "p:first"]:
    found = doc(selector)
    text = " ".join(found.text().split())
    print(f"{selector:16} {found.length} match(es): {text}")
```

> **Look out.** IDs should be unique on a page, but a class can sit on many elements, so a selector may match one element, several, or none. The count in the output is the first thing to check: always verify that a selector returns what you expect.
>
> **Side note.** `:first` and `:last` come from jQuery, not from standard CSS. PyQuery understands them; BeautifulSoup's `select()` does not.

### 6.3 · PyQuery basic usage (slide 37)

There are three ways to load a document:

```python run
import os
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

doc = pq(url="https://shop.test/")
print(type(doc))
print(doc("h1").text())

html = "<html><body><h1>Hello</h1><p>World</p></body></html>"
doc = pq(html)
print(doc("h1").text())

with open("page.html", "w", encoding="utf-8") as f:
    f.write(html)
doc = pq(filename="page.html")
print(doc("p").text())
os.remove("page.html")
```

- `pq(url=...)` downloads and parses the page in one step.
- `pq(html_string)` parses a string you already have, for example `resp.text`.
- `pq(filename=...)` reads and parses a local file.

Selecting and extracting, with the slide's page:

```python run
from pyquery import PyQuery as pq

html = """
<html><body>
  <h1 class="title">Web Scraping</h1>
  <div id="info">
    <p class="desc">Learn to extract data</p>
    <p class="author">By Dr. Arafah</p>
  </div>
  <ul>
    <li>Python</li>
    <li>HTML</li>
    <li>CSS</li>
  </ul>
</body></html>
"""
doc = pq(html)

print(doc("h1").text())
print(doc(".desc").text())
print(doc("#info p").text())
print(doc("li").length)
```

> **Look out.** `#info p` matched **two** paragraphs, and `.text()` glued their texts into one string. When a selector matches several elements and you need them apart, loop over `.items()` (Section 6.5).

| Method | Does |
|---|---|
| `.text()` | get the text content |
| `.html()` | get the inner HTML |
| `.attr('name')` | get an attribute's value |
| `.length` | count the matches |
| `.items()` | iterate over the matches |
| `.find('sel')` | search within an element |
| `.parent()` | get the parent element |
| `.children()` | get the child elements |

### 6.4 · A real example: scraping tables (slide 38)

The slide scrapes the tables of the Wikipedia page for Amman, which carry the class `wikitable`. The practice site has a stock report built the same way: three tables, two of them with that class.

```python run
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

doc = pq(url="https://shop.test/stock")
print("Total tables:", doc("table").length)
print("Wikitables:", doc(".wikitable").length)

for tr in doc(".wikitable").eq(0)("tr").items():
    print(tr.text().replace("\n", " | "))
```

1. `pq(url=...)` downloads the page and creates a PyQuery document.
2. `doc("table").length` counts every `<table>` on the page.
3. `doc(".wikitable")` keeps only the tables with `class="wikitable"`.
4. The loop visits each `<tr>` row and prints its text.

Printed rows are not yet data. The slide's enhanced version collects the cells and builds a DataFrame:

```python run
import pandas as pd
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

doc = pq(url="https://shop.test/stock")
tables = doc(".wikitable")
first_table = pq(tables[0])

rows = []
for tr in first_table("tr").items():
    cells = [td.text() for td in tr("td").items()]
    if cells:
        rows.append(cells)

headers = [th.text() for th in pq(first_table("tr")[0])("th").items()]

if headers and rows:
    df = pd.DataFrame(rows, columns=headers[:len(rows[0])])
    print(df.head())
    print(df.dtypes)
```

> **Why.** The header row holds `<th>` cells, not `<td>`, so its `cells` list is empty and `if cells:` skips it. The headers are read separately from the first row.
>
> **Look out.** `df.dtypes` shows that `Price` and `Copies` are text, not numbers: everything scraped from HTML is a string. Convert before any arithmetic, for example `df["Price"].astype(int).mean()`; on the strings, `.sum()` would join them end to end.

The slide's original, on the real Wikipedia page, needs a full Python, so it opens in Colab:

```python colab live
%pip install -q pyquery
import requests
import pandas as pd
from pyquery import PyQuery as pq

headers = {"User-Agent": "PDS-606315 student exercise"}
resp = requests.get("https://en.wikipedia.org/wiki/Amman", headers=headers, timeout=15)
resp.raise_for_status()

doc = pq(resp.text)
tables = doc(".wikitable")
print("Wikitables:", tables.length)

first_table = pq(tables[0])
rows = []
for tr in first_table("tr").items():
    cells = [td.text() for td in tr("td").items()]
    if cells:
        rows.append(cells)

df = pd.DataFrame(rows)
print(df.head())
```

### 6.5 · Iterating over elements and extracting attributes (slide 39)

Text is not the only thing worth extracting. A link's address is in its `href` **attribute**:

```python run
from pyquery import PyQuery as pq

html = """
<div id="links">
  <a href="https://uop.edu.jo" class="uni">UOP</a>
  <a href="https://google.com" class="search">Google</a>
  <a href="https://python.org" class="lang">Python</a>
</div>
"""
doc = pq(html)

for link in doc("a").items():
    name = link.text()
    url = link.attr("href")
    cls = link.attr("class")
    print(f"{name}: {url} (class={cls})")

all_hrefs = [a.attr("href") for a in doc("a").items()]
print("All URLs:", all_hrefs)
```

`.items()` yields one PyQuery object per match, so each link's text and attributes stay together. The slide's link scraper applies this to a whole page:

```python run
import pandas as pd
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

doc = pq(url="https://shop.test/about")
links = []
for a in doc("a").items():
    href = a.attr("href")
    text = a.text().strip()
    if href and text and href.startswith("http"):
        links.append({"text": text, "url": href})

df = pd.DataFrame(links)
print(f"Found {len(df)} external links")
print(df.head(10))
print("All hrefs:", [a.attr("href") for a in doc("a").items()])
```

> **Look out.** The page has five links, but only two passed `href.startswith("http")`. The others, such as `/missing`, are **relative**: they are written without the site's address, and `requests` cannot fetch them as they are. To follow a relative link, join it to the page's URL with `urljoin`, as the crawler in Section 6.7 does.

### 6.6 · Advanced PyQuery techniques (slide 40)

On a real page, the data comes in repeated blocks: each product has a name, a price and a description. Select the blocks, then search **inside** each one:

```python run
from pyquery import PyQuery as pq

html = """<div class="container">
  <div class="product">
    <h3 class="name">Laptop</h3>
    <span class="price">$999</span>
    <p class="desc">High performance laptop</p>
  </div>
  <div class="product">
    <h3 class="name">Phone</h3>
    <span class="price">$699</span>
    <p class="desc">Latest smartphone</p>
  </div>
</div>"""
doc = pq(html)

for product in doc(".product").items():
    name = product.find(".name").text()
    price = product.find(".price").text()
    desc = product.find(".desc").text()
    print(f"{name}: {price} - {desc}")
```

> **Why.** `product.find(".name")` searches only within that one product, so a name can never be paired with another product's price. Collecting all names and all prices in two separate lists would go out of step as soon as one product had no price.

| Method | Moves to |
|---|---|
| `.find(sel)` | descendants that match |
| `.children()` | direct children only |
| `.parent()` | the parent element |
| `.siblings()` | the sibling elements |
| `.next()` / `.prev()` | the adjacent elements |
| `.filter(sel)` | keeps the matching ones only |
| `.not_(sel)` | excludes the matching ones |
| `.eq(n)` | the nth element |

```python run
from pyquery import PyQuery as pq

html = """<div class="container">
  <div class="product">
    <h3 class="name">Laptop</h3>
    <span class="price">$999</span>
    <p class="desc">High performance laptop</p>
  </div>
  <div class="product">
    <h3 class="name">Phone</h3>
    <span class="price">$699</span>
    <p class="desc">Latest smartphone</p>
  </div>
</div>"""
doc = pq(html)

print(doc(".product").eq(1).children().length)
print(doc(".name").eq(0).next().text())
print(doc(".name").eq(0).siblings().length)
print(doc(".price").eq(0).parent().attr("class"))
print(doc("h3, span").filter(".price").text())
print(doc("h3, span").not_(".price").text())
```

**Best practice: fetch with requests, parse with PyQuery.** `pq(url=...)` is convenient, but it hides the request. Fetching the page yourself gives you the controls of Section 2: headers, a timeout and error handling.

```python run
import requests
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

resp = requests.get("https://shop.test/stock",
                    headers={"User-Agent": "PDS-606315 student (practice)"}, timeout=10)
if resp.ok:
    doc = pq(resp.text)
    title = doc("h1").text()
    tables = doc("table").length
    print(f"Title: {title}, Tables: {tables}")
```

### 6.7 · From scraper to crawler

You now have every piece of the picture from Section 1.2. A scraper reads one page; follow its "Next" link and it reads a whole listing:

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
    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
    doc = pq(resp.text)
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

> **Why.** The "Next" link is relative (`/books?page=2`), so `urljoin` completes it. On the last page there is no such link, `attr` returns `None`, and the loop ends.

A **crawler** goes one step further: it follows every link, not one. It needs a queue of pages to visit and a set of pages already seen:

```python run
import time
import requests
import practice_server
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from pyquery import PyQuery as pq

practice_server.start()
start = "https://shop.test/"

rules = RobotFileParser()
rules.parse(requests.get(urljoin(start, "/robots.txt"), timeout=5).text.splitlines())
print("Delay asked for:", rules.crawl_delay("*"), "second(s)")

queue = [start]
seen = {start}
while queue:
    url = queue.pop(0)
    if not rules.can_fetch("*", url):
        print("skip", url)
        continue
    resp = requests.get(url, timeout=5)
    print(resp.status_code, url)
    time.sleep(0.1)
    if not resp.ok:
        continue
    for a in pq(resp.text)("a").items():
        link = urljoin(url, a.attr("href"))
        if link.startswith(start) and link not in seen:
            seen.add(link)
            queue.append(link)
```

> **Why.** `seen` stops the crawler from visiting a page twice, and so from looping forever between pages that link to each other. `link.startswith(start)` keeps it on one site. `RobotFileParser`, from Python's standard library, reads robots.txt, and `can_fetch` answers "may I request this URL?".
>
> **Look out.** The staff page was skipped only because this code asked `can_fetch` first: the server would have sent it (Section 1.6). The pause is shortened to 0.1 s for this lesson; on a real site, wait at least the delay robots.txt asks for, or your crawler becomes the overload the rules exist to prevent.

:::exercise id=w4 title="Build a table scraper"
After slide 42, exercise 3. Write `stock_rows()` that returns the data rows of the **first** wikitable on `https://shop.test/stock`, as a list of lists of strings, without the header row. The first row is `["Clean Code", "30", "4"]`.

```python
import requests
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

def stock_rows():
    pass
```

```python check
rows = stock_rows()
assert isinstance(rows, list) and len(rows) == 6, "six data rows: skip the header row, which has no <td> cells"
assert rows[0] == ["Clean Code", "30", "4"], f"first row should be ['Clean Code', '30', '4'], got {rows[0]}"
assert rows[5] == ["Networks in Practice", "25", "7"]
```
:::

:::exercise id=w5 title="Scrape every page of a listing"
Write `cheap(limit)` that returns the titles of all books costing less than `limit`, from **both** pages of `https://shop.test/books`, in page order.

```python
import requests
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

def cheap(limit):
    pass
```

```python check
assert cheap(26) == ["Python Basics", "Statistics Primer", "Networks in Practice"], "remember the second page, and convert the price with int()"
```
:::

:::exercise id=w6 title="A polite check"
Write `allowed(path)` that returns `True` if the practice site's robots.txt lets any crawler (`"*"`) fetch `https://shop.test` + `path`.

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

## 7 · Further reading and resources

### 7.1 · Beautiful Soup (slide 44)

**BeautifulSoup4** is the most widely used HTML/XML parsing library in Python. It does the same job as PyQuery with a more Pythonic style:

```bash
pip install beautifulsoup4 lxml
```

```python run
import requests
import practice_server
from bs4 import BeautifulSoup

practice_server.start()

resp = requests.get("https://shop.test/stock", timeout=5)
soup = BeautifulSoup(resp.text, "lxml")

title = soup.find("h1").text
print(f"Title: {title}")

for td in soup.find_all("td")[:3]:
    print(td.text)

tables = soup.select(".wikitable")
print(f"Found {len(tables)} wikitables")

first_link = soup.find("a")
print(f"First link: {first_link.get('href')}")
```

| Method | Description | Example |
|---|---|---|
| `find()` | the first matching element | `soup.find("h1")` |
| `find_all()` | all matching elements | `soup.find_all("p")` |
| `select()` | CSS selector (returns a list) | `soup.select(".class")` |
| `.text` | the element's text content | `element.text` |
| `.get('attr')` | an attribute's value | `tag.get('href')` |
| `.string` | the direct text child | `tag.string` |

| Feature | PyQuery | BeautifulSoup4 |
|---|---|---|
| Syntax | jQuery-like | Pythonic |
| Selectors | CSS only | CSS + `find()` |
| Speed | fast (lxml) | depends on the parser |
| Learning | easy if you know jQuery | easy for Python developers |
| Community | smaller | very large |
| Documentation | limited | excellent |

Both libraries do the same job; choose by familiarity and by what the project needs.

### 7.2 · Scrapy (slide 45)

**Scrapy** is a fast, open-source web crawling framework for Python. Where requests + PyQuery handle individual pages, Scrapy manages the whole pipeline: discovering URLs, downloading pages, extracting data and saving results.

- built-in concurrency (asynchronous I/O);
- automatic request throttling;
- built-in data export (CSV, JSON, XML);
- middleware for proxies and user agents;
- robots.txt handling;
- a shell for interactive debugging.

```bash
pip install scrapy
scrapy startproject myproject
```

A basic spider. It needs a terminal and a Scrapy project, so it does not run here; compare its two halves with Section 6.7:

```python
import scrapy

class WikiSpider(scrapy.Spider):
    name = "wiki_spider"
    start_urls = ["https://en.wikipedia.org/wiki/Amman"]

    def parse(self, response):
        # Extract all table data
        for table in response.css('.wikitable'):
            headers = table.css('th::text').getall()
            for row in table.css('tr'):
                cells = row.css('td::text').getall()
                if cells:
                    yield dict(zip(headers, cells))

        # Follow links to other pages
        for link in response.css('a::attr(href)').getall():
            if link.startswith('/wiki/'):
                yield response.follow(link, self.parse)

# Run: scrapy crawl wiki_spider -o output.csv
```

The first loop is the scraper; the second is the crawler, with Scrapy keeping the queue and the "seen" set for you.

**When to use what?** requests + PyQuery/BS4: small projects, a few pages, quick scripts, learning. Scrapy: large-scale crawling, thousands of pages, production systems. The slide's rule of thumb: below about 100 pages, use requests; for more, consider Scrapy.

> **Side note.** The slide lists "automatic robots.txt handling". Scrapy obeys robots.txt when its `ROBOTSTXT_OBEY` setting is on; the project that `scrapy startproject` creates switches it on, so check your `settings.py` ([Scrapy documentation](https://docs.scrapy.org/en/latest/)). The spider above also follows every `/wiki/` link, which on Wikipedia means millions of pages: a real spider needs a limit.

### 7.3 · Libraries compared (slide 46)

| Feature | Requests + PyQuery | BeautifulSoup4 | Scrapy |
|---|---|---|---|
| Type | library combination | library | full framework |
| Best for | quick scripts | medium projects | large-scale crawling |
| Learning curve | easy | easy | moderate |
| Speed | moderate (synchronous) | moderate (synchronous) | fast (asynchronous) |
| CSS selectors | yes (jQuery-like) | yes + `find()` | yes + XPath |
| Concurrency | manual (threads) | manual (threads) | built in (Twisted) |
| Data export | manual | manual | built in (CSV, JSON) |
| JavaScript | no | no | via Splash / Playwright |
| robots.txt | manual check | manual check | by setting |
| Community | medium | very large | large |

The slide also charts GitHub stars for each library; those counts change, so look them up when you need them. Start with requests + PyQuery/BS4 for learning, then move to Scrapy for projects with thousands of pages.

### 7.4 · Mini project: a complete table scraper (slide 47)

The slide's project puts fetching, parsing, extracting and saving into one function. Here it runs on the practice site's stock report:

```python run
import os
import requests
import pandas as pd
import practice_server
from pyquery import PyQuery as pq

practice_server.start()

def scrape_tables(url, table_class="wikitable"):
    """
    Scrape all tables with the given class from a page.
    Returns a list of DataFrames.
    """
    # Step 1: Fetch the page
    headers = {"User-Agent": "PDS-606315 student (Educational Scraper)"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()

    # Step 2: Parse HTML
    doc = pq(resp.text)
    tables = doc(f".{table_class}")
    print(f"Found {tables.length} tables with class '{table_class}'")

    # Step 3: Extract each table
    dataframes = []
    for i, table_elem in enumerate(tables.items()):
        headers_list = [th.text() for th in table_elem("th").items()]
        rows = []
        for tr in table_elem("tr").items():
            cells = [td.text() for td in tr("td").items()]
            if cells:
                rows.append(cells)
        if rows:
            df = pd.DataFrame(rows, columns=headers_list[:len(rows[0])])
            dataframes.append(df)
            print(f"  Table {i+1}: {len(rows)} rows x {df.shape[1]} columns")
    return dataframes

results = scrape_tables("https://shop.test/stock")
for i, df in enumerate(results):
    df.to_csv(f"table_{i+1}.csv", index=False)
    print(f"Saved table_{i+1}.csv")
    os.remove(f"table_{i+1}.csv")
```

> **Side note.** The slide calls this project a "News Headline Scraper", but its code scrapes the tables of the Amman Wikipedia page (`scrape_wikipedia_tables`). The function here is the same, with the column names added from the header cells.

### 7.5 · Common pitfalls and best practices (slide 48)

You have now met each of the slide's eight pitfalls in action:

| Pitfall | The fix | Where you saw it |
|---|---|---|
| No error handling | `try`/`except`, and check status codes | 2.1, 2.4 |
| Not setting timeouts | always pass `timeout=` | 2.4 |
| Missing User-Agent | send an honest one | 2.5 |
| Hardcoded selectors | sites change their HTML: keep selectors simple, and check what they match | 6.2 |
| No rate limiting | `time.sleep()` between requests | 6.7 |
| Not saving progress | in a long scrape, save the data at intervals | 7.4 |
| Ignoring robots.txt | check it first, and obey it | 1.6, 6.7 |
| Assuming static HTML | many sites build the page with JavaScript; `requests` gets only the initial HTML | below |

When you send requests too fast, a server may answer **429 Too Many Requests** and say how long to wait:

```python run
import time
import requests
import practice_server

practice_server.start()

resp = requests.get("https://shop.test/busy", timeout=5)
print(resp.status_code, resp.headers.get("Retry-After"))

if resp.status_code == 429:
    time.sleep(int(resp.headers["Retry-After"]))
    resp = requests.get("https://shop.test/busy", timeout=5)
print(resp.status_code, resp.text)
```

> **Look out.** If a selector finds nothing although you can see the element in your browser, the page was probably built by JavaScript after loading. `requests` does not run JavaScript. Print `resp.text` to see what really arrived; the data often comes from a JSON API that the browser's Network tab reveals.

### 7.6 · Quick reference (slide 49)

| Requests | |
|---|---|
| GET request | `requests.get(url)` |
| POST request | `requests.post(url, json=data)` |
| With parameters | `requests.get(url, params={"q": "..."})` |
| Status check | `resp.ok` / `resp.status_code` |
| Response text | `resp.text` / `resp.content` |
| Parse JSON | `resp.json()` |
| Timeout | `requests.get(url, timeout=5)` |
| Headers | `requests.get(url, headers={...})` |

| PyQuery | |
|---|---|
| Load URL | `pq(url="...")` |
| Load string | `pq(html_string)` |
| Select tag / class / ID | `doc('tag')` / `doc('.class')` / `doc('#id')` |
| Get text | `.text()` |
| Get attribute | `.attr('href')` |
| Iterate | `for el in doc('a').items():` |

| Data handling | |
|---|---|
| JSON to dict | `resp.json()` |
| JSON to DataFrame | `pd.DataFrame(resp.json())` |
| Save CSV / JSON | `df.to_csv("file.csv")` / `df.to_json("file.json")` |
| Table scrape | `doc('.wikitable')` |
| Rows / cells | `doc('tr').items()` / `doc('td').items()` |
| List comprehension | `[td.text() for td in ...]` |

### 7.7 · Learning resources (slide 50)

- **Documentation:** Python Requests (docs.python-requests.org), PyQuery (pyquery.readthedocs.io), [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/), [Scrapy](https://docs.scrapy.org/).
- **Practice websites:** httpbin.org (request and response testing), jsonplaceholder.typicode.com (a fake REST API), quotes.toscrape.com and books.toscrape.com (sites made for scraping practice).
- **Free APIs:** REST Countries (restcountries.com), JSONPlaceholder, OpenWeatherMap (openweathermap.org/api), GitHub API (api.github.com).
- **Books:** *Web Scraping with Python* by Ryan Mitchell (O'Reilly); *Automate the Boring Stuff with Python* by Al Sweigart (web scraping chapter, free online); *Python Web Scraping Cookbook* by Michael Heydt; Real Python's tutorials (realpython.com).

## Summary (slide 51)

1. **Introduction.** Web scraping collects data from pages; crawling discovers URLs; they work together.
2. **Requests library.** Make HTTP requests (GET, POST), handle errors, manage sessions and authentication.
3. **GET requests.** Retrieve pages, send URL parameters, read the response as text, content or JSON.
4. **Reading JSON.** Parse API responses with `.json()`, and convert them to DataFrames with Pandas.
5. **Sending parameters.** POST data with `json=` or `data=`; know how GET and POST differ.
6. **HTML parsing.** Use PyQuery or BS4 with CSS selectors to extract structured data from HTML.
7. **Further reading.** Beautiful Soup for medium projects; Scrapy for large-scale production crawling.

Practice is the key: start with simple scripts, then build larger scrapers as your confidence grows.

**The practice site as a real server.** In Codespaces or on your own computer, download [practice_server.py](practice/practice_server.py), run `python practice_server.py`, and open `http://localhost:8000` in a browser. The same pages, robots.txt and API are then served over real HTTP, and your scripts can use that address in place of `https://shop.test`.
