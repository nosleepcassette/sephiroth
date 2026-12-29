"""Mysticism Wiki: plain encyclopedia articles, built into static web pages.

Where things live:
  articles/*.md    one file per written article
  tables/*.tsv     facts that repeat (78 cards, 22 letters, 64 hexagrams ...)
  tables/skeletons.tsv   what each class of article has to carry, and the
                   linter that says how far each one is from it (skeletons.py)
  images/          the 1909 Rider-Waite-Smith cards, public domain
  static/          the look, the search box, the offline copy

Articles made from a table follow one template, so the same fact is never
typed twice. The first mention of any known term in an article becomes a link
by itself. To link by hand, write [[Title]] or [[Title|other words]].
Cite a source with [^key]; keys are in tables/sources.tsv.
"""

from __future__ import annotations

import csv
import datetime
import hashlib
import html
import json
import re
import shutil
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from ..tree import PATHS, SEPHIROTH
from ..wiki import RANKS, RULER, SIGN_STARTS, SIGNS, SITE_DIR, SLOWEST_FIRST, TITLES, decan
from . import skeletons

HERE = Path(__file__).parent
NAME = "Mysticism Wiki"
SUITS = {"wands": ("fire", "Atziluth", "w"), "cups": ("water", "Briah", "c"),
         "swords": ("air", "Yetzirah", "s"), "pentacles": ("earth", "Assiah", "p")}
COURTS = ("Page", "Knight", "Queen", "King")
ORDINALS = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth")
GD = "Hermetic Order of the Golden Dawn"


@dataclass
class Article:
    title: str
    category: str
    short: str
    body: str
    also: list[str] = field(default_factory=list)
    box: list[tuple[str, str]] = field(default_factory=list)
    picture: str = ""           # ready-made HTML for the top of the infobox
    wikipedia: str = ""
    before: str = ""
    after: str = ""
    see: list[str] = field(default_factory=list)    # the See also list

    @property
    def name(self) -> str:      # the title without its (tarot card) part
        return re.sub(r" \([^)]*\)$", "", self.title)


def slug(title: str) -> str:
    plain = unicodedata.normalize("NFKD", title.replace("–", "-")).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9()-]+", "_", plain).strip("_")


