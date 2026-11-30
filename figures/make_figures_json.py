"""
Draw the diagrams of lesson 07 (JSON) as SVG files.

The diagrams are original drawings made for this course. Re-run after editing:
    python figures/make_figures_json.py
"""
from __future__ import annotations

import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT))
from make_figures import (GREEN_FILL, GREEN_LINE, INK, MONO, MUTED, NAVY, REAL_FILL, RES_FILL, RES_LINE,  # noqa: E402
                          svg_open, table, text)

GREY_FILL, GREY_LINE = "#f6f8fa", "#9fb0c3"


def box(x, y, w, h, fill, line, rx=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{line}" stroke-width="1.4"/>'


def arrow(x1, y1, x2, y2, color=NAVY):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8" '
            f'marker-end="url(#a)"/>')


def code_lines(x, y, lines, size=11.5, fill=INK, gap=16):
    return "".join(f'<text x="{x}" y="{y + i * gap}" font-size="{size}" fill="{fill}" text-anchor="start" '
                   f'font-family="{MONO}" xml:space="preserve">{s}</text>' for i, s in enumerate(lines))


def functions_figure():
    W, H = 760, 400
    p = [svg_open(W, H, "The four functions of the json module",
                  "A Python object on the left. json.dumps turns it into a JSON string in memory and json.loads "
                  "turns the string back. json.dump writes it to a JSON file and json.load reads the file back.")]
    # Python object
    p.append(box(30, 130, 230, 150, REAL_FILL, NAVY))
    p.append(text(145, 154, "Python object", size=14, fill=NAVY, weight="600"))
    p.append(text(145, 172, "(in memory)", size=11.5, fill=MUTED))
    p.append(code_lines(48, 198, ['{"name": "Rama Saed",', ' "age": 21,', ' "GPA": 3.0,', ' "job": None}']))
    p.append(text(145, 268, "dict, list, str, int, float, bool, None", size=10.5, fill=MUTED))
    # JSON string
    p.append(box(500, 40, 235, 120, RES_FILL, RES_LINE))
    p.append(text(617, 64, "JSON string", size=14, fill=RES_LINE, weight="600"))
    p.append(text(617, 82, "(text in memory, type str)", size=11.5, fill=MUTED))
    p.append(code_lines(514, 108, ["'{\"name\": \"Rama Saed\",", "  \"age\": 21, \"GPA\": 3.0,", "  \"job\": null}'"], size=11))
    # JSON file
    p.append(box(500, 250, 235, 120, GREEN_FILL, GREEN_LINE))
    p.append(text(617, 274, "JSON file", size=14, fill=GREEN_LINE, weight="600"))
    p.append(text(617, 292, "(text on disk)", size=11.5, fill=MUTED))
    p.append(text(617, 326, "rama_data.json", size=13, fill=INK, family=MONO))
    p.append(text(617, 348, "the same text, saved", size=11, fill=MUTED))
    # arrows: object <-> string
    p.append(arrow(262, 158, 496, 82))
    p.append(text(362, 104, "json.dumps(obj)", size=12.5, fill=NAVY, family=MONO, weight="600"))
    p.append(arrow(496, 118, 262, 190, color=RES_LINE))
    p.append(text(404, 176, "json.loads(text)", size=12.5, fill=RES_LINE, family=MONO, weight="600"))
    # arrows: object <-> file
    p.append(arrow(262, 232, 496, 296))
    p.append(text(404, 250, "json.dump(obj, f)", size=12.5, fill=NAVY, family=MONO, weight="600"))
    p.append(arrow(496, 330, 262, 262, color=GREEN_LINE))
    p.append(text(362, 322, "json.load(f)", size=12.5, fill=GREEN_LINE, family=MONO, weight="600"))
    # labels
    p.append(text(145, 104, "serialise  →", size=12.5, fill=NAVY, weight="600"))
    p.append(text(145, 310, "←  deserialise (parse)", size=12.5, fill=INK, weight="600"))
    p.append(text(W / 2, H - 12, 'The "s" stands for string: dumps / loads work with a string; dump / load work with an '
                  "open file.", size=12.5, fill=NAVY))
    p.append("</svg>")
    (OUT / "json-functions.svg").write_text("".join(p), encoding="utf-8")


