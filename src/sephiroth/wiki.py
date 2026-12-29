"""The wiki: every card, letter, planet, vessel and mystic, joined up.

Two kinds of link, and both are plain:
  1. [[page]] anywhere in a page's text, same as Wikipedia.
  2. A link with a reason. These live under "## Why" in a page, one per line:
         - [[mars]] (golden dawn): Because ...
     The word in brackets says who decided it. SAYS below lists them.
  Links that follow a rule (all 40 number cards, all 22 letters, ...) aren't
  typed out. rule_links() makes them, so a rule is written once.

A reason written on one page shows up on both pages it joins.
Pages are the .md files in data/wiki/. Edit them in anything.
"""

from __future__ import annotations

import hashlib
import heapq
import json
import re
import shutil
from dataclasses import dataclass, field
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .tree import DATA_DIR, PATHS, SEPHIROTH

PAGES_DIR = DATA_DIR / "wiki"
WEB_DIR = Path(__file__).parent / "web"
SITE_DIR = Path.home() / ".local" / "share" / "sephiroth" / "wiki"

# Who gets the credit, or the blame, for a link.
SAYS = {
    "hebrew": "It's in the language. Anybody can check it.",
    "jewish": "It's in the Jewish books.",
    "stars": "Old astrology, much older than the cards.",
    "golden dawn": "The Golden Dawn decided it, in London around 1888.",
    "history": "It happened.",
    "kit and az": "We made it up because it's good.",
    "story": "They're in the same story.",
}