def table(name: str) -> list[dict[str, str]]:
    with open(HERE / "tables" / f"{name}.tsv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_article(path: Path, title: str = "") -> Article:
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta, box = {}, []
    for line in head.strip().splitlines():
        key, _, value = line.partition(":")
        if key == "box":
            k, _, v = value.strip().partition(": ")
            box.append((k, v))
        else:
            meta[key] = value.strip()
    also = [x.strip() for x in meta.get("also", "").split(",") if x.strip()]
    return Article(title or meta["title"], meta.get("category", ""), meta.get("short", ""), body.strip(), also, box, wikipedia=meta.get("wikipedia", ""),
                   see=[x.strip() for x in meta.get("see", "").split(";") if x.strip()])


# ── titles of the articles that come from tables ───────────────────────

MAJORS, MINORS, LETTERS = table("majors"), table("minors"), table("letters")
SIGN_ROWS, PLANET_ROWS = table("signs"), table("planets")
TRIGRAMS, HEXAGRAMS = {t["lines"]: t for t in table("trigrams")}, table("hexagrams")
PATH_OF_CARD = {p.card: p for p in PATHS}
PATH_OF_LETTER = {p.letter_name: p for p in PATHS}


def card_title(name: str) -> str:
    return f"{name} (tarot card)"


def letter_title(name: str) -> str:
    return "He (letter)" if name == "He" else name


def minor_title(suit: str, rank: int) -> str:
    return f"{RANKS[rank - 1].title() if rank <= 10 else COURTS[rank - 11]} of {suit.title()}"


def star_title(star: str) -> str:       # a sign, planet or element, as PATHS names it
    star = star.split("/")[0]
    return f"{star} (classical element)" if star in ("Fire", "Water", "Air", "Earth") else f"{star} (astrology)"


# What the builder already knows, so the skeleton linter can give every article
# its class without anybody hand-tagging 340 files.
TABLES = skeletons.Tables(
    majors=frozenset(card_title(r["title"]) for r in MAJORS),
    pips=frozenset(minor_title(r["suit"], int(r["rank"])) for r in MINORS if int(r["rank"]) <= 10),
    courts=frozenset(minor_title(r["suit"], int(r["rank"])) for r in MINORS if int(r["rank"]) > 10),
    hexagrams=frozenset(f"Hexagram {r['number']}" for r in HEXAGRAMS),
    letters=frozenset(letter_title(r["title"]) for r in LETTERS),
    sefirot=frozenset(s.name for s in SEPHIROTH),
    signs=frozenset(star_title(r["title"]) for r in SIGN_ROWS),
    planets=frozenset(star_title(r["title"]) for r in PLANET_ROWS),
)


def decan_dates(sign: int, third: int) -> str:
    """Roughly when the Sun is there: ten days from the sign's start, the last third up to the next sign."""
    day = lambda k: datetime.datetime.strptime(SIGN_STARTS[k % 12] + " 2025", "%B %d %Y")
    ten = datetime.timedelta(days=10)
    start = day(sign) + ten * third
    end = start + ten if third < 2 else day(sign + 1)
    show = lambda d: f"{d:%B} {d.day}"
    return f"about {show(start)} to {show(end - datetime.timedelta(days=1))}"


def link(title: str, words: str = "") -> str:
    return f"[[{title}|{words or re.sub(r' [(][^)]*[)]$', '', title)}]]"


def listed(items) -> str:
    items = list(items)
    return items[0] if len(items) < 2 else ", ".join(items[:-1]) + (", and " if len(items) > 2 else " and ") + items[-1]


def prose(commas: str) -> str:          # "a, b, c" from a table, as "a, b, and c"
    return listed(commas.split(", "))


def facts(rows) -> str:                 # a two-column table inside an article
    return "\n".join(["{|"] + [f"{k} | {v}" for k, v in rows] + ["|}"])


# ── articles made from tables ──────────────────────────────────────────


def major_articles() -> list[Article]:
    out = []
    for i, r in enumerate(MAJORS):
        p = PATH_OF_CARD[r["title"]]
        star = star_title(p.astrology)
        body = (f"{r['title']} is a trump card, numbered {r['number']}, in the Major Arcana of the tarot.\n\n"
                f"## Description\n\nIn the Rider–Waite tarot the card shows {r['depicts'][0].lower() + r['depicts'][1:]}\n\n"
                f"## Interpretation\n\nIn divination the card is commonly associated with {prose(r['upright'])}. "
                f"Reversed, it is associated with {prose(r['reversed'])}.[^waite]\n\n"
                f"## Correspondences\n\nIn the system of the [[{GD}]]:[^regardie]\n\n"
                + facts([("Hebrew letter", f"{link(letter_title(p.letter_name))} ({p.letter})"),
                         ("Astrology", link(star)),
                         ("Path on the Tree of Life", f"{p.path_number}, {link(p.from_name)} to {link(p.to_name)}")]))
        if r["title"] in ("Strength", "Justice"):
            body += ("\n\n## Numbering\n\nIn older decks, including the Tarot de Marseille, Justice is numbered 8 and Strength 11. "
                     "The order was reversed so that the cards would match Leo and Libra. See [[Major Arcana]].")
        out.append(Article(card_title(r["title"]), "Major Arcana", f"Tarot trump number {r['number']}", body, [r["title"], f"trump {r['number']}"],
                           [("Number", r["number"]), ("Set", link("Major Arcana")), ("Letter", link(letter_title(p.letter_name))), ("Astrology", link(star))],
                           image(f"m{i:02d}.jpg", r["title"]),
                           before=card_title(MAJORS[i - 1]["title"]) if i else "", after=card_title(MAJORS[i + 1]["title"]) if i < 21 else ""))
    return out


def minor_articles() -> list[Article]:
    out = []
    for r in MINORS:
        suit, n = r["suit"], int(r["rank"])
        element, world, code = SUITS[suit]
        title, suit_link = minor_title(suit, n), link(f"{suit.title()} (tarot suit)")
        rows = [("Element", link(f"{element.title()} (classical element)")), ("World", link("Four Worlds", world))]
        box = [("Suit", suit_link), ("Set", link("Minor Arcana"))]
        if n <= 10:
            s = SEPHIROTH[n - 1].name
            lead = f"The {title} is a numbered card of the suit of {suit_link} in the Minor Arcana of the tarot."
            rows.append(("Sefirah", f"{link(s)} ({n})"))
            box.append(("Sefirah", link(s)))
            if n > 1:
                sign, planet, third = decan(suit, n)
                star = f"{link(star_title(planet.title()))} in {link(star_title(SIGNS[sign].title()))}"
                rows += [("Decan", f"{star}, {third * 10}° to {third * 10 + 10}°"), ("Dates", decan_dates(sign, third)), ("Order title", f"Lord of {TITLES[suit].split(', ')[n - 2]}")]
                box.append(("Decan", star))
        else:
            lead = f"The {title} is a court card of the suit of {suit_link} in the Minor Arcana of the tarot. See [[Court cards (tarot)|court cards]]."
        body = (f"{lead}\n\n## Description\n\nIn the Rider–Waite tarot the card shows {r['depicts'][0].lower() + r['depicts'][1:]}\n\n"
                f"## Interpretation\n\nIn divination the card is commonly associated with {prose(r['upright'])}. "
                f"Reversed, it is associated with {prose(r['reversed'])}.[^waite]\n\n"
                f"## Correspondences\n\nIn the system of the [[{GD}]]:[^regardie]\n\n" + facts(rows))
        also = [f"{n} of {suit}"] if n <= 10 else []
        out.append(Article(title, suit.title(), f"Tarot card of the suit of {suit.title()}", body, also, box, image(f"{code}{n:02d}.jpg", title),
                           before=minor_title(suit, n - 1) if n > 1 else "", after=minor_title(suit, n + 1) if n < 14 else ""))
    return out


def letter_articles() -> list[Article]:
    kinds = {"mother": "Aleph Mem Shin", "double": "Beth Gimel Daleth Kaph Pe Resh Tav"}
    out = []
    for i, r in enumerate(LETTERS):
        name, p = r["title"], PATH_OF_LETTER[r["title"]]
        kind = next((k for k, v in kinds.items() if name in v.split()), "simple")
        final = f" At the end of a word it is written {r['final']}." if r["final"] else ""
        place = f"{i + 1}{'th' if 10 < i + 1 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get((i + 1) % 10, 'th')}"
        body = (f"{name} ({p.letter}) is the {place} letter of the Hebrew alphabet.\n\n"
                f"## Letter\n\nIts sound is {r['sound']}.{final} The meaning of the name is {r['meaning']}.\n\n"
                f"## Mysticism\n\nIts value in Gematria is {r['value']}. The Sefer Yetzirah classes it among the {kind} letters.[^kaplan]\n\n"
                f"In the system of the [[{GD}]]:[^regardie]\n\n"
                + facts([("Tarot", link(card_title(p.card))), ("Astrology", link(star_title(p.astrology))),
                         ("Path on the Tree of Life", f"{p.path_number}, {link(p.from_name)} to {link(p.to_name)}")]))
        out.append(Article(letter_title(name), "Hebrew letters", "Letter of the Hebrew alphabet", body, [name, p.letter] + [x.strip() for x in r["aliases"].split(",") if x.strip()],
                           [("Value", r["value"]), ("Name means", r["meaning"]), ("Class", kind.title()), ("Tarot", link(card_title(p.card)))],
                           f'<p class="glyph" lang="he" dir="rtl">{p.letter}{" " + r["final"] if r["final"] else ""}</p>',
                           before=letter_title(LETTERS[i - 1]["title"]) if i else "", after=letter_title(LETTERS[i + 1]["title"]) if i < 21 else ""))
    return out


def sign_articles() -> list[Article]:
    out, elements = [], ("fire", "earth", "air", "water")
    card_of = {p.astrology.split("/")[0]: p for p in PATHS}
    for i, r in enumerate(SIGN_ROWS):
        t, el, ruler, p = r["title"], elements[i % 4], RULER[i].title(), card_of[r["title"]]
        cards = [minor_title(s, n) for s in SUITS for n in range(2, 11) if decan(s, n)[0] == i]
        body = (f"{t} is the {ORDINALS[i]} sign of the zodiac. It is represented by {r['image']}.\n\n"
                f"## Astrology\n\nIn the tropical zodiac the Sun is in {t} from about {r['dates'].replace(' – ', ' to ')}. "
                f"It is a {r['modality']} sign of the element {link(el.title() + ' (classical element)', el)}, ruled by {link(star_title(ruler))}.[^ptolemy] "
                f"Modern astrology associates it with {prose(r['traits'])}.\n\n"
                f"## Correspondences\n\nIn the system of the [[{GD}]]:[^regardie]\n\n"
                + facts([("Tarot trump", link(card_title(p.card))), ("Hebrew letter", link(letter_title(p.letter_name))),
                         ("Decan cards", ", ".join(link(c) for c in cards))]))
        out.append(Article(star_title(t), "Astrology", f"{ORDINALS[i].title()} sign of the zodiac", body, [t],
                           [("Dates", r["dates"]), ("Symbol", r["image"]), ("Element", link(el.title() + " (classical element)")), ("Modality", r["modality"].title()),
                            ("Ruler", link(star_title(ruler)))], f'<p class="glyph">{r["symbol"]}</p>',
                           before=star_title(SIGN_ROWS[i - 1]["title"]) if i else "", after=star_title(SIGN_ROWS[i + 1]["title"]) if i < 11 else ""))
    return out


def planet_articles() -> list[Article]:
    out = []
    card_of = {p.astrology.split("/")[0]: p for p in PATHS}
    for i, r in enumerate(PLANET_ROWS):
        t = r["title"]
        the = "the " if t in ("Sun", "Moon") else ""
        rules = [SIGNS[k].title() for k in range(12) if RULER[k] == t.lower()]
        p, seph = card_of[t], SEPHIROTH[i + 2].name
        cards = [minor_title(s, n) for s in SUITS for n in range(2, 11) if decan(s, n)[1] == t.lower()]
        body = (f"In astrology, {the}{t} is one of the seven classical planets.\n\n"
                f"## Astrology\n\n{the.title()}{t} rules {listed(link(star_title(x)) for x in rules)} and is exalted in {link(star_title(r['exaltation']))}.[^ptolemy] "
                f"It is associated with {prose(r['traits'])}. As seen from Earth it takes {r['period']} to complete the zodiac.\n\n"
                f"Its day is {r['day']}, and its metal in alchemy is {r['metal']}.\n\n"
                f"## Correspondences\n\nIn the system of the [[{GD}]]:[^regardie]\n\n"
                + facts([("Sefirah", link(seph)), ("Tarot trump", link(card_title(p.card))), ("Hebrew letter", link(letter_title(p.letter_name))),
                         ("Decan cards", ", ".join(link(c) for c in cards))]))
        out.append(Article(star_title(t), "Astrology", "Classical planet in astrology", body, [t],
                           [("Rules", ", ".join(link(star_title(x)) for x in rules)), ("Exalted in", link(star_title(r["exaltation"]))), ("Day", r["day"]),
                            ("Metal", r["metal"].capitalize()), ("Sefirah", link(seph))], f'<p class="glyph">{r["symbol"]}&#xFE0E;</p>',
                           before=star_title(PLANET_ROWS[i - 1]["title"]) if i else "", after=star_title(PLANET_ROWS[i + 1]["title"]) if i < 6 else ""))
    return out


def hexagram_articles() -> list[Article]:
    out = []
    for i, r in enumerate(HEXAGRAMS):
        up, low = TRIGRAMS[r["lines"][:3]], TRIGRAMS[r["lines"][3:]]
        other = HEXAGRAMS[i ^ 1]                       # pairs are 1-2, 3-4 ...
        how = "turned upside down" if r["lines"][::-1] == other["lines"] else "with every line changed"
        body = (f"Hexagram {r['number']} of the I Ching is named {r['chinese']} ({r['pinyin']}), translated by Richard Wilhelm and Cary Baynes as \"{r['name']}\".[^wilhelm]\n\n"
                f"## Structure\n\nThe upper trigram is {up['pinyin']} ({up['image']}) and the lower is {low['pinyin']} ({low['image']}). See [[Bagua]].\n\n"
                f"In the King Wen sequence it is paired with {link('Hexagram ' + other['number'])}, which is the same figure {how}.\n\n"
                f"## Interpretation\n\nThe traditional text and commentaries are generally read as concerning {r['theme']}.[^legge]")
        out.append(Article(f"Hexagram {r['number']}", "Hexagrams", f"{r['name']}, in the I Ching", body, [r["name"], r["chinese"], unaccent(r["pinyin"])],
                           [("Name", r["name"]), ("Chinese", r["chinese"]), ("Pinyin", r["pinyin"]), ("Upper trigram", up["image"].capitalize()),
                            ("Lower trigram", low["image"].capitalize())], lines_svg(r["lines"], r["name"]),
                           before=f"Hexagram {i}" if i else "", after=f"Hexagram {i + 2}" if i < 63 else ""))
    return out


LETTER_OF = {c: r for r in LETTERS for c in (PATH_OF_LETTER[r["title"]].letter, r["final"]) if c}
FINALS = {r["final"] for r in LETTERS if r["final"]}
NUMBER_WORDS = ("aces", "twos", "threes", "fours", "fives", "sixes", "sevens", "eights", "nines", "tens")
TOTALS = {          # what kabbalists, or arithmetic, make of a total
    "Kether": "The total is traditionally compared with the 620 letters of the Ten Commandments.",
    "Chokhmah": "The first verse of Genesis totals 2,701, which is 73 multiplied by 37.",
    "Chesed": "A name of God in 72 parts is derived from three verses of Exodus (14:19–21), each of which has 72 letters.",
    "Geburah": "The total is three times 72, the value of [[Chesed]].",
    "Hod": "The number 15 is also the value of Yah, a name of God. For this reason 15 is written in Hebrew as 9 + 6, and not as 10 + 5.",
    "Malkuth": "496 is a perfect number: it equals the sum of its divisors. It is also the sum of the numbers from 1 to 31.",
}


def finish_sefirah(a: Article) -> None:
    """Add the facts every sefirah article shares."""
    n = next(s.number for s in SEPHIROTH if s.name == a.title)
    s = SEPHIROTH[n - 1]
    pillar = {"left": "Left (Severity)", "right": "Right (Mercy)", "middle": "Central (Balance)"}[s.pillar]
    planet = SLOWEST_FIRST[n - 3].title() if 3 <= n <= 9 else ""
    outside = {1: "Primum mobile", 2: "Zodiac", 10: "The four elements"}.get(n, "")
    where = link(star_title(planet)) if planet else outside
    # The name, letter by letter, right after the opening.
    letters = [LETTER_OF[c] for c in s.hebrew if c in LETTER_OF]
    total = sum(int(r["value"]) for r in letters)
    spelling = ("## Spelling\n\n" + facts([(PATH_OF_LETTER[r["title"]].letter if c not in FINALS else c, f"{link(letter_title(r['title']))}, {r['value']}")
                                          for c, r in zip([c for c in s.hebrew if c in LETTER_OF], letters)] + [("Total", str(total))])
                + ("\n\n" + TOTALS[a.title] if a.title in TOTALS else ""))
    lead, _, rest = a.body.partition("\n\n## ")
    a.body = f"{lead}\n\n{spelling}\n\n## {rest}"
    a.body += (f"\n\n## Tarot\n\nIn the system of the [[{GD}]] the four {NUMBER_WORDS[n - 1]} belong to {a.title}. See [[Numbers in tarot]].\n\n"
               f"<<cards: {'; '.join(minor_title(x, n) for x in SUITS)}>>\n\n"
               f"## Correspondences\n\nIn the same system:[^regardie]\n\n"
               + facts([("Astrology", where),
                        ("Paths", ", ".join(link(card_title(p.card)) for p in PATHS if n in p.connects))]))
    a.box = [("Number", str(n)), ("Meaning", s.meaning), ("Pillar", pillar), ("Astrology", where)] + a.box
    a.picture = f'<p class="glyph word" lang="he" dir="rtl">{s.hebrew}</p>'
    a.wikipedia = {"Kether": "Keter", "Chokhmah": "Chokhmah", "Geburah": "Gevurah", "Tiphareth": "Tiferet", "Malkuth": "Malkuth"}.get(a.title, a.title)
    a.before = SEPHIROTH[n - 2].name if n > 1 else ""
    a.after = SEPHIROTH[n].name if n < 10 else ""


# ── pictures ───────────────────────────────────────────────────────────


def image(file: str, name: str) -> str:
    return f'<img src="images/{file}" alt="{html.escape(name)}, Rider–Waite tarot" width="330" height="567"><p class="caption">Illustration by Pamela Colman Smith, 1909</p>'


def lines_svg(lines: str, name: str) -> str:
    bars = "".join(f'<rect x="0" y="{i * 16}" width="100" height="10"/>' if c == "1" else
                   f'<rect x="0" y="{i * 16}" width="44" height="10"/><rect x="56" y="{i * 16}" width="44" height="10"/>' for i, c in enumerate(lines))
    return f'<svg class="hexagram" viewBox="0 0 100 {len(lines) * 16 - 6}" role="img" aria-label="{html.escape(name)}">{bars}</svg>'


def tree_svg() -> str:
    """The Tree of Life, every circle and path a link."""
    x = {"right": 250, "middle": 150, "left": 50}
    y = {1: 30, 2: 95, 3: 95, 4: 205, 5: 205, 6: 260, 7: 325, 8: 325, 9: 385, 10: 460}
    at = {s.number: (x[s.pillar], y[s.number]) for s in SEPHIROTH}
    out = ['<svg class="tree" viewBox="0 0 300 490" role="img" aria-label="The Tree of Life, with links to each sefirah and path">']
    for p in PATHS:
        (x1, y1), (x2, y2) = (at[n] for n in p.connects)
        out.append(f'<a href="{slug(card_title(p.card))}.html"><title>Path {p.path_number}: {p.card}</title><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/></a>')
    for s in SEPHIROTH:
        cx, cy = at[s.number]
        out.append(f'<a href="{slug(s.name)}.html"><title>{s.name}</title><circle cx="{cx}" cy="{cy}" r="21"/><text x="{cx}" y="{cy + 5}">{s.number}</text></a>')
    return "".join(out) + "</svg>"


def unaccent(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


# ── everything together ────────────────────────────────────────────────

# Titles that are also ordinary words. These only link when somebody writes the link.
TOO_COMMON = {"Strength", "Justice", "Death", "Temperance", "Judgement", "The Sun", "The Moon", "The Star", "The World", "The Tower", "He",
              "Fire", "Water", "Air", "Earth", "House", "Aspect", "Pardes", "Court cards", "Tarot de Marseille", "Numbers"}
# Other ways an article gets mentioned.
MENTIONS = {"Tree of Life": "Tree of Life (Kabbalah)", "Golden Dawn": GD, "decans": "Decan", "trigrams": "Bagua", "trigram": "Bagua",
            "classical planets": "Classical planets", "Tarot de Marseille": "Tarot de Marseille", "tikkun": "Tikkun olam", "Omer": "Counting of the Omer", "Black Madonna": "Jacob Frank", "Tao": "Taoism",
            "Atziluth": "Four Worlds", "ascendant": "Ascendant", "days of the week": "Planetary hours", "Chaldean order": "Classical planets",
            "Simorgh": "Attar of Nishapur", "Pardes Rimonim": "Moses Cordovero", "Tetrabiblos": "Ptolemy",
            "Merkabah": "Merkabah mysticism", "yin": "Yin and yang"}
# Terms that also count in small letters.
SMALL_OK = {"Dybbuk", "Gilgul", "Androgynos", "Zodiac", "Decan", "Astrology", "Alchemy", "Numerology", "Cartomancy", "Tzimtzum", "Golem", "Sefirot", "Gematria", "Partzufim",
            "Bardo", "Pathworking", "Tarot", "Mysticism", "Tikkun olam", "Classical element", "Natal chart", "Planetary hours", "Essential dignity"}


class Encyclopedia:
    def __init__(self):
        written = [read_article(p) for p in sorted((HERE / "articles").glob("*.md"))]
        for a in written:
            if a.category == "Sefirot":
                finish_sefirah(a)
        made = major_articles() + minor_articles() + letter_articles() + sign_articles() + planet_articles() + hexagram_articles()
        self.articles: dict[str, Article] = {}
        for a in written + made:
            if a.title in self.articles:
                raise ValueError(f"two articles are called {a.title}")
            self.articles[a.title] = a
        for path in sorted((HERE / "extras").glob("*.md")):     # more text for an article made from a table
            more, a = read_article(path, title=path.stem), self.articles[path.stem]
            a.body += "\n\n" + more.body
            a.also += more.also
            a.see += more.see
            a.wikipedia = a.wikipedia or more.wikipedia
        # Every article's class, from the tables and the categories. No hand-tagging.
        self.classes: dict[str, str] = {a.title: skeletons.classify(a.title, a.category, TABLES) for a in self.articles.values()}
        self._add_lists()
        self.sources = {r["key"]: r["citation"] for r in table("sources")}
        self.terms: dict[str, str] = {}
        for a in self.articles.values():
            if a.name not in TOO_COMMON and a.category != "Hexagrams":
                self.terms[a.name] = a.title
                if a.name in SMALL_OK:
                    self.terms[a.name[0].lower() + a.name[1:]] = a.title
        self.terms.update(MENTIONS)
        words = sorted(self.terms, key=len, reverse=True)
        self.mention = re.compile(r"(?<![\w'’])(" + "|".join(map(re.escape, words)) + r")(?!\w|['’]s Journey)")
        self.links_to: dict[str, set[str]] = defaultdict(set)
        self.broken: list[str] = []
        self.facts = table("facts")
        self.same_name: dict[str, list[str]] = defaultdict(list)
        for a in self.articles.values():
            self.same_name[self._bare(a)].append(a.title)
        for a in self.articles.values():        # once through first, to learn what links where
            self.article_html(a)
        self.links_to = {t: set(self.links_to[t]) for t in self.articles}

    @staticmethod
    def _bare(a: Article) -> str:               # The Moon and Moon are the same name
        return a.name.removeprefix("The ").lower()

    def problems(self) -> list[str]:
        """Dead links, unknown sources, files that would overwrite each other, articles nobody can reach."""
        bad = list(dict.fromkeys(self.broken))
        files = defaultdict(list)
        for a in self.articles.values():
            files[slug(a.title).lower()].append(a.title)
            if not self.links_to[a.title]:
                bad.append(f"{a.title}: nothing links here")
        return bad + [f"same file name: {', '.join(t)}" for t in files.values() if len(t) > 1]

    def class_of(self, title: str) -> str:
        """Which class of article this is, worked out by the builder, not written down."""
        return self.classes[title]

    def skeleton_findings(self) -> list:
        """Every article that falls short of its class skeleton, one line each."""
        return skeletons.audit(self.articles.values(), self.classes, self.mention)

    def skeleton_report(self, per_article: bool = True, cls: str = "") -> str:
        """The skeleton audit as text: missing and underweight sections, per article and per class."""
        return skeletons.report(self.articles.values(), self.classes, self.mention, per_article, cls)

    def _add_lists(self) -> None:
        A = self.articles
        A["Tree of Life (Kabbalah)"].picture = tree_svg()
        A["Major Arcana"].body += "\n\n## List of cards\n\n" + facts((r["number"], link(card_title(r["title"]))) for r in MAJORS)
        A["Hebrew alphabet"].body += "\n\n## List of letters\n\n" + facts(
            (PATH_OF_LETTER[r["title"]].letter + (" " + r["final"] if r["final"] else ""), f"{link(letter_title(r['title']))}, {r['value']}") for r in LETTERS)
        A["Bagua"].body += "\n\n## List of trigrams\n\n" + facts(
            (t["symbol"], f"{t['chinese']} {t['pinyin']}: {t['image']}, {t['attribute']}, {t['family']}") for t in TRIGRAMS.values())
        A["King Wen sequence"].body += "\n\n## List of hexagrams\n\n" + facts(
            (h["number"], f"{link('Hexagram ' + h['number'], h['name'])} ({h['chinese']})") for h in HEXAGRAMS)
        A["Decan"].body += "\n\n## List of decans\n\n" + facts(sorted_decans())
        A["Court cards (tarot)"].body += "\n\n## List of cards\n\n" + facts((c, ", ".join(link(f"{c} of {s.title()}") for s in SUITS)) for c in COURTS)
        for suit in SUITS:
            A[f"{suit.title()} (tarot suit)"].body += "\n\n## List of cards\n\n" + ", ".join(link(minor_title(suit, n)) for n in range(1, 15)) + "."

    # ── text into HTML ──

    def _href(self, title: str, words: str, me: Article) -> str:
        if title not in self.articles:
            self.broken.append(f"{me.title}: no article called {title}")
            return html.escape(words, quote=False)
        if title == me.title:
            return html.escape(words, quote=False)
        self.links_to[title].add(me.title)
        return f'<a href="{slug(title)}.html">{html.escape(words, quote=False)}</a>'

    def inline(self, text: str, me: Article, used: set[str], cites: list[str]) -> str:
        """One run of text: links by hand, links by first mention, citations, italics."""
        out = []
        for bit in re.split(r"(\[\[[^\]]+\]\]|\[\^[^\]]+\]|\*[^*]+\*)", text):
            if bit.startswith("[["):
                title, _, words = bit[2:-2].partition("|")
                used.add(title)
                out.append(self._href(title, words or title, me))
            elif bit.startswith("[^"):
                key = bit[2:-1]
                if key not in self.sources:
                    self.broken.append(f"{me.title}: no source called {key}")
                    continue
                if key not in cites:
                    cites.append(key)
                n = cites.index(key) + 1
                out.append(f'<sup><a href="#source-{n}">[{n}]</a></sup>')
            elif len(bit) > 2 and bit[0] == bit[-1] == "*":
                out.append(f"<i>{html.escape(bit[1:-1], quote=False)}</i>")
            else:
                at = 0
                for m in self.mention.finditer(bit):
                    title = self.terms[m[1]]
                    if title in used or title == me.title:
                        continue
                    used.add(title)
                    out += [html.escape(bit[at:m.start()], quote=False), self._href(title, m[1], me)]
                    at = m.end()
                out.append(html.escape(bit[at:], quote=False))
        return "".join(out)

    # ── pictures inside an article: <<cards: A; B>>, <<spread: three>>, <<practice>> ──

    def _cards(self, what: str, me: Article) -> str:
        out = []
        for t in what.split("; "):
            self._href(t, t, me)                # counts the link, and notices a wrong title
            if t in self.articles:
                src = re.search(r'src="([^"]+)"', self.articles[t].picture)[1]
                out.append(f'<a href="{slug(t)}.html"><img src="{src}" alt="" loading="lazy" width="330" height="567"><span>{html.escape(self.articles[t].name)}</span></a>')
        return f'<div class="cards">{"".join(out)}</div>'

    def _spread(self, what: str, me: Article) -> str:
        cells = "".join(f'<li class="p{n}">{n}</li>' for n in range(1, {"three": 3, "five": 5, "celtic": 10}[what] + 1))
        return f'<ol class="spread {what}" aria-label="Order and position of the cards">{cells}</ol>'

    def _practice(self, what: str, me: Article) -> str:
        return '<div id="practice"><p>The cards need JavaScript. Any deck will do instead.</p></div>'

    def body_html(self, a: Article) -> tuple[str, list[str], list[str]]:
        # Links written by hand win, so the same word isn't linked twice.
        used, cites, heads, out = {m for m in re.findall(r"\[\[([^\]|]+)", a.body)}, [], [], []
        first = True
        for block in a.body.split("\n\n"):
            if block.startswith("## "):
                heads.append(block[3:])
                out.append(f'<h2 id="{slug(block[3:])}">{html.escape(block[3:])}</h2>')
            elif block.startswith("<<"):
                kind, _, what = block.strip("<>").partition(": ")
                out.append(getattr(self, f"_{kind}")(what, a))
            elif block.startswith("{|"):
                rows = (line.split(" | ", 1) for line in block.splitlines()[1:-1])
                out.append("<table>" + "".join(f"<tr><th scope=\"row\">{self.inline(k, a, used, cites) if '[[' in k else html.escape(k)}</th><td>{self.inline(v, a, used, cites)}</td></tr>" for k, v in rows) + "</table>")
            else:
                text = self.inline(block, a, used, cites)
                if first:                       # the subject in bold, the way they do it
                    text = re.sub(r"(?<![\w>/])" + re.escape(html.escape(a.name, quote=False)) + r"(?!\w)", lambda m: f"<b>{m[0]}</b>", text, count=1)
                    first = False
                out.append(f"<p>{text}</p>")
        return "\n".join(out), heads, cites

    def plain(self, a: Article) -> str:
        text = re.sub(r"<<[^>]*>>|\[\^[^\]]+\]|\{\||\|\}|^## ", "", a.body, flags=re.M)
        text = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", text)
        return re.sub(r"\s+", " ", text.replace(" | ", ": ").replace("*", ""))

    def citation(self, key: str) -> str:
        return re.sub(r"[*]([^*]+)[*]", r"<i>\1</i>", html.escape(self.sources[key], quote=False))

    def did_you_know(self, a: Article) -> str:
        """One strange fact, about something this article leads to if there is one."""
        near = [f for f in self.facts if f["about"] != a.title and a.title in self.links_to[f["about"]]]
        rest = [f for f in self.facts if f["about"] != a.title]
        pool = near or rest
        pick = pool[int(hashlib.sha256(a.title.encode()).hexdigest(), 16) % len(pool)]
        return f'<aside class="know"><h2>Did you know</h2><p>... that {self.linked(pick["fact"])}</p></aside>'

    def linked(self, text: str) -> str:         # links written by hand and nothing else, not counted as links
        return re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: f'<a href="{slug(m[1])}.html">{m[2] or m[1]}</a>', html.escape(text, quote=False))

    def article_html(self, a: Article) -> str:
        body, heads, cites = self.body_html(a)
        box = ""
        if a.box or a.picture:
            rows = "".join(f'<tr><th scope="row">{html.escape(k)}</th><td>{self.inline(v, a, {x.title for x in self.articles.values()} if "[[" in v else set(), [])}</td></tr>' for k, v in a.box)
            box = f'<aside class="infobox"><h2>{html.escape(a.name)}</h2>{a.picture}<table>{rows}</table></aside>'
        toc = ""
        if len(heads) >= 3:
            toc = '<nav class="toc" aria-label="Contents"><h2>Contents</h2><ol>' + "".join(f'<li><a href="#{slug(h)}">{html.escape(h)}</a></li>' for h in heads) + "</ol></nav>"
        lead, sep, rest = body.partition("<h2 ")
        twins = [t for t in self.same_name[self._bare(a)] if t != a.title]
        hat = f'<p class="hatnote">See also: {", ".join(self._href(t, t, a) for t in twins)}.</p>' if twins else ""
        parts = [f"<h1>{html.escape(a.title)}</h1>", hat, box, lead, toc, sep + rest]
        if a.before or a.after:
            go = lambda t, way: f'<a href="{slug(t)}.html" rel="{way}">{"Previous" if way == "prev" else "Next"}: {html.escape(self.articles[t].name)}</a>' if t else "<span></span>"
            parts.append(f'<nav class="sequence" aria-label="Previous and next">{go(a.before, "prev")}{go(a.after, "next")}</nav>')
        if a.see:
            parts.append('<h2 id="See_also">See also</h2><ul class="index">' + "".join(
                f'<li>{self._href(t, t, a)} <span>{html.escape(self.articles[t].short) if t in self.articles else ""}</span></li>' for t in a.see) + "</ul>")
        if cites:
            parts.append('<h2 id="references">References</h2><ol class="sources">' + "".join(
                f'<li id="source-{i}">{self.citation(k)}</li>' for i, k in enumerate(cites, 1)) + "</ol>")
        here = sorted(self.links_to[a.title])
        if here:
            parts.append(f'<details><summary>What links here ({len(here)})</summary><ul class="index">' + "".join(
                f'<li><a href="{slug(t)}.html">{html.escape(t)}</a></li>' for t in here) + "</ul></details>")
        parts.append(self.did_you_know(a))
        if a.wikipedia:
            parts.append(f'<p class="more"><a href="https://en.wikipedia.org/wiki/{html.escape(a.wikipedia.replace(" ", "_"))}">{html.escape(a.name)} on Wikipedia</a></p>')
        parts.append(f'<p class="categories">Category: <a href="{slug("Category " + a.category)}.html">{html.escape(a.category)}</a></p>')
        return "\n".join(parts)


def sorted_decans():
    """The 36 decans from 0° Aries, each with its card."""
    cards = {(decan(s, n)[0], decan(s, n)[2]): (minor_title(s, n), decan(s, n)[1]) for s in SUITS for n in range(2, 11)}
    for (sign, third), (card, planet) in sorted(cards.items()):
        yield f"{SIGNS[sign].title()} {third * 10}°–{third * 10 + 10}°", f"{link(star_title(planet.title()))}, {link(card)}"


# ── writing the site ───────────────────────────────────────────────────


def page(title: str, inner: str, home: bool = False) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title if home else f"{title} - {NAME}")}</title>
<link rel="icon" href="icon.svg">
<link rel="apple-touch-icon" href="touch.png">
<link rel="manifest" href="manifest.json">
<link rel="stylesheet" href="style.css">
<script src="wiki.js" defer></script>
</head>
<body>
<header>
<a class="home" href="./">{NAME}</a>
<form role="search" action="search.html"><input id="q" name="q" type="search" placeholder="Search" aria-label="Search {NAME}" autocomplete="off" autocapitalize="off" spellcheck="false"><button>Search</button><div id="found" hidden></div></form>
<nav aria-label="Site"><a href="All_articles.html">All articles</a><a id="random" href="All_articles.html">Random article</a><button id="theme" type="button">Light or dark</button></nav>
</header>
<main>
{inner}
</main>
<footer>from kit, with love. The card illustrations are the 1909 Rider–Waite tarot deck, in the public domain.</footer>
</body>
</html>
"""


def build(out: Path = SITE_DIR / "wiki") -> Encyclopedia:
    """Write every article as a plain web page."""
    e = Encyclopedia()
    out.mkdir(parents=True, exist_ok=True)
    pages: dict[str, str] = {}
    for a in e.articles.values():
        pages[slug(a.title)] = page(a.title, e.article_html(a))
    listing = lambda arts: "<ul class=\"index\">" + "".join(
        f'<li><a href="{slug(a.title)}.html">{html.escape(a.title)}</a> <span>{html.escape(a.short)}</span></li>' for a in arts) + "</ul>"
    cats: dict[str, list[Article]] = defaultdict(list)
    for a in e.articles.values():
        cats[a.category].append(a)
    for c, arts in cats.items():
        pages[slug("Category " + c)] = page(f"Category: {c}", f"<h1>Category: {html.escape(c)}</h1>" + listing(arts))
    everything = sorted(e.articles.values(), key=lambda a: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", re.sub(r"^The ", "", unaccent(a.title)).lower())])
    pages["All_articles"] = page("All articles", f"<h1>All articles</h1><p>{len(everything)} articles.</p>" + listing(everything))
    pages["search"] = page("Search", '<h1>Search</h1><div id="results"><p>Type something in the search box.</p></div>')
    lessons = ["Learning tarot", "Suits in tarot", "Numbers in tarot", "Court cards (tarot)", "Fool's Journey", "Tarot spreads",
               "Reading tarot for another person", "Practice reading"]
    kabbalah_lessons = ["Learning Kabbalah", "The story of the breaking", "The ten sefirot", "The three pillars", "The four worlds",
                        "The Hebrew letters", "The thirty-two paths", "Counting the letters", "Kabbalah and tarot"]
    main_topics = ["Kabbalah", "Sefirot", "Tarot", "Astrology", "I Ching", "Hebrew alphabet", "Tree of Life (Kabbalah)", "Major Arcana", "Minor Arcana", "Zodiac",
                   "Classical planets", "Gematria", "Numbers", GD, "Hermeticism", "Hermetic Qabalah", "Sufism", "Alchemy", "Taoism"]
    pages["index"] = page(NAME, f"<h1>{NAME}</h1><p>A reference work on mysticism, divination and esoteric traditions, with {len(everything)} articles.</p>"
                          "<h2>Did you know</h2><ul id=\"facts\">" + "".join(f'<li>... that {e.linked(f["fact"])}</li>' for f in e.facts) + "</ul>"
                          + '<div id="recent" hidden><h2>Recently read</h2><ul class="index"></ul></div>'
                          + "<h2>Learn to read tarot</h2>" + listing(e.articles[t] for t in lessons)
                          + "<h2>Learn Kabbalah</h2>" + listing(e.articles[t] for t in kabbalah_lessons)
                          + "<h2>Main topics</h2>" + listing(e.articles[t] for t in main_topics)
                          + "<h2>Categories</h2><ul class=\"index\">" + "".join(f'<li><a href="{slug("Category " + c)}.html">{html.escape(c)}</a> <span>{len(v)} articles</span></li>' for c, v in sorted(cats.items())) + "</ul>", home=True)
    for old in out.glob("*.html"):
        if old.stem not in pages:
            old.unlink()
    for name, text in pages.items():
        (out / f"{name}.html").write_text(text, encoding="utf-8")
    deck = [[a.title, slug(a.title), re.search(r'src="([^"]+)"', a.picture)[1], up, down] for a, up, down in
            [(e.articles[card_title(r["title"])], r["upright"], r["reversed"]) for r in MAJORS]
            + [(e.articles[minor_title(r["suit"], int(r["rank"]))], r["upright"], r["reversed"]) for r in MINORS]]
    (out / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    index = [[a.title, a.short, slug(a.title), a.also, e.plain(a)] for a in everything]
    (out / "search.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    shutil.copytree(HERE / "images", out / "images", dirs_exist_ok=True)
    for f in (HERE / "static").iterdir():
        if f.name != "sw.js":
            shutil.copyfile(f, out / f.name)
    files = ["./"] + sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file() and f.name != "sw.js" and not f.name.startswith("."))
    stamp = hashlib.sha256(b"".join((out / f).read_bytes() for f in files[1:])).hexdigest()[:12]
    worker = (HERE / "static" / "sw.js").read_text(encoding="utf-8").replace("VERSION", stamp).replace('"FILES"', json.dumps(files))
    (out / "sw.js").write_text(worker, encoding="utf-8")
    return e
