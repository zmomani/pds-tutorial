// Prints, as JSON, the Colab snippets the site finds in each Markdown file given on the
// command line: number, heading, code, URL, and the code text the Markdown renderer shows.
// Used by tests/run_colab.py to check that colab.js and tools/build_colab.py agree.
"use strict";
const fs = require("fs");
const path = require("path");
const root = path.resolve(__dirname, "..");
const C = require(path.join(root, "colab.js"));
const { marked } = require(path.join(root, "vendor", "marked.min.js"));

const result = {};
for (const file of process.argv.slice(2)) {
  const md = fs.readFileSync(file, "utf8");
  const rendered = {};
  const renderer = new marked.Renderer();
  renderer.code = function (codeObj, infoString) {
    const text = typeof codeObj === "object" ? codeObj.text : codeObj;
    const info = typeof codeObj === "object" ? (codeObj.lang || "") : (infoString || "");
    const n = C.number(info);
    if (n) rendered[n] = text;
    return "";
  };
  marked.parse(C.tag(md), { renderer, gfm: true, breaks: false });
  const id = path.basename(file, ".md");
  result[file] = C.scan(md).map((b) => ({
    n: b.n, info: b.info, starter: C.isStarter(b.info), heading: b.heading, code: b.code, url: C.colabUrl(id, b.n),
    rendered: Object.prototype.hasOwnProperty.call(rendered, b.n) ? rendered[b.n] : null,
  }));
}
process.stdout.write(JSON.stringify(result));
