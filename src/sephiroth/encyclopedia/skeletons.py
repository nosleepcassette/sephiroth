"""Skeletons: what each class of article has to carry, as data.

The whole spec is `tables/skeletons.tsv`, one row per section. Kit owns that
file: change a row and the linter changes what "done" means. The columns:

    class <TAB> section <TAB> kind <TAB> need <TAB> min_words <TAB> needs <TAB> note

  class      the article class the row belongs to: major, pip, court, sign,
             planet, aspect, hexagram, letter, sefirah, people, lesson,
             practice, concept
  section    the heading the article must carry, or Lead, See also or
             References (see kind)
  kind       lead        the text before the first ## heading
             section     a ## heading of that name
             see         the article's see: list
             references  the [^key] footnotes in the body
  need       required or optional
  min_words  least words in the section, for lead and section rows; 0 for see
             and references, which are counted by their own needs token
  needs      comma-separated content tests, any of:
               link       names at least one other article (a link, written
                          by hand or made by the builder)
               table      carries a {| |} table
               cards      carries a <<cards: ...>> directive
               blocks:N   at least N paragraph blocks
               entries:N  at least N see: entries
               cites:N    at least N different [^key] footnotes
  note       what the section has to carry, for whoever writes it

Sections are audited in the order they appear in the file. Which sections are
required is a judgement call, not a measurement: the rule is that a section
lots of other pages lean on is required, and one nothing leans on stays
optional. That can become automatic later; the linter is the part that counts.

Run the audit:

    .venv/bin/python -m sephiroth.encyclopedia.audit
    .venv/bin/python -m sephiroth.encyclopedia.audit --class major
    .venv/bin/python -m sephiroth.encyclopedia.audit --summary --json
    .venv/bin/python -m sephiroth.encyclopedia.audit --strict   # exit 1 if anything required is missing
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent
SKELETON_FILE = HERE / "tables" / "skeletons.tsv"

KINDS = ("lead", "section", "see", "references")
NEEDS = ("link", "table", "cards", "blocks", "entries", "cites")
COUNTED = ("blocks", "entries", "cites")     # needs tokens that carry a number
FLAGS = ("link", "table", "cards")           # needs tokens that do not

# The classes, in the order the audit reports them (tarot and astrology are the
# flagship, then Kabbalah, then the rest - the PRD's priority order).
CLASS_ORDER = ("major", "pip", "court", "sign", "planet", "aspect",
               "letter", "sefirah", "lesson", "practice", "hexagram", "people", "concept")
CLASS_LABELS = {
    "major": "Tarot card, Major Arcana",
    "pip": "Tarot card, Minor pip",
    "court": "Tarot card, court card",
    "sign": "Astrology, sign",
    "planet": "Astrology, planet",
    "aspect": "Astrology, aspect",
    "letter": "Hebrew letter",
    "sefirah": "Sefirah",
    "lesson": "Course lesson",
    "practice": "Practice and application",
    "hexagram": "I Ching hexagram",
    "people": "Person",
    "concept": "Concept",
}


# ── the data ───────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Section:
    cls: str
    name: str
    kind: str
    need: str
    min_words: int
    needs: tuple[str, ...] = ()
    note: str = ""

    @property
    def required(self) -> bool:
        return self.need == "required"

    def want(self, token: str) -> int:
        """The number in a needs token like entries:3, or 0."""
        for t in self.needs:
            key, _, value = t.partition(":")
            if key == token:
                return int(value or 1)
        return 0


def _needs(text: str) -> tuple[str, ...]:
    return tuple(t.strip() for t in text.split(",") if t.strip())


def load(path: Path = SKELETON_FILE) -> dict[str, list[Section]]:
    """Read the spec. Anything misspelled stops the build rather than passing quietly."""
    out: dict[str, list[Section]] = defaultdict(list)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            s = Section(row["class"], row["section"], row["kind"], row["need"], int(row["min_words"] or 0), _needs(row["needs"]), row["note"])
            if s.cls not in CLASS_LABELS:
                raise ValueError(f"{path.name}: unknown class {s.cls!r} for {s.name}")
            if s.kind not in KINDS:
                raise ValueError(f"{path.name}: {s.cls}/{s.name}: kind must be one of {', '.join(KINDS)}")
            if s.need not in ("required", "optional"):
                raise ValueError(f"{path.name}: {s.cls}/{s.name}: need must be required or optional, not {s.need!r}")
            for token in s.needs:
                key, _, value = token.partition(":")
                if key not in NEEDS:
                    raise ValueError(f"{path.name}: {s.cls}/{s.name}: unknown test {token!r}")
                if key in COUNTED and (not value.isdigit() or int(value) < 1):
                    raise ValueError(f"{path.name}: {s.cls}/{s.name}: {key} needs a count, as {key}:3")
            out[s.cls].append(s)
    return dict(out)


SKELETONS = load()


# ── which class an article belongs to ──────────────────────────────────


@dataclass(frozen=True)
class Tables:
    """What the builder already knows about its own articles, so nobody hand-tags 340 files."""
    majors: frozenset[str] = frozenset()
    pips: frozenset[str] = frozenset()
    courts: frozenset[str] = frozenset()
    hexagrams: frozenset[str] = frozenset()
    letters: frozenset[str] = frozenset()
    sefirot: frozenset[str] = frozenset()
    signs: frozenset[str] = frozenset()
    planets: frozenset[str] = frozenset()


def classify(title: str, category: str, tables: Tables) -> str:
    """One class per article, worked out from what the builder already knows.

    In order: the majors table, suit and number, hexagrams.tsv, letters.tsv,
    the sefirot names, the signs and planets tables, an aspect page, the People
    category, a course lesson, the practice class, and everything else is a
    concept.
    """
    for known, name in ((tables.majors, "major"), (tables.pips, "pip"), (tables.courts, "court"),
                        (tables.hexagrams, "hexagram"), (tables.letters, "letter"),
                        (tables.sefirot, "sefirah"), (tables.signs, "sign"), (tables.planets, "planet")):
        if title in known:
            return name
    if category == "Astrology" and title.startswith("Aspect"):
        return "aspect"
    if category == "People":
        return "people"
    if category.startswith("Learning "):
        return "lesson"
    if category == "Practice and application":
        return "practice"
    return "concept"


# ── reading an article's sections ──────────────────────────────────────


def split(body: str) -> tuple[str, dict[str, str]]:
    """The lead, and each ## section by name."""
    lead: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for block in body.split("\n\n"):
        if block.startswith("## "):
            current = block[3:].strip()
            sections.setdefault(current, [])
        elif current is None:
            lead.append(block)
        else:
            sections[current].append(block)
    return "\n\n".join(lead), {k: "\n\n".join(v) for k, v in sections.items()}


