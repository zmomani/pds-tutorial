"""
Checks for the Colab snippets (```python colab blocks):

1. colab/ is up to date: it equals a fresh run of tools/build_colab.py;
2. the site (colab.js, run in Node) and the generator find the same snippets, in the same
   order, with the same code, headings and URLs, in every lesson and in tests/fixtures/;
3. every committed notebook runs top to bottom (nbclient, python3 kernel, 120 s per cell),
   in a new empty folder, which shows that its setup cells are enough. An exercise snippet
   (```python colab starter id=name) must instead fail in its own cell, and pass with the
   reference solution SOLUTIONS["<lesson-id>/<name>"] from tests/solutions.py in its place.

The data cells normally download from GitHub. Here they copy data/ instead, through the
PDS_COLAB_DATA_DIR override (set it yourself to point elsewhere; PDS_COLAB_DOWNLOAD=1 downloads for real).

Run from the repository root:  python tests/run_colab.py   (tests/run_lessons.py calls it too)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_colab  # noqa: E402


def check_fresh() -> int:
    problems = build_colab.differences(ROOT)
    for m in problems:
        print(f"✗ colab/ {m}  (run: python tools/build_colab.py)")
    return len(problems)


def check_parity() -> int:
    manifest = json.loads((ROOT / "lessons" / "manifest.json").read_text(encoding="utf-8"))
    files = [ROOT / "lessons" / l["file"] for l in manifest] + sorted((ROOT / "tests" / "fixtures").glob("*.md"))
    ids = {ROOT / "lessons" / l["file"]: l["id"] for l in manifest}
    node = shutil.which("node")
    if not node:
        print("✗ Node.js not found: it is needed to check that the site numbers Colab snippets like the generator")
        return 1
    res = subprocess.run([node, str(ROOT / "tests" / "colab_parity.js"), *map(str, files)],
                         capture_output=True, text=True, cwd=ROOT)
    if res.returncode:
        print("✗ tests/colab_parity.js failed\n" + res.stderr)
        return 1
    site = json.loads(res.stdout)
    failures = 0
    for f in files:
        lesson_id = ids.get(f, f.stem)
        py = build_colab.scan(f.read_text(encoding="utf-8"))
        js = site[str(f)]
        name = f.relative_to(ROOT)
        if len(py) != len(js):
            failures += 1
            print(f"✗ {name}: the site finds {len(js)} Colab snippets, the generator {len(py)}")
            continue
        for p, j in zip(py, js):
            expected = {"n": p["n"], "info": p["info"], "starter": build_colab.is_starter(p["info"]),
                        "heading": p["heading"], "code": p["code"],
                        "url": build_colab.colab_url(lesson_id, p["n"])}
            got = {k: j[k] for k in expected}
            if got != expected:
                failures += 1
                print(f"✗ {name} snippet {p['n']}: site {got} != generator {expected}")
            if j["rendered"] != p["code"]:
                failures += 1
                print(f"✗ {name} snippet {p['n']}: the page shows different code than the notebook gets")
    if not failures:
        print(f"✓ Colab numbering: site and generator agree on {len(files)} files")
    return failures


def _first_error(nb) -> tuple[int, dict] | None:
    for i, cell in enumerate(nb.cells):
        for o in cell.get("outputs", []):
            if o.get("output_type") == "error":
                return i, o
    return None


def _execute(nb, tmp: str):
    """Run every cell (errors are recorded, not raised). Returns (notebook, problem or None)."""
    from nbclient import NotebookClient
    client = NotebookClient(nb, timeout=120, kernel_name="python3", allow_errors=True,
                            extra_arguments=["--IPKernelApp.log_level=ERROR"],
                            resources={"metadata": {"path": tmp}})
    try:
        # the kernel's own terminal output (for example tracebacks that child processes print
        # straight to stderr) is not part of the notebook; keep it out of the test log
        client.execute(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:  # a cell over the time limit, or a dead kernel
        return nb, f"{type(e).__name__}: {str(e).strip().splitlines()[-1] if str(e).strip() else ''}"
    return nb, None


def run_notebooks() -> int:
    notebooks = sorted((ROOT / "colab").glob("*/*.ipynb"))
    if not notebooks:
        print("✓ no Colab notebooks to execute")
        return 0
    try:
        import nbformat
        import nbclient  # noqa: F401
    except ImportError:
        print("✗ nbclient/nbformat not installed: pip install -r requirements.txt")
        return 1
    from solutions import SOLUTIONS

    manifest = json.loads((ROOT / "lessons" / "manifest.json").read_text(encoding="utf-8"))
    snippets = {}
    for lesson in manifest:
        md = (ROOT / "lessons" / lesson["file"]).read_text(encoding="utf-8")
        for b in build_colab.scan(md):
            snippets[f"colab/{lesson['id']}/{build_colab.nn(b['n'])}.ipynb"] = (lesson["id"], b)

    env_before = os.environ.get("PDS_COLAB_DATA_DIR")
    if os.environ.get("PDS_COLAB_DOWNLOAD") == "1":
        os.environ.pop("PDS_COLAB_DATA_DIR", None)
    else:
        local = Path(env_before or "data")
        os.environ["PDS_COLAB_DATA_DIR"] = str(local if local.is_absolute() else (ROOT / local).resolve())

    def run(nb):
        with tempfile.TemporaryDirectory(prefix="colab-") as tmp:   # a fresh, empty folder each time
            return _execute(nb, tmp)

    failures = 0
    try:
        for path in notebooks:
            rel = path.relative_to(ROOT).as_posix()
            lesson_id, block = snippets[rel]
            where = f"{rel} (snippet {block['n']}, section \"{block['heading']}\")"
            nb = nbformat.read(path, as_version=4)
            nbformat.validate(nb)
            if "live" in block["info"].split():   # calls a real website: checked by hand, not in CI
                print(f"- {rel} (needs the live internet, not executed)")
                continue
            last = len(nb.cells) - 1
            done, crash = run(nb)
            err = _first_error(done)
            if crash:
                failures += 1
                print(f"✗ {where}: {crash}")
                continue
            if not build_colab.is_starter(block["info"]):
                if err:
                    failures += 1
                    i, o = err
                    part = "the snippet" if i == last else f"setup cell {i}"
                    print(f"✗ {where}: {part} raised {o['ename']}: {o['evalue']}")
                else:
                    print(f"✓ {rel}")
                continue
            # an exercise snippet: setup must work, the untouched starter must fail its checks,
            # and the reference solution must pass them
            if err and err[0] != last:
                failures += 1
                print(f"✗ {where}: setup cell {err[0]} raised {err[1]['ename']}: {err[1]['evalue']}")
                continue
            if not err:
                failures += 1
                print(f"✗ {where}: the untouched starter already passes its checks (vacuous)")
                continue
            sid = build_colab.snippet_id(block["info"])
            key = f"{lesson_id}/{sid}" if sid else None
            if not key or key not in SOLUTIONS:
                failures += 1
                print(f"✗ {where}: exercise snippet without a reference solution "
                      f"(give it id=<name> and add SOLUTIONS[\"{lesson_id}/<name>\"] to tests/solutions.py)")
                continue
            nb_sol = nbformat.read(path, as_version=4)
            nb_sol.cells[last].source = SOLUTIONS[key].strip("\n")
            done, crash = run(nb_sol)
            err = _first_error(done)
            if crash or err:
                failures += 1
                msg = crash or f"{err[1]['ename']}: {err[1]['evalue']}"
                print(f"✗ {where}: the reference solution {key} fails: {msg}")
            else:
                print(f"✓ {rel} (exercise: starter fails, solution passes)")
    finally:
        if env_before is None:
            os.environ.pop("PDS_COLAB_DATA_DIR", None)
        else:
            os.environ["PDS_COLAB_DATA_DIR"] = env_before
    return failures


def main() -> int:
    failures = check_fresh() + check_parity() + run_notebooks()
    print("Colab: ALL GOOD" if not failures else f"Colab: {failures} problem(s)")
    return failures


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