RANKS = ("ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
SUITS = {  # suit: element, world, letter of the Name
    "wands": ("fire", "atziluth", "yod"), "cups": ("water", "briah", "he"),
    "swords": ("air", "yetzirah", "vav"), "pentacles": ("earth", "assiah", "he"),
}
SIGNS = ("aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio",
         "sagittarius", "capricorn", "aquarius", "pisces")
SIGN_STARTS = ("March 21", "April 20", "May 21", "June 21", "July 23", "August 23", "September 23",
               "October 23", "November 22", "December 22", "January 20", "February 19")
SIGN_ELEMENT = ("fire", "earth", "air", "water")                    # repeats round the zodiac
SIGN_SUIT = ("wands", "pentacles", "swords", "cups")
RULER = ("mars", "venus", "mercury", "moon", "sun", "mercury", "venus", "mars", "jupiter", "saturn", "saturn", "jupiter")
SLOWEST_FIRST = ("saturn", "jupiter", "mars", "sun", "venus", "mercury", "moon")
# What the Golden Dawn called each number card, Two to Ten.
TITLES = {
    "wands": "Dominion, Established Strength, Perfected Work, Strife, Victory, Valour, Swiftness, Great Strength, Oppression",
    "cups": "Love, Abundance, Blended Pleasure, Loss in Pleasure, Pleasure, Illusionary Success, Abandoned Success, Material Happiness, Perfected Success",
    "swords": "Peace Restored, Sorrow, Rest from Strife, Defeat, Earned Success, Unstable Effort, Shortened Force, Despair and Cruelty, Ruin",
    "pentacles": "Harmonious Change, Material Works, Material Power, Material Trouble, Material Success, Success Unfulfilled, Prudence, Material Gain, Wealth",
}


@dataclass
class Page:
    id: str
    title: str
    kind: str
    body: str
    also: list[str] = field(default_factory=list)
    picture: str = ""
    facts: list[str] = field(default_factory=list)
    hook: str = ""      # stories only: the line that gets you in
    sure: str = ""      # stories only: how true it is
    next: str = ""      # stories only: the story its last line opens onto


@dataclass(frozen=True)
class Link:
    a: str
    b: str
    says: str
    why: str

    def other(self, me: str) -> str:
        return self.b if me == self.a else self.a


LINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
WHY_LINE = re.compile(r"^- \[\[([^\]]+)\]\] \(([^)]+)\): (.+)$")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ── reading the pages ──────────────────────────────────────────────────


def read_page(path: Path) -> tuple[Page, list[Link]]:
    _, head, rest = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    body, _, whys = rest.partition("\n## Why\n")
    links = []
    for line in filter(None, map(str.strip, whys.splitlines())):
        m = WHY_LINE.match(line)
        if not m:
            raise ValueError(f"{path.name}: can't read this line under Why: {line}")
        links.append(Link(meta["id"], *m.groups()))
    if meta["kind"] == "story":     # a story is joined to everything it mentions
        links += [Link(meta["id"], t, "story", meta["hook"]) for t in dict.fromkeys(m[0] for m in LINK.findall(body))]
    also = [x.strip() for x in meta.get("also", "").split(",") if x.strip()]
    return Page(meta["id"], meta["title"], meta["kind"], body.strip(), also, hook=meta.get("hook", ""),
                sure=meta.get("sure", ""), next=meta.get("next", "")), links


# ── the links that follow a rule ───────────────────────────────────────


def decan(suit: str, number: int) -> tuple[int, str, int]:
    """(sign index, planet, which third of the sign) for a Two-to-Ten card."""
    third = (number - 2) % 3
    group = (number - 2) // 3                    # 2-4 start a season, 5-7 middle, 8-10 end
    sign = next(i for i in range(group, 12, 3) if SIGN_SUIT[i % 4] == suit)
    # Mars opens the year at Aries, then the planets take turns, slowest to fastest.
    return sign, SLOWEST_FIRST[(sign * 3 + third + 2) % 7], third


def rule_links() -> list[Link]:
    out: list[Link] = []
    seph = {s.number: s.name.lower() for s in SEPHIROTH}
    add = lambda a, b, says, why: out.append(Link(a, b, says, why))

    for suit, (element, world, letter) in SUITS.items():
        add(suit, element, "golden dawn", f"Each suit got one of the four elements. {suit.title()} got {element}.")
        place = {"fire": "first", "water": "second", "air": "third", "earth": "fourth"}[element]
        add(suit, world, "golden dawn", f"Four suits and four worlds, matched in order. {suit.title()} is the {place} suit, so it gets the {place} world.")
        add(world, "name", "jewish", f"The Name has four letters and there are four worlds. {world.title()} goes with the {place} letter, {letter}.")
        for n, rank in enumerate(RANKS, 1):
            card = f"{rank}-of-{suit}"
            add(card, seph[n], "golden dawn", f"It's {'an' if rank in ('ace', 'eight') else 'a'} {rank}. There are ten number cards and ten sephiroth, and {seph[n].title()} is number {n}.")
            add(card, suit, "golden dawn", f"It's a {suit} card, so it happens in {element}.")
            add(card, "pamela-colman-smith", "history", "She drew the picture, in 1909.")
            if n > 1:
                sign, planet, third = decan(suit, n)
                part = ("first", "second", "third")[third]
                add(card, SIGNS[sign], "golden dawn", f"It owns the {part} ten days of {SIGNS[sign].title()}, a {element} sign, because {suit} are {element}.")
                add(card, planet, "golden dawn", f"The planets take turns ruling ten days each, slowest to fastest, and {planet.title()}'s turn lands here.")
                add(card, "decans", "golden dawn", "It's one of the 36 cards that got ten days of the year.")

    for i, sign in enumerate(SIGNS):
        add(sign, SIGN_ELEMENT[i % 4], "stars", f"The elements go round the zodiac in turn: fire, earth, air, water. {sign.title()} is {SIGN_ELEMENT[i % 4]}.")
        add(sign, RULER[i], "stars", f"{RULER[i].title()} rules {sign.title()}. It's at home there.")

    for i, planet in enumerate(SLOWEST_FIRST):
        add(planet, seph[i + 3], "golden dawn", f"Line the planets up slowest to fastest and lay them down the tree from Binah. {planet.title()} is number {i + 1}, so it lands on {seph[i + 3].title()}.")

    for p in PATHS:
        card, letter = slug(p.card), p.letter_name.lower()
        why = f"The Golden Dawn put the zero card first and matched the majors to the alphabet in order. {p.card} gets {p.letter_name}."
        if card in ("strength", "justice"):
            why += " They swapped Strength and Justice so the lion got Leo and the scales got Libra."
        add(card, letter, "golden dawn", why)
        for end in p.connects:
            add(card, seph[end], "golden dawn", f"The 22 majors are the roads between the ten. This one runs from {p.from_name} to {p.to_name}.")
        star = p.astrology.split("/")[0].lower()
        kind = "one of the three mother letters, which are elements" if star in ("fire", "water", "air") else \
               "one of the seven double letters, which are planets" if star in SLOWEST_FIRST else \
               "one of the twelve simple letters, which are signs"
        add(letter, star, "golden dawn", f"The Sefer Yetzirah sorts the letters 3, 7 and 12. {p.letter_name} is {kind}, and the Golden Dawn gave it {star.title()}.")
        add(card, star, "golden dawn", f"The card takes whatever its letter has. {p.letter_name} has {star.title()}.")
        add(card, "pamela-colman-smith", "history", "She drew the picture, in 1909.")
    return out


# ── the whole thing, loaded ────────────────────────────────────────────


class Wiki:
    def __init__(self, pages_dir: Path = PAGES_DIR):
        self.pages: dict[str, Page] = {}
        self.links: list[Link] = []
        for path in sorted(pages_dir.glob("*.md")):
            page, links = read_page(path)
            self.pages[page.id] = page
            self.links += links
        self.links += rule_links()
        for page in self.pages.values():
            page.body = LINK.sub(self._in_a_sentence, page.body)
        self._add_facts()
        self.near: dict[str, list[Link]] = {i: [] for i in self.pages}
        for link in self.links:
            for end in (link.a, link.b):
                self.near.setdefault(end, []).append(link)

    def _in_a_sentence(self, m: re.Match) -> str:
        """Give [[zohar]] its words, so it reads "the Zohar" and never "of The Zohar"."""
        if m[2] or m[1] not in self.pages:
            return m[0]
        words, before = self.pages[m[1]].title, m.string[:m.start()]
        if words.startswith("The "):
            if re.search(r"\bthe $", before, re.I):
                words = words[4:]
            elif before and not re.search(r"([.!?:]\s|\n)$", before):
                words = "the" + words[3:]
        return f"[[{m[1]}|{words}]]"

    def _add_facts(self) -> None:
        """Pictures, spellings and sums the app already knows."""
        for c in json.loads((DATA_DIR / "drill.json").read_text(encoding="utf-8")):
            n = c["n"]
            s = self.pages[SEPHIROTH[n - 1].name.lower()]
            s.facts += [f"Number {n}. {SEPHIROTH[n - 1].hebrew}, say {c['say']}.",
                        "Spelled " + ", ".join(x.lower() for x in c["letters"]) + "."]
            for suit in SUITS:
                card = self.pages[f"{RANKS[n - 1]}-of-{suit}"]
                card.picture = c["scenes"][suit.title()]
                if n > 1:
                    sign, planet, third = decan(suit, n)
                    when = ("from about {}", "from about ten days after {}", "from about twenty days after {}")[third]
                    card.facts += [f"{planet.title()} in {SIGNS[sign].title()}, {when.format(SIGN_STARTS[sign])}.",
                                   f"The Golden Dawn called it {TITLES[suit].split(', ')[n - 2]}."]
        letters = json.loads((DATA_DIR / "letters.json").read_text(encoding="utf-8"))
        for group in letters.values():
            for x in group:
                self.pages[x["name"].lower()].facts.append(f"{x['hebrew']}, worth {x['gematria_value']}. Means {x['meaning'].lower()}.")

    def find(self, text: str) -> Page | None:
        """By id, title or other name. A plain word beats a partial match."""
        want = slug(text)
        for key in (want, "the-" + want):
            if key in self.pages:
                return self.pages[key]
        digit = re.match(r"^(\d+)-of-(\w+)$", want)
        if digit and 1 <= int(digit[1]) <= 10:
            return self.pages.get(f"{RANKS[int(digit[1]) - 1]}-of-{digit[2]}")
        for p in self.pages.values():
            if want == slug(p.title) or want in map(slug, p.also):
                return p
        close = [p for p in self.pages.values() if want and want in p.id]
        return close[0] if len(close) == 1 else None

    def _toll(self, id: str) -> int:
        """What it costs a trail to pass through a page.

        Cards touch everything, so a route through one is often a coincidence.
        Ideas, planets and sephiroth make better stepping stones.
        """
        if id == "pamela-colman-smith":
            return 20
        if self.pages[id].kind == "card":
            return 4 if "-of-" in id and id != "wheel-of-fortune" else 2
        return 3 if id == "decans" or self.pages[id].kind == "story" else 1

    def trail(self, a: str, b: str) -> list[Link] | None:
        """The best chain of reasons from one page to another."""
        best = {a: 0}
        came: dict[str, Link] = {}
        queue = [(0, a)]
        while queue:
            cost, here = heapq.heappop(queue)
            if here == b:
                break
            if cost > best[here]:
                continue
            for link in self.near[here]:
                there = link.other(here)
                total = cost + (1 if there == b else self._toll(there))
                if total < best.get(there, 10**6):
                    best[there], came[there] = total, link
                    heapq.heappush(queue, (total, there))
        if b not in best:
            return None
        steps, here = [], b
        while here != a:
            steps.append(came[here])
            here = came[here].other(here)
        return steps[::-1]

    def problems(self) -> list[str]:
        out = []
        for p in self.pages.values():
            out += [f"{p.id}: links to [[{t}]], which isn't a page" for t, _ in LINK.findall(p.body) if t not in self.pages]
            if p.kind == "story" and self.pages.get(p.next, p).kind != "story" or p.kind == "story" and p.next not in self.pages:
                out.append(f"{p.id}: its next story, {p.next or 'nothing'}, isn't there")
            if not self.near[p.id]:
                out.append(f"{p.id}: nothing connects to it")
        for l in self.links:
            out += [f"{l.a} to {l.b}: no page called {end}" for end in (l.a, l.b) if end not in self.pages]
            if l.says not in SAYS:
                out.append(f"{l.a} to {l.b}: '{l.says}' isn't one of {', '.join(SAYS)}")
        names: dict[str, str] = {}
        for p in self.pages.values():
            for name in {p.id, slug(p.title)}:
                if names.setdefault(name, p.id) != p.id:
                    out.append(f"{p.id} and {names[name]} are both called {name}")
        return out


# ── the web app ────────────────────────────────────────────────────────


def build(wiki: Wiki, out: Path = SITE_DIR) -> Path:
    """Put the web app and all the pages in one folder. It needs no server code."""
    out.mkdir(parents=True, exist_ok=True)
    data = {
        "pages": {p.id: {k: v for k, v in vars(p).items() if v and k != "id"} for p in wiki.pages.values()},
        "links": [[l.a, l.b, l.says, l.why] for l in wiki.links],
        "says": SAYS,
    }
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for f in sorted(WEB_DIR.iterdir()):
        if f.name != "sw.js":
            shutil.copyfile(f, out / f.name)
    # A new version number whenever anything changed, so phones know to update.
    stamp = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(out.iterdir()) if f.is_file() and f.name != "sw.js")).hexdigest()[:12]
    (out / "sw.js").write_text((WEB_DIR / "sw.js").read_text(encoding="utf-8").replace("VERSION", stamp), encoding="utf-8")
    return out / "index.html"


def serve(port: int, out: Path = SITE_DIR) -> None:
    """Hand that one folder to anybody on the same network."""
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-cache")   # the app keeps its own copy
            super().end_headers()

    ThreadingHTTPServer(("0.0.0.0", port), partial(Quiet, directory=str(out))).serve_forever()