def plain(text: str) -> str:
    """Source markup out, so words can be counted."""
    text = re.sub(r"<<[^>]*>>", " ", text)
    text = re.sub(r"\[\^([^\]]+)\]", " ", text)
    text = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", text)
    return text.replace("{|", " ").replace("|}", " ").replace(" | ", " ").replace("*", " ")


def words(text: str) -> int:
    return len(plain(text).split())


def blocks(text: str) -> int:
    return sum(1 for b in text.split("\n\n") if b.strip())


def citations(body: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"\[\^([^\]]+)\]", body)))


def links(text: str, mention=None) -> int:
    """Links in a run of source text: written by hand, or made by the builder."""
    hand = len(re.findall(r"\[\[[^\]]+\]\]", text))
    return hand + (len(mention.findall(plain(text))) if mention else 0)


# ── the audit ──────────────────────────────────────────────────────────


@dataclass
class Finding:
    title: str
    cls: str
    missing: list[str] = field(default_factory=list)
    under: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        bits = []
        if self.missing:
            bits.append("missing " + ", ".join(self.missing))
        if self.under:
            bits.append("underweight " + ", ".join(self.under))
        return f"{self.title} [{self.cls}]: " + "; ".join(bits)


def _judge(s: Section, a, lead: str, sections: dict[str, str], cites: list[str], mention) -> tuple[bool, list[str]]:
    """Is this section there, and what is wrong with it. A section that is not there is only missing, never also underweight."""
    if s.kind == "see":
        if not a.see:
            return False, []
        want = s.want("entries")
        return True, ([] if len(a.see) >= want else [f"See also ({len(a.see)} of {want} entries)"])
    if s.kind == "references":
        if not cites:
            return False, []
        want = s.want("cites")
        return True, ([] if len(cites) >= want else [f"References ({len(cites)} of {want} citations)"])
    text = lead if s.kind == "lead" else sections.get(s.name, "")
    if not text.strip():
        return False, []
    under = []
    if words(text) < s.min_words:
        under.append(f"{s.name} ({words(text)} of {s.min_words} words)")
    for token in s.needs:
        key = token.partition(":")[0]
        if key == "link" and not links(text, mention):
            under.append(f"{s.name} (no link)")
        elif key == "table" and "{|" not in text:
            under.append(f"{s.name} (no table)")
        elif key == "cards" and "<<cards:" not in text:
            under.append(f"{s.name} (no cards)")
        elif key == "blocks" and blocks(text) < s.want("blocks"):
            under.append(f"{s.name} ({blocks(text)} of {s.want('blocks')} blocks)")
    return True, under