def orient_figure():
    W, H = 760, 400
    p = [svg_open(W, H, "The orient options of to_json",
                  "A table with the columns name, age and gpa and two rows, Ahmad and Sara. With orient records the "
                  "JSON is a list with one object per row. With orient columns, the default, it is one object per "
                  "column, keyed by the row labels. With orient index it is one object per row label.")]
    p.append(text(100, 30, "the DataFrame", size=13.5, fill=NAVY, weight="600"))
    st = {(None, 0): "head", (0, None): "real", (1, None): "res"}
    p.append(table(20, 44, ["", "name", "age", "gpa"], [["0", "Ahmad", "20", "3.5"], ["1", "Sara", "22", "3.8"]],
                   [28, 62, 40, 40], rh=28, styles=st))
    p.append(text(20, 150, "row labels 0 and 1", size=11, fill=MUTED, anchor="start"))
    p.append(text(20, 166, "are the index", size=11, fill=MUTED, anchor="start"))

    def panel(y, title, note, lines, h):
        out = [box(215, y, 525, h, GREY_FILL, GREY_LINE, rx=8),
               text(229, y + 20, title, size=12.5, fill=NAVY, anchor="start", family=MONO, weight="600"),
               text(726, y + 20, note, size=11.5, fill=MUTED, anchor="end")]
        out.append(code_lines(229, y + 42, lines, size=11.5))
        return "".join(out)

    p.append(panel(20, 'orient="records"', "one object per ROW (row labels dropped)",
                   ['[{"name":"Ahmad","age":20,"gpa":3.5},', ' {"name":"Sara","age":22,"gpa":3.8}]'], 82))
    p.append(panel(116, 'orient="columns"  (the default)', "one object per COLUMN, keyed by row label",
                   ['{"name":{"0":"Ahmad","1":"Sara"},', ' "age":{"0":20,"1":22},', ' "gpa":{"0":3.5,"1":3.8}}'], 98))
    p.append(panel(228, 'orient="index"', "one object per ROW LABEL",
                   ['{"0":{"name":"Ahmad","age":20,"gpa":3.5},', ' "1":{"name":"Sara","age":22,"gpa":3.8}}'], 82))
    p.append(text(W / 2, 346, "The same six values every time; only the nesting changes.", size=12.5, fill=INK))
    p.append(text(W / 2, 368, 'Web APIs and JavaScript expect "records": a list of row objects.', size=12.5, fill=NAVY))
    p.append(text(W / 2, 388, 'In "columns" and "index" the row labels become keys, and JSON keys are always strings: '
                  '"0", "1".', size=11.5, fill=MUTED))
    p.append("</svg>")
    (OUT / "json-orient.svg").write_text("".join(p), encoding="utf-8")


def normalize_figure():
    W, H = 760, 430
    p = [svg_open(W, H, "Flattening nested JSON with json_normalize",
                  "Two nested records, Rama and Zaid, each with an address object and a list of courses. "
                  "json_normalize of the data gives one row per record, with the address fields as columns "
                  "address.city and address.country. With record_path courses and meta name it gives one row per "
                  "course, three rows, with the student's name repeated.")]
    p.append(text(125, 28, "nested data (a list of dicts)", size=13.5, fill=NAVY, weight="600"))
    p.append(box(15, 40, 225, 250, GREY_FILL, GREY_LINE, rx=8))
    lines = ['[{"name": "Rama",', '  "address": {', '     "city": "Amman",', '     "country": "Jordan"},',
             '  "courses": [', '     {"code":"CS101","grade":"A"},', '     {"code":"AI201","grade":"B+"}]},',
             ' {"name": "Zaid",', '  "address": {', '     "city": "Irbid",', '     "country": "Jordan"},',
             '  "courses": [', '     {"code":"DS301","grade":"A-"}]}]']
    p.append(code_lines(24, 60, lines, size=10.3, gap=17.5))
    # top: flatten objects
    p.append(arrow(246, 100, 296, 100))
    p.append(text(300, 34, "pd.json_normalize(data)", size=12.5, fill=NAVY, anchor="start", family=MONO, weight="600"))
    p.append(text(300, 52, "nested objects become columns; one row per record", size=11.5, fill=MUTED, anchor="start"))
    st = {(None, 2): "green", (None, 3): "green"}
    p.append(table(300, 64, ["name", "courses", "address.city", "address.country"],
                   [["Rama", "[{…}, {…}]", "Amman", "Jordan"], ["Zaid", "[{…}]", "Irbid", "Jordan"]],
                   [60, 100, 130, 150], rh=27, styles=st))
    p.append(text(300, 166, "the list of courses stays packed inside one cell", size=11, fill=MUTED, anchor="start"))
    # bottom: record_path
    p.append(arrow(246, 250, 296, 250))
    p.append(text(300, 204, "pd.json_normalize(data, record_path='courses', meta=['name'])", size=12.5, fill=NAVY,
                  anchor="start", family=MONO, weight="600"))
    p.append(text(300, 222, "one row per item of the list; meta repeats fields of the parent", size=11.5, fill=MUTED,
                  anchor="start"))
    st2 = {(None, 0): "res", (None, 1): "res", (None, 2): "real"}
    p.append(table(300, 234, ["code", "grade", "name"],
                   [["CS101", "A", "Rama"], ["AI201", "B+", "Rama"], ["DS301", "A-", "Zaid"]],
                   [90, 80, 90], rh=27, styles=st2))
    p.append(text(575, 268, "record_path: which list", size=11.5, fill=RES_LINE, anchor="start"))
    p.append(text(575, 285, "to open into rows", size=11.5, fill=RES_LINE, anchor="start"))
    p.append(text(575, 312, "meta: parent fields to", size=11.5, fill=NAVY, anchor="start"))
    p.append(text(575, 329, "copy onto each row", size=11.5, fill=NAVY, anchor="start"))
    p.append(text(W / 2, 384, "2 records in, 2 rows out (top); 3 courses in, 3 rows out (bottom).", size=12.5, fill=INK))
    p.append(text(W / 2, 406, "sep='_' would name the columns address_city and address_country.", size=12, fill=MUTED))
    p.append("</svg>")
    (OUT / "json-normalize.svg").write_text("".join(p), encoding="utf-8")


if __name__ == "__main__":
    functions_figure()
    orient_figure()
    normalize_figure()
    print("wrote json-functions.svg, json-orient.svg, json-normalize.svg")
