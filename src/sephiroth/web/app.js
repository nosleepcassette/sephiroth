// Sefirot: a feed of stories you can fall into.
//   The feed mixes stories, cards, small questions and "why" posts, unseen ones first.
//   Any link opens a page. Every page says what it's joined to, and why.
//   The strip along the top is the dive: how you got from there to here.
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var feed = $("feed"), page = $("page"), trail = $("trail"), find = $("find");
  var P, near = {}, says, dive = [], feedAt = 0, queue = [];

  // ── small things ──
  function keep(key, value) {              // remembered on this device, if it lets us
    try {
      if (value === undefined) return JSON.parse(localStorage.getItem("sefirot." + key));
      localStorage.setItem("sefirot." + key, JSON.stringify(value));
    } catch (e) { return null; }
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function kind(k) { return Object.keys(P).filter(function (id) { return P[id].kind === k; }); }
  function link(id, text) {
    var a = el("a", "", text || P[id].title);
    a.href = "#" + id;
    return a;
  }
  // [[page]], [[page|words]] and *slanted* turn into real elements. Nothing is ever put in as raw HTML.
  function prose(into, text, cls) {
    text.split("\n\n").forEach(function (para) {
      var p = el("p", cls);
      para.split(/(\[\[[^\]]+\]\]|\*[^*]+\*)/).forEach(function (bit) {
        var m = /^\[\[([^\]|]+)(?:\|([^\]]+))?\]\]$/.exec(bit);
        if (m) p.appendChild(link(m[1], m[2]));
        else if (/^\*[^*]+\*$/.test(bit)) p.appendChild(el("em", "", bit.slice(1, -1)));
        else p.appendChild(document.createTextNode(bit));
      });
      into.appendChild(p);
    });
  }
  function door(id, words) {
    var b = el("button", "door", words || P[id].title);
    b.type = "button";
    b.onclick = function () { location.hash = id; };
    return b;
  }
  function glyph(p) {                      // the big Hebrew letter or word on its page
    var m = /[\u05d0-\u05ea]+/.exec((p.facts || []).concat(p.kind === "word" ? [p.body] : []).join(" "));
    if (!m) return null;
    var g = el("p", "glyph", m[0]);
    g.lang = "he"; g.dir = "rtl"; g.style.textAlign = "left";
    return g;
  }

  // ── what a post can be ──
  function story(id) {
    var p = P[id], a = el("article");
    a.appendChild(el("h2", "", p.title));
    a.appendChild(el("p", "hook", p.hook));
    prose(a, p.body);
    a.appendChild(el("p", "dim", "How true is it? " + p.sure));
    a.appendChild(door(p.next));
    return a;
  }
  function thing(id) {
    var p = P[id], a = el("article"), g = glyph(p);
    if (g) a.appendChild(g);
    var h = el("h2"); h.appendChild(link(id)); a.appendChild(h);
    if (p.picture) a.appendChild(el("p", "scene", p.picture));
    prose(a, p.body);
    var ways = near[id].filter(function (l) { return !dull(l); });     // and one way out of here
    if (ways.length) {
      var l = pick(ways), other = l[0] === id ? l[1] : l[0], out = el("p", "dim");
      out.appendChild(link(other));
      out.appendChild(document.createTextNode(". " + l[3]));
      a.appendChild(out);
    }
    return a;
  }
  function dull(l) { return l[1] === "pamela-colman-smith" || l[1] === "decans"; }   // true of every card
  function whyPost() {                     // "Why does X go with Y?" and you have a think first
    var l = pick(LINKS.filter(function (l) { return l[2] !== "story" && !dull(l); }));
    var a = el("article"), h = el("h2", "", "What's "), b = el("button", "door", "Go on, why?");
    h.appendChild(link(l[0])); h.appendChild(document.createTextNode(" got to do with "));
    h.appendChild(link(l[1])); h.appendChild(document.createTextNode("?"));
    b.type = "button";
    b.onclick = function () { b.replaceWith(el("p", "", l[3]), el("p", "dim", "Says who? " + says[l[2]])); };
    a.appendChild(h); a.appendChild(b);
    return a;
  }
  function quiz() {                        // one easy question, about the ten or the letters
    var ten = Math.random() < .6, id = pick(kind(ten ? "sephirah" : "letter")), p = P[id];
    var a = el("article"), g = glyph(p), row = el("div", "choices"), said = el("p"), first = true;
    if (g && !ten) a.appendChild(g);
    a.appendChild(el("h2", "", ten ? "Which one is number " + /\d+/.exec(p.facts[0])[0] + "?" : "Which letter is this?"));
    said.setAttribute("role", "status");
    var others = shuffle(kind(p.kind).filter(function (x) { return x !== id; })).slice(0, 2);
    shuffle(others.concat(id)).forEach(function (x) {
      var b = el("button", "", P[x].title);
      b.type = "button";
      b.onclick = function () {
        var ok = x === id;
        b.className = ok ? "yes" : "no";
        said.textContent = ok ? (first ? "Yes. " : "That's the one. ") : "No, that's something else. ";
        if (ok) { said.appendChild(link(id, "Read about it")); Array.prototype.forEach.call(row.children, function (c) { c.disabled = true; }); }
        else { b.disabled = true; first = false; }
      };
      row.appendChild(b);
    });
    a.appendChild(row); a.appendChild(said);
    return a;
  }

  // ── the feed ──
  function refill() {
    var seen = keep("seen") || {}, id = "the-pope-dies", stories = [];
    do { stories.push(id); id = P[id].next; } while (id !== "the-pope-dies" && stories.length < 500);
    kind("story").forEach(function (s) { if (stories.indexOf(s) < 0) stories.push(s); });
    var fresh = stories.filter(function (s) { return !seen[s]; });
    stories = fresh.length ? fresh : shuffle(stories);
    var least = function (a, b) { return (seen[a] || 0) - (seen[b] || 0); };
    var things = shuffle(["card", "person", "idea", "word", "letter", "sephirah", "book", "planet", "sign", "place"]
      .reduce(function (all, k) { return all.concat(kind(k)); }, [])).sort(least);
    stories.forEach(function (s, i) {
      queue.push([story, s], [thing, things[(2 * i) % things.length]], [i % 2 ? quiz : whyPost], [thing, things[(2 * i + 1) % things.length]]);
    });
  }
  function more() {
    for (var i = 0; i < 4; i++) {
      if (!queue.length) refill();
      var next = queue.shift(), post = next[0](next[1]);
      if (next[1]) { post.dataset.id = next[1]; watch.observe(post); }
      feed.appendChild(post);
    }
  }
  // A post counts as seen once its end has been on screen.
  var watch = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.boundingClientRect.height && e.boundingClientRect.bottom <= innerHeight + 40) {
        var seen = keep("seen") || {}, id = e.target.dataset.id;
        seen[id] = (seen[id] || 0) + 1;
        keep("seen", seen); watch.unobserve(e.target);
      }
    });
  }, { threshold: [0, .25, .5, .75, 1] });

  // ── a page ──
  function show(id) {
    var p = P[id], a = el("article"), g = glyph(p);
    page.textContent = "";
    if (g) a.appendChild(g);
    a.appendChild(el("h1", "", p.title));
    if (p.hook) a.appendChild(el("p", "hook", p.hook));
    if (p.picture) a.appendChild(el("p", "scene", p.picture));
    prose(a, p.body);
    (p.facts || []).forEach(function (f) { a.appendChild(el("p", "dim", f)); });
    if (p.sure) a.appendChild(el("p", "dim", "How true is it? " + p.sure));
    if (p.next) a.appendChild(door(p.next));

    var stories = near[id].filter(function (l) { return l[2] === "story" && l[1] === id; });
    if (stories.length) {
      a.appendChild(el("h2", "small", "It's in these stories"));
      stories.forEach(function (l) { a.appendChild(door(l[0])); });
    }
    // Things joined for the same reason share one line, so four fives don't say it four times.
    var groups = {}, order = [];
    near[id].forEach(function (l) {
      if (l[2] === "story") return;
      if (!groups[l[3]]) { groups[l[3]] = { says: l[2], ids: [] }; order.push(l[3]); }
      var other = l[0] === id ? l[1] : l[0];
      if (groups[l[3]].ids.indexOf(other) < 0) groups[l[3]].ids.push(other);
    });
    if (order.length) {
      a.appendChild(el("h2", "small", "Joined to, and why"));
      var dl = el("dl", "whys");
      order.forEach(function (why) {
        var dt = el("dt");
        groups[why].ids.forEach(function (o, i) { if (i) dt.appendChild(document.createTextNode(", ")); dt.appendChild(link(o)); });
        var dd = el("dd", "", why + " ");
        dd.appendChild(el("span", "dim", "(" + groups[why].says + ")"));
        dl.appendChild(dt); dl.appendChild(dd);
      });
      a.appendChild(dl);
    }
    page.appendChild(a);
  }
  function drawTrail() {
    trail.textContent = "";
    dive.forEach(function (id) {
      var b = el("button", "", P[id].title);
      b.type = "button";
      b.onclick = function () { location.hash = id; };
      trail.appendChild(b);
    });
    trail.hidden = dive.length < 2;
    trail.scrollLeft = 1e6;
  }
  function go() {
    var id = decodeURIComponent(location.hash.slice(1)), open = !!P[id];
    if (open) {
      if (page.hidden) feedAt = scrollY;
      var at = dive.indexOf(id);
      if (at >= 0) dive.length = at + 1; else dive.push(id);   // going back shortens the dive
      show(id); drawTrail();
    } else { dive = []; trail.hidden = true; if (!feed.children.length) more(); }
    page.hidden = !open; feed.hidden = open;
    document.title = open ? P[id].title : "Sefirot";
    find.value = "";
    scrollTo(0, open ? 0 : feedAt);
  }

  // ── looking things up ──
  function results(words) {
    var a = el("article"), want = words.toLowerCase().trim(), hits = [];
    Object.keys(P).forEach(function (id) {
      var p = P[id], name = p.title.toLowerCase(), at = name.indexOf(want);
      var score = at === 0 ? 0 : at > 0 ? 1 : (p.also || []).join(" ").toLowerCase().indexOf(want) >= 0 ? 2 : p.body.toLowerCase().indexOf(want) >= 0 ? 3 : 9;
      if (score < 9) hits.push([score, id]);
    });
    hits.sort(function (x, y) { return x[0] - y[0]; });
    if (!hits.length) a.appendChild(el("p", "", "Nothing by that name yet."));
    hits.slice(0, 30).forEach(function (h) {
      var b = door(h[1]);
      b.onclick = function () { if (location.hash === "#" + h[1]) go(); else location.hash = h[1]; };
      a.appendChild(b);
    });
    if (page.hidden) feedAt = scrollY;
    page.textContent = ""; page.appendChild(a);
    page.hidden = false; feed.hidden = true; scrollTo(0, 0);
  }

  // ── start ──
  var LINKS, colors = ["amber", "green", "trans", "lesbian"];
  function paint(c) { document.documentElement.dataset.color = c; }
  paint(keep("color") || "amber");
  $("color").onclick = function () {
    var c = colors[(colors.indexOf(document.documentElement.dataset.color) + 1) % colors.length];
    paint(c); keep("color", c);
  };
  $("home").onclick = function () { if (location.hash) location.hash = ""; else { go(); scrollTo(0, 0); } };
  find.oninput = function () { if (find.value.trim()) results(find.value); else go(); };
  addEventListener("hashchange", go);
  addEventListener("scroll", function () {
    if (!feed.hidden && innerHeight + scrollY > document.documentElement.scrollHeight - 1800) more();
  }, { passive: true });
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  fetch("data.json").then(function (r) { return r.json(); }).then(function (d) {
    P = d.pages; LINKS = d.links; says = d.says;
    Object.keys(P).forEach(function (id) { near[id] = []; });
    LINKS.forEach(function (l) { near[l[0]].push(l); near[l[1]].push(l); });
    go();
  }).catch(function (e) { feed.appendChild(el("p", "", "It didn't load. Pull down to try again.")); throw e; });
  if ("serviceWorker" in navigator && isSecureContext) navigator.serviceWorker.register("sw.js");
})();
