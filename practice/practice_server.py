"""A small practice website for the web scraping lesson (606315).

In the tutorial (or any script):   import practice_server; practice_server.start()
    requests to https://shop.test are then answered by this file; nothing goes on the network.
In a terminal (Codespaces or your own computer):   python practice_server.py
    serves the same site at http://localhost:8000 so you can open it in a browser.
"""
import base64
import json
import struct
import time
import zlib
from email.message import Message
from http.client import responses
from io import BytesIO
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

BASE = "https://shop.test"

ROBOTS = """User-agent: *
Disallow: /private/
Allow: /
Crawl-delay: 1
"""

BOOKS = [
    (1, "Clean Code", 30, "programming"),
    (2, "Python Basics", 20, "programming"),
    (3, "Data Science Handbook", 45, "data"),
    (4, "Statistics Primer", 18, "data"),
    (5, "Deep Learning", 60, "ai"),
    (6, "Networks in Practice", 25, "networks"),
]

USERS = [
    (1, "Ahmad Al-Omari", "ahmad@example.com", "Amman"),
    (2, "Sara Haddad", "sara@example.com", "Irbid"),
    (3, "Lina Khoury", "lina@example.com", "Amman"),
    (4, "Omar Nasser", "omar@example.com", "Zarqa"),
    (5, "Rania Abdelrahman", "rania@example.com", "Aqaba"),
    (6, "Yousef Saleh", "yousef@example.com", "Salt"),
]

COPIES = [4, 12, 3, 9, 2, 7]

STATE = {}