def audit(articles, classes: dict[str, str], mention=None, required_only: bool = True) -> list[Finding]:
    """Every article against its class skeleton, one Finding per article that falls short.

    Required sections are what "done" means, so they are what is reported by
    default. The per-class counts cover the optional sections as well.
    """
    out = []
    for a in articles:
        cls = classes[a.title]
        lead, sections = split(a.body)
        cites = citations(a.body)
        missing, under = [], []
        for s in SKELETONS.get(cls, []):
            if required_only and not s.required:
                continue
            here, wrong = _judge(s, a, lead, sections, cites, mention)
            if not here:
                missing.append(s.name)
            under += wrong
        if missing or under:
            out.append(Finding(a.title, cls, missing, under))
    return out


def counts(articles, classes: dict[str, str], mention=None) -> dict[str, dict]:
    """Per class: how many articles it has, how many carry every required section, and section by section how many pass."""
    by_class: dict[str, list] = defaultdict(list)
    for a in articles:
        by_class[classes[a.title]].append(a)
    out = {}
    for cls in [c for c in CLASS_ORDER if c in SKELETONS or c in by_class]:
        group = by_class.get(cls, [])
        have = {s.name: 0 for s in SKELETONS.get(cls, [])}
        complete = 0
        for a in group:
            lead, sections = split(a.body)
            cites = citations(a.body)
            ok = True
            for s in SKELETONS.get(cls, []):
                here, wrong = _judge(s, a, lead, sections, cites, mention)
                if here and not wrong:
                    have[s.name] += 1
                elif s.required:
                    ok = False
            complete += ok
        out[cls] = {
            "label": CLASS_LABELS.get(cls, cls),
            "articles": len(group),
            "complete": complete,
            "sections": [{"name": s.name, "kind": s.kind, "required": s.required, "min_words": s.min_words,
                          "needs": list(s.needs), "note": s.note, "have": have[s.name]} for s in SKELETONS.get(cls, [])],
        }
    return out


def report(articles, classes: dict[str, str], mention=None, per_article: bool = True, cls: str = "") -> str:
    """The whole audit as text: what is missing, per article and per class."""
    articles = list(articles)
    found = audit(articles, classes, mention)
    by_class = counts(articles, classes, mention)
    total = len(articles)
    clean = total - len(found)
    out = [f"Mysticism Wiki - skeleton audit",
           f"{total} articles, {len(SKELETONS)} classes, {clean} carrying every required section", ""]
    shown = [c for c in by_class if not cls or c == cls]
    out.append("per class")
    for c in shown:
        d = by_class[c]
        out.append(f"  {d['label']} ({c})".ljust(42) + f"{d['articles']:>4} articles {d['complete']:>4} complete")
    for c in shown:
        d = by_class[c]
        out += ["", f"{d['label']} ({c}): {d['articles']} articles, {d['complete']} complete"]
        for s in d["sections"]:
            need = "required" if s["required"] else "optional"
            test = f", min {s['min_words']} words" if s["min_words"] else ""
            test += ("" if not s["needs"] else ", " + " ".join(s["needs"]))
            out.append(f"    {s['name']}".ljust(30) + f"{s['have']:>4}/{d['articles']:<4} {need}{test}")
    if per_article:
        lines = [str(f) for f in found if not cls or f.cls == cls]
        out += ["", f"articles falling short ({len(lines)} of {total})"]
        out += ["    " + line for line in lines]
    return "\n".join(out)


def as_json(articles, classes: dict[str, str], mention=None) -> str:
    articles = list(articles)
    found = audit(articles, classes, mention)
    return json.dumps({
        "articles": len(articles),
        "classes": counts(articles, classes, mention),
        "findings": [{"title": f.title, "class": f.cls, "missing": f.missing, "underweight": f.under} for f in found],
    }, indent=1, ensure_ascii=False)


# ── running it on its own ──────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m sephiroth.encyclopedia.audit", description="Report what each article is missing, class by class.")
    p.add_argument("--class", dest="cls", default="", choices=[""] + list(CLASS_LABELS), help="only this class")
    p.add_argument("--summary", action="store_true", help="totals per class, no per-article lines")
    p.add_argument("--json", action="store_true", help="the same audit as JSON")
    p.add_argument("--strict", action="store_true", help="exit 1 if any required section is missing or underweight")
    args = p.parse_args(argv)
    from sephiroth.encyclopedia import Encyclopedia
    e = Encyclopedia()
    articles, classes = e.articles.values(), e.classes
    if args.json:
        print(as_json(articles, classes, e.mention))
    else:
        print(report(articles, classes, e.mention, per_article=not args.summary, cls=args.cls))
    if args.strict:
        return 1 if [f for f in audit(articles, classes, e.mention) if not args.cls or f.cls == args.cls] else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
