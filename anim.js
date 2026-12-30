/* Step-through animations inside lessons: <div class="anim" data-anim="name"></div> */
(() => {
  "use strict";

  const box = (id, label) => `<span class="an-box" data-k="${id}">${label}</span>`;
  const arrow = '<span class="an-arrow">→</span>';

  const ANIMS = {
    pipeline: {
      title: "From a page to a table",
      stage: [box("id", "Choose URL"), box("req", "GET request"), box("res", "Response"), box("dom", "DOM tree"), box("data", "Data")].join(arrow),
      steps: [
        [["id"], "Choose the page and find the tags that hold the data."],
        [["req"], "requests.get(url, timeout=5) asks the server for the page."],
        [["res"], "The server replies: status 200, headers and HTML text."],
        [["dom"], "PyQuery(r.text) turns the text into a tree of elements."],
        [["data"], 'doc(".price").text() picks the values, ready for a DataFrame.'],
      ],
    },
    crawl: {
      title: "A crawler at work (simplified)",
      stage: [box("home", "/"), box("books", "/books"), box("about", "/about"), box("p2", "/books?page=2"), box("miss", "/missing")].join(" "),
      steps: [
        [["home"], "Start: the queue holds only the home page."],
        [["books", "about"], "Visit /. Its links /books and /about join the queue."],
        [["p2"], "Visit /books. The Next link adds page 2."],
        [["miss"], "Visit /about. It links to /missing, which joins the queue."],
        [["miss"], "/missing answers 404, so there are no links to follow."],
        [["home"], "A link back to / is ignored: it is already in the seen set."],
      ],
    },
    url: {
      title: "What the server receives",
      stage: [box("s", "https://"), box("h", "shop.test"), box("p", "/books"), box("q", "?q=data&amp;page=1"), box("f", "#results")].join(""),
      steps: [
        [["s"], "Scheme: how to connect. HTTPS is encrypted."],
        [["h"], "Host: which server to contact."],
        [["p"], "Path: which resource you want."],
        [["q"], "Query: options. The server reads them."],
        [["f"], "Fragment: never sent. The browser uses it to scroll."],
      ],
    },
    selector: {
      title: "What a selector picks",
      stage: `<pre class="an-tree">${box("d1", "div.book")}
  ├ ${box("h1", 'h2 "Clean Code"')}
  └ ${box("p1", 'span.price "30"')}
${box("d2", "div.book")}
  ├ ${box("h2", 'h2 "Python Basics"')}
  └ ${box("p2", 'span.price "20"')}</pre>`,
      steps: [
        [[], "The page as a tree: two books, each with a title and a price."],
        [["d1", "d2"], '".book" picks both containers.'],
        [["h1", "h2"], '"h2" picks both titles.'],
        [["p1", "p2"], '".price" picks both prices.'],
        [["h1"], '".book:first h2" picks the title of the first book only.'],
      ],
    },
  };

  function build(host) {
    const a = ANIMS[host.dataset.anim];
    if (!a || host.dataset.ready) return;
    host.dataset.ready = "1";
    host.innerHTML = `<div class="an-head">${a.title}</div><div class="an-stage">${a.stage}</div>
      <p class="an-caption" aria-live="polite"></p>
      <div class="an-bar"><button type="button" class="an-back">‹ Back</button>
      <button type="button" class="an-play">▶ Play</button>
      <button type="button" class="an-next">Step ›</button><span class="an-count"></span></div>`;
    let i = 0, timer = null;
    const play = host.querySelector(".an-play");
    const show = () => {
      const [on, caption] = a.steps[i];
      host.querySelectorAll(".an-box").forEach((b) => b.classList.toggle("on", on.includes(b.dataset.k)));
      host.querySelector(".an-caption").textContent = caption;
      host.querySelector(".an-count").textContent = `${i + 1} / ${a.steps.length}`;
    };
    const stop = () => { clearInterval(timer); timer = null; play.textContent = "▶ Play"; };
    const go = (d) => { i = (i + d + a.steps.length) % a.steps.length; show(); };
    host.querySelector(".an-back").onclick = () => { stop(); go(-1); };
    host.querySelector(".an-next").onclick = () => { stop(); go(1); };
    play.onclick = () => {
      if (timer) return stop();
      play.textContent = "❚❚ Pause";
      if (i === a.steps.length - 1) { i = 0; show(); }
      timer = setInterval(() => {
        if (!host.isConnected || i === a.steps.length - 1) return stop();
        go(1);
      }, 2200);
    };
    show();
  }

  window.PDSAnim = { init: (root) => root.querySelectorAll(".anim[data-anim]").forEach(build) };
})();
