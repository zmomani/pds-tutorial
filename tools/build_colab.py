"""
Build the Google Colab notebooks for the ```python colab snippets in the lessons.

For snippet n of lesson <id> (numbered 1, 2, 3, ... in document order) this writes
colab/<id>/<nn>.ipynb with:

  1. a title cell: lesson title, the section heading above the snippet, a link to the lesson page;
  2. setup cells from the manifest entry's "colab_setup" (if any):
       "files": one %%writefile cell per file, copied from colab/<id>/setup/<file>;
       "data":  one cell that downloads each file from the site's data/ folder into data/;
  3. the snippet itself.

The scan mirrors colab.js (used by the site); tests/run_colab.py checks that both agree.
Output is deterministic and has no outputs, so the files can be committed and compared.

    python tools/build_colab.py           write colab/ (and delete notebooks no snippet needs)
    python tools/build_colab.py --check   exit 1 if colab/ differs from a fresh build
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REPO = "zmomani/pds-tutorial"
BRANCH = "main"
SITE = "https://zmomani.github.io/pds-tutorial/"
DATA_URL = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/data/"

OPEN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
CLOSE = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*))?$")


# --------------------------------------------------------------------------- scan (same as colab.js)
def is_colab_info(info: str) -> bool:
    words = info.split()
    return bool(words) and words[0] == "python" and "colab" in words[1:]


def _strip_indent(line: str, n: int) -> str:
    i = 0
    while i < n and i < len(line) and line[i] == " ":
        i += 1
    return line[i:]


def scan(md: str) -> list[dict]:
    """Every Colab snippet, in document order: [{n, line, heading, code}]."""
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks: list[dict] = []
    fence = None
    heading = ""
    for i, line in enumerate(lines):
        if fence:
            c = CLOSE.match(line)
            if c and c.group(1)[0] == fence["ch"] and len(c.group(1)) >= fence["len"]:
                if fence["block"]:
                    fence["block"]["code"] = "\n".join(fence["body"])
                    blocks.append(fence["block"])
                fence = None
            elif fence["block"]:
                fence["body"].append(_strip_indent(line, fence["indent"]))
            continue
        o = OPEN.match(line)
        if o and not (o.group(2)[0] == "`" and "`" in o.group(3)):
            block = ({"n": len(blocks) + 1, "line": i, "info": o.group(3).strip(), "heading": heading, "code": ""}
                     if is_colab_info(o.group(3)) else None)
            fence = {"ch": o.group(2)[0], "len": len(o.group(2)), "indent": len(o.group(1)),
                     "block": block, "body": []}
            continue
        h = HEADING.match(line)
        if h:
            heading = re.sub(r"[ \t]+#+[ \t]*$", "", h.group(2) or "").strip()
    if fence and fence["block"]:
        fence["block"]["code"] = "\n".join(fence["body"])
        blocks.append(fence["block"])
    return blocks


def is_starter(info: str) -> bool:
    """An exercise snippet (```python colab starter id=name): its checks fail until completed."""
    return "starter" in info.split()


def snippet_id(info: str) -> str | None:
    """The id=name of a snippet, which keys its reference solution in tests/solutions.py."""
    for word in info.split():
        if word.startswith("id="):
            return word[3:]
    return None


def nn(n: int) -> str:
    return f"{n:02d}"


def colab_url(lesson_id: str, n: int) -> str:
    return f"https://colab.research.google.com/github/{REPO}/blob/{BRANCH}/colab/{lesson_id}/{nn(n)}.ipynb"


def lesson_url(lesson_id: str) -> str:
    return f"{SITE}#/lesson/{lesson_id}"


# --------------------------------------------------------------------------- notebooks
def _source(text: str) -> list[str]:
    """nbformat's list-of-lines form: every line but the last keeps its newline."""
    lines = text.split("\n")
    return [ln + "\n" for ln in lines[:-1]] + ([lines[-1]] if lines[-1] else [])


def _cell(kind: str, cid: str, text: str) -> dict:
    cell = {"cell_type": kind, "id": cid, "metadata": {}, "source": _source(text)}
    if kind == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def setup_cells(lesson: dict) -> list[tuple[str, str]]:
    """(kind, text) pairs for the lesson's colab_setup."""
    setup = lesson.get("colab_setup") or {}
    cells = []
    for name in setup.get("files", []):
        if "/" in name or "\\" in name or name.startswith("."):
            raise ValueError(f"{lesson['id']}: colab_setup file {name!r} must be a plain file name")
        src = ROOT / "colab" / lesson["id"] / "setup" / name
        if not src.is_file():
            raise FileNotFoundError(f"{lesson['id']}: colab_setup file not found: {src.relative_to(ROOT)}")
        body = src.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        cells.append(("code", f"%%writefile {name}\n{body}\n"))
    data = setup.get("data", [])
    for name in data:
        if not (ROOT / "data" / name).is_file():
            raise FileNotFoundError(f"{lesson['id']}: colab_setup data file not found: data/{name}")
    if data:
        cells.append(("code", "\n".join([
            "# Course data files: downloaded into data/, the same paths as on the lesson page.",
            "import os, shutil, urllib.request",
            "",
            f'BASE = "{DATA_URL}"',
            f"FILES = {json.dumps(data)}",
            'LOCAL = os.environ.get("PDS_COLAB_DATA_DIR")   # set only by the course\'s automated tests',
            'os.makedirs("data", exist_ok=True)',
            "for name in FILES:",
            '    target = os.path.join("data", name)',
            "    if LOCAL:",
            "        shutil.copy(os.path.join(LOCAL, name), target)",
            "    else:",
            "        urllib.request.urlretrieve(BASE + name, target)",
            'print("data ready:", ", ".join(FILES))',
        ])))
    return cells


def build_notebook(lesson: dict, block: dict, total: int) -> str:
    title = [
        f"# {lesson['title']}",
        "",
        f"**{block['heading']}** · snippet {block['n']} of {total}" if block["heading"]
        else f"Snippet {block['n']} of {total}",
        "",
        f"From the lesson page: [{lesson['week']} · {lesson['title']}]({lesson_url(lesson['id'])})",
    ]
    if is_starter(block["info"]):
        title += ["", "**An exercise.** Complete the code in the last cell and run it; "
                  "the checks at its end tell you when your answer is right."]
    setup = setup_cells(lesson)
    if setup:
        title += ["", "Run the cells in order: the first "
                  + ("cell prepares" if len(setup) == 1 else f"{len(setup)} cells prepare")
                  + " the files this example needs."]
    cells = [_cell("markdown", "title", "\n".join(title))]
    cells += [_cell(kind, f"setup-{k + 1}", text) for k, (kind, text) in enumerate(setup)]
    cells.append(_cell("code", "snippet", block["code"]))
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return json.dumps(nb, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def build(root: Path = ROOT) -> dict[str, str]:
    """{path relative to root: notebook text} for every snippet of every lesson in the manifest."""
    manifest = json.loads((root / "lessons" / "manifest.json").read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for lesson in manifest:
        md = (root / "lessons" / lesson["file"]).read_text(encoding="utf-8")
        blocks = scan(md)
        for b in blocks:
            out[f"colab/{lesson['id']}/{nn(b['n'])}.ipynb"] = build_notebook(lesson, b, len(blocks))
    return out


def existing(root: Path = ROOT) -> dict[str, str]:
    """The generated notebooks currently on disk (setup/ folders are sources, not output)."""
    return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted((root / "colab").glob("*/*.ipynb"))}


def differences(root: Path = ROOT) -> list[str]:
    fresh, disk = build(root), existing(root)
    msgs = [f"missing: {p}" for p in sorted(set(fresh) - set(disk))]
    msgs += [f"stale (no snippet uses it): {p}" for p in sorted(set(disk) - set(fresh))]
    msgs += [f"out of date: {p}" for p in sorted(set(fresh) & set(disk)) if fresh[p] != disk[p]]
    return msgs


def write(root: Path = ROOT) -> None:
    fresh = build(root)
    for rel in sorted(set(existing(root)) - set(fresh)):
        (root / rel).unlink()
        print("deleted", rel)
    for rel, text in sorted(fresh.items()):
        path = root / rel
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", rel)
    print(len(fresh), "Colab notebook(s) up to date")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        problems = differences()
        for m in problems:
            print("✗", m)
        if problems:
            print("Run:  python tools/build_colab.py")
        sys.exit(1 if problems else 0)
    write()