def _png():
    """A real 8 x 8 pixel PNG image, built here so the site needs no image file."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    row = b"\x00" + b"\x1f\x3a\x5f" * 8
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * 8)) + chunk(b"IEND", b""))


def reset():
    """Restore the starting data."""
    STATE["students"] = {5: {"id": 5, "name": "Ahmad", "age": 22}}
    STATE["busy_hits"] = 0


reset()


def _page(title, body):
    html = (f"<!DOCTYPE html>\n<html>\n<head><title>{title}</title></head>\n<body>\n"
            f"<h1>{title}</h1>\n{body}\n"
            '<p id="nav"><a href="/">Home</a> <a href="/about">About</a></p>\n</body>\n</html>\n')
    return 200, {"Content-Type": "text/html; charset=utf-8"}, html


def _json(data, status=200, headers=None):
    return status, {"Content-Type": "application/json", **(headers or {})}, json.dumps(data)


def _text(text, status=200, headers=None):
    return status, {"Content-Type": "text/plain; charset=utf-8", **(headers or {})}, text


def _card(b):
    i, title, price, cat = b
    return (f'<div class="book" data-category="{cat}">\n'
            f'  <h2><a href="/book/{i}">{title}</a></h2>\n'
            f'  <span class="price">{price}</span>\n</div>')


def _route(method, path, query, headers, body):
    args = {k: v[0] for k, v in query.items()}
    ctype = headers.get("content-type", "")
    form, data = {}, None
    if body and "json" in ctype:
        data = json.loads(body)
    elif body and "x-www-form-urlencoded" in ctype:
        form = {k: v[0] for k, v in parse_qs(body).items()}

    if path == "/echo":
        return _json({"method": method, "args": args, "form": form, "json": data,
                      "content_type": ctype, "user_agent": headers.get("user-agent", "")})
    if path.startswith("/status/") and path[8:].isdigit():
        code = int(path[8:])
        return _text(f"status {code}", code)

    if path == "/api/students" or path.startswith("/api/students/"):
        return _students(method, path, args, data)
    if path == "/login":
        if method != "POST":
            return _text("Use POST", 405, {"Allow": "POST"})
        if form == {"username": "student", "password": "practice"}:
            return _text("Welcome", 200, {"Set-Cookie": "session=abc123; Path=/"})
        return _text("Wrong user name or password", 401)

    if method not in ("GET", "HEAD"):
        return _text("Method not allowed", 405, {"Allow": "GET, HEAD"})

    if path == "/robots.txt":
        return _text(ROBOTS)
    if path == "/":
        return _page("Practice Book Shop",
                     '<ul id="menu">\n<li><a href="/books">All books</a></li>\n'
                     '<li><a href="/stock">Stock report</a></li>\n'
                     '<li><a href="/about">About</a></li>\n'
                     '<li><a href="/private/prices">Staff prices</a></li>\n</ul>')
    if path == "/about":
        return _page("About", '<p class="desc">A shop that exists only for practice.</p>\n'
                              '<p><a href="/missing">An old link</a></p>\n'
                              '<div id="links">\n'
                              '  <a href="https://www.uop.edu.jo" class="uni">UOP</a>\n'
                              '  <a href="https://www.python.org" class="lang">Python</a>\n'
                              '</div>')
    if path == "/stock":
        rows = "\n".join(f"<tr><td>{b[1]}</td><td>{b[2]}</td><td>{n}</td></tr>" for b, n in zip(BOOKS, COPIES))
        cats = sorted({b[3] for b in BOOKS})
        counts = "\n".join(f"<tr><td>{c}</td><td>{sum(b[3] == c for b in BOOKS)}</td></tr>" for c in cats)
        return _page("Stock report",
                     '<table class="plain">\n<tr><td>Shop</td><td>Practice Book Shop</td></tr>\n</table>\n'
                     '<table class="wikitable">\n<tr><th>Title</th><th>Price</th><th>Copies</th></tr>\n'
                     f'{rows}\n</table>\n'
                     '<table class="wikitable">\n<tr><th>Category</th><th>Books</th></tr>\n'
                     f'{counts}\n</table>')
    if path == "/logo.png":
        return 200, {"Content-Type": "image/png"}, _png()
    if path == "/slow":
        return _text("Finally: this page takes 3 seconds to answer")
    if path == "/api/users":
        return _json([{"id": i, "name": n, "email": e, "city": c} for i, n, e, c in USERS])
    if path == "/api/me":
        auth = headers.get("authorization", "")
        if auth == "Basic " + base64.b64encode(b"student:practice").decode():
            return _json({"user": "student", "auth": "basic"})
        if auth == "Bearer practice-token":
            return _json({"user": "student", "auth": "token"})
        return _json({"error": "authentication required"}, 401, {"WWW-Authenticate": 'Basic realm="practice"'})
    if path == "/books":
        page = int(args["page"]) if args.get("page", "").isdigit() else 1
        word = args.get("q", "").lower()
        found = [b for b in BOOKS if word in b[1].lower()]
        shown = found[(page - 1) * 3:page * 3] if page > 0 else []
        cards = "\n".join(map(_card, shown)) or "<p>No books.</p>"
        if page * 3 < len(found):
            nxt = f"/books?page={page + 1}" + (f"&q={word}" if word else "")
            cards += f'\n<a class="next" href="{nxt}">Next</a>'
        return _page("Books", cards)
    if path.startswith("/book/"):
        for b in BOOKS:
            if path == f"/book/{b[0]}":
                return _page(b[1], _card(b) + '\n<a href="/books">Back to the list</a>')
    if path == "/private/prices":
        return _page("Staff prices", "<p>Disallowed by robots.txt, yet the server still sends it.</p>")
    if path == "/api/books":
        return _json([{"id": i, "title": t, "price": p, "category": c} for i, t, p, c in BOOKS])
    if path == "/account":
        if "session=abc123" in headers.get("cookie", ""):
            return _page("Your account", '<p class="desc">Signed in as student.</p>')
        return _text("Please log in first", 401)
    if path == "/old-about":
        return _text("Moved", 301, {"Location": "/about"})
    if path == "/bots":
        if headers.get("user-agent", "").startswith("python-requests"):
            return _text("Forbidden: identify your program with a User-Agent", 403)
        return _text("Hello, identified visitor")
    if path == "/busy":
        STATE["busy_hits"] += 1
        if STATE["busy_hits"] % 2:
            return _text("Too many requests", 429, {"Retry-After": "1"})
        return _text("OK now")
    return _text("Not found", 404)


def _students(method, path, args, data):
    students = STATE["students"]
    if path == "/api/students":
        if method in ("GET", "HEAD"):
            rows = list(students.values())
            if "age" in args:
                rows = [s for s in rows if str(s["age"]) == args["age"]]
            return _json(rows)
        if method == "POST":
            if not isinstance(data, dict):
                return _json({"error": "send a JSON object"}, 400)
            new_id = max(students, default=0) + 1
            students[new_id] = {**data, "id": new_id}
            return _json(students[new_id], 201, {"Location": f"/api/students/{new_id}"})
        return _json({"error": "method not allowed"}, 405, {"Allow": "GET, HEAD, POST"})

    tail = path.rsplit("/", 1)[1]
    sid = int(tail) if tail.isdigit() else None
    if sid not in students:
        return _json({"error": "no such student"}, 404)
    if method in ("GET", "HEAD"):
        return _json(students[sid])
    if method == "DELETE":
        del students[sid]
        return 204, {}, ""
    if method in ("PUT", "PATCH"):
        if not isinstance(data, dict):
            return _json({"error": "send a JSON object"}, 400)
        old = students[sid] if method == "PATCH" else {}
        students[sid] = {**old, **data, "id": sid}
        return _json(students[sid])
    return _json({"error": "method not allowed"}, 405, {"Allow": "GET, HEAD, PUT, PATCH, DELETE"})


def handle(method, url, headers=None, body=None):
    """Answer one request: returns (status, headers, body_bytes)."""
    parts = urlsplit(url)
    headers = {k.lower(): v for k, v in (headers or {}).items()}
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    status, out, text = _route(method, parts.path or "/", parse_qs(parts.query), headers, body)
    payload = text if isinstance(text, bytes) else text.encode("utf-8")
    out["Content-Length"] = str(len(payload))
    out["Server"] = "PracticeServer/1.0"
    return status, out, b"" if method == "HEAD" else payload


def start():
    """Make `requests` send everything for shop.test to this file."""
    import requests
    from requests.adapters import HTTPAdapter

    reset()
    if getattr(HTTPAdapter, "_practice", False):
        return
    real_send = HTTPAdapter.send

    def send(adapter, request, **kwargs):
        parts = urlsplit(request.url)
        if parts.hostname == "offline.test":   # a host that cannot be reached
            raise requests.exceptions.ConnectionError("Failed to resolve 'offline.test'", request=request)
        if parts.hostname != "shop.test":
            return real_send(adapter, request, **kwargs)
        limit = kwargs.get("timeout")
        limit = limit[1] if isinstance(limit, tuple) else limit
        if parts.path == "/slow" and limit is not None and limit < 3:   # the wait is simulated, not real
            raise requests.exceptions.ReadTimeout(f"shop.test: read timed out (read timeout={limit})", request=request)
        status, headers, payload = handle(request.method, request.url, request.headers, request.body)
        message = Message()
        for key, value in headers.items():
            message[key] = value
        response = requests.Response()
        response.status_code = status
        response.reason = responses.get(status, "")
        response.headers.update(headers)
        response.url = request.url
        response.request = request
        response.encoding = requests.utils.get_encoding_from_headers(response.headers)
        response._content = payload
        response._content_consumed = True
        response.raw = BytesIO(payload)
        response.raw._original_response = SimpleNamespace(msg=message)
        response.raw.release_conn = lambda: None
        requests.cookies.extract_cookies_to_jar(response.cookies, request, response.raw)
        return response

    HTTPAdapter.send = send
    HTTPAdapter._practice = True


def serve(port=8000):
    """Run the same site as a real local web server."""
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def answer(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if self.path.startswith("/slow"):
                time.sleep(3)
            status, headers, payload = handle(self.command, self.path, dict(self.headers), body)
            self.send_response(status)
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = answer

    print(f"Practice site: http://localhost:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    serve()
