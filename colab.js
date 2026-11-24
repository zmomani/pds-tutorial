/* Colab snippets: finding them in lesson Markdown and building their links.
 *
 * A fenced block whose info string starts with "python" and contains the word "colab"
 * (```python colab) is a Colab snippet. Snippets are numbered 1, 2, 3, ... in document
 * order. tools/build_colab.py implements the same scan in Python and writes
 * colab/<lesson-id>/<nn>.ipynb for snippet n; tests/run_colab.py checks that both
 * scans agree. Keep the two in step when changing either.
 *
 * Works in the browser (window.PDSColab) and in Node (module.exports), for the tests.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.PDSColab = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const REPO = "zmomani/pds-tutorial";
  const BRANCH = "main";
  const SITE = "https://zmomani.github.io/pds-tutorial/";

  const OPEN = /^( {0,3})(`{3,}|~{3,})(.*)$/;
  const CLOSE = /^ {0,3}(`{3,}|~{3,})[ \t]*$/;
  const HEADING = /^ {0,3}(#{1,6})(?:[ \t]+(.*))?$/;

  function isColabInfo(info) {
    const words = info.trim().split(/\s+/);
    return words[0] === "python" && words.indexOf("colab") > 0;
  }

  function stripIndent(line, n) {
    let i = 0;
    while (i < n && line[i] === " ") i++;
    return line.slice(i);
  }

  /** Every Colab snippet of a lesson, in document order:
   *  [{n, line, info, heading, code}], where line is the 0-based line of the opening fence,
   *  info its info string (trimmed) and heading the text of the nearest heading above it
   *  ("" if none). */
  function scan(md) {
    const lines = md.replace(/\r\n?/g, "\n").split("\n");
    const blocks = [];
    let fence = null;        // {ch, len, indent, block, body}
    let heading = "";
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      if (fence) {
        const c = line.match(CLOSE);
        if (c && c[1][0] === fence.ch && c[1].length >= fence.len) {
          if (fence.block) { fence.block.code = fence.body.join("\n"); blocks.push(fence.block); }
          fence = null;
        } else if (fence.block) {
          fence.body.push(stripIndent(line, fence.indent));
        }
        continue;
      }
      const o = line.match(OPEN);
      if (o && !(o[2][0] === "`" && o[3].indexOf("`") >= 0)) {
        const block = isColabInfo(o[3]) ? { n: blocks.length + 1, line: i, info: o[3].trim(), heading, code: "" } : null;
        fence = { ch: o[2][0], len: o[2].length, indent: o[1].length, block, body: [] };
        continue;
      }
      const h = line.match(HEADING);
      if (h) heading = (h[2] || "").replace(/[ \t]+#+[ \t]*$/, "").trim();
    }
    if (fence && fence.block) { fence.block.code = fence.body.join("\n"); blocks.push(fence.block); }
    return blocks;
  }

  /** The Markdown with " pds-colab=<n>" added to the info string of every Colab snippet,
   *  so that the renderer knows each block's number whatever order it renders them in. */
  function tag(md) {
    const lines = md.replace(/\r\n?/g, "\n").split("\n");
    for (const b of scan(md)) lines[b.line] += " pds-colab=" + b.n;
    return lines.join("\n");
  }

  /** Exercise snippets ("```python colab starter id=name") are meant to fail their checks
   *  until the student completes them. */
  const isStarter = (info) => /(^|\s)starter(\s|$)/.test(info || "");
  const number = (info) => { const m = /\bpds-colab=(\d+)\b/.exec(info || ""); return m ? Number(m[1]) : 0; };
  const nn = (n) => String(n).padStart(2, "0");
  const notebookPath = (lessonId, n) => `colab/${lessonId}/${nn(n)}.ipynb`;
  const colabUrl = (lessonId, n) =>
    `https://colab.research.google.com/github/${REPO}/blob/${BRANCH}/${notebookPath(lessonId, n)}`;
  const lessonUrl = (lessonId) => `${SITE}#/lesson/${lessonId}`;

  return { REPO, BRANCH, SITE, isColabInfo, isStarter, scan, tag, number, nn, notebookPath, colabUrl, lessonUrl };
});
