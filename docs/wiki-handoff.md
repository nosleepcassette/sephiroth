# Wiki handoff guide

This document is the handoff artifact for the Mysticism Wiki. It is written so that any model or agent can take over the work cold, with no memory of any prior conversation. If this document and the code disagree, the code is right and this document is stale; fix the document.

Last updated: 2026-12-29. State at handoff: 340 encyclopedia articles, build and all 75 tests passing, `sefirot wiki --check` reports nothing broken, and the skeleton audit (new; §7) reports 31 of 340 articles carrying every required section — red on purpose, it is the phase-2 work list.

---

## 1. The two systems, and the one rule about them

The project ships two separate web outputs. Do not conflate them.

| | Mysticism Wiki (the encyclopedia) | Stories scroll (the SPA) |
|---|---|---|
| Source | `src/sephiroth/encyclopedia/` (articles, tables, images, static) | `src/sephiroth/data/wiki/*.md` (169 files) |
| Builder | `encyclopedia.build()` in `src/sephiroth/encyclopedia/__init__.py` | `wiki.build()` in `src/sephiroth/wiki.py` |
| Output | `~/.local/share/sephiroth/wiki/wiki/` (~9.5 MB static HTML) | `~/.local/share/sephiroth/wiki/` (root `index.html` + app shell) |
| Front matter | `title / category / short / also / see / wikipedia / box` | `id / title / kind / also` |
| Provenance style | `[^key]` footnotes resolving against `tables/sources.tsv`, plus inline parenthetical tags | `## Why` sections: `[[link]] (tag): reason` |
| Command | `sefirot wiki --build` builds both; encyclopedia is the second half | same command |

Everything in this guide is about the encyclopedia unless it says otherwise. The stories scroll is a different app with a different voice (terse, second-person, Why-sections with parenthetical provenance tags like `(jewish)`). Do not "fix" one with the conventions of the other. If a task is ambiguous about which system it means, ask.

## 2. Quick start

```sh
cd ~/dev/sephiroth
.venv/bin/sefirot wiki --check     # dead links, unknown sources, slug collisions, orphan pages
.venv/bin/python -m sephiroth.encyclopedia.audit --summary   # how far each class is from its skeleton
.venv/bin/sefirot wiki --build     # rebuild both sites, print output paths
.venv/bin/python -m pytest -q      # 75 tests, ~15 s
```

`sefirot` and `sephiroth` are the same entry point (`sephiroth.cli:main`, declared in `pyproject.toml`). If the venv is missing or stale: `uv sync` then use `uv run sefirot ...`. There is no global install; always use `.venv/bin/` or `uv run`.

The check command exits 1 if anything is broken. Run it before and after every editing session. The build writes to `~/.local/share/sephiroth/wiki/` (SITE_DIR in `src/sephiroth/wiki.py`); the encyclopedia lands in the `wiki/` subdirectory. Both outputs are generated; never hand-edit files under `~/.local/share/sephiroth/`.

## 3. Project layout

```
~/dev/sephiroth/
├── pyproject.toml            # entry points, package data globs (articles/*.md, tables/*.tsv, images/*.jpg, static/*)
├── BUILD_PLAN.md, BUILD_SPEC.md   # project history; BUILD_SPEC describes the TUI, not the wiki
├── docs/                     # this guide lives here
├── src/sephiroth/
│   ├── cli.py                # `sefirot wiki [--build|--serve|--check]` is around line 484
│   ├── wiki.py               # stories scroll builder + SITE_DIR
│   ├── tree.py               # Tree of Life data model (SEPHIROTH, PATHS from data/*.json)
│   ├── data/                 # JSON for the TUI/apps + wiki/ (the stories scroll; hands off)
│   └── encyclopedia/
│       ├── __init__.py       # THE builder: Article dataclass, table-driven article generators,
│       │                     #   link resolver, page templates, build()
│       ├── skeletons.py      # the skeleton spec and the linter that audits every article against it
│       ├── audit.py          # runs the linter on its own: python -m sephiroth.encyclopedia.audit
│       ├── articles/*.md     # 157 hand-written articles (one file per article)
│       ├── extras/*.md       # extra body text merged onto table-generated articles
│       ├── tables/*.tsv      # facts that repeat (see §7)
│       ├── images/           # 78 Rider–Waite-Smith card scans, 1909, public domain
│       └── static/           # style.css, wiki.js, sw.js, icon.svg, manifest.json, touch.png
└── tests/
    ├── test_encyclopedia.py  # the wiki's contract; read it before editing the builder
    ├── test_wiki.py          # stories scroll + CLI
    └── test_tree_and_drill.py
```

Package data is globbed in `pyproject.toml` under `[tool.setuptools.package-data]`. New files inside `articles/`, `tables/`, `images/`, `static/`, or `extras/` are picked up automatically; a new top-level directory under `encyclopedia/` is not.

## 4. How to add an article

Create `src/sephiroth/encyclopedia/articles/My_Article.md`. Filename is arbitrary (it becomes the slug via the title, not the filename), but convention is Title_Case_With_Underscores.md. The file is front matter between `---` fences, then the body.

```markdown
---
title: Article Title
category: Kabbalah
short: One line, what it is. Shown in listings and search results.
also: alt name, alternate spelling, plural forms
see: Other Article; Another One
wikipedia: Existing_Wikipedia_Page
box: Infobox key: value
box: Another key: another value
---

Opening paragraph. Says what the subject is, plainly, in the first sentence.
The subject's name is bolded automatically on first use in the body.

## Section

Body text. [[Link]] to another article. [[Other Link|different words]] for a
custom anchor. A citation like this:[^scholem-kabbalah] resolves against
tables/sources.tsv.

{|
Key | Value with [[links]] allowed
Key | Value
|}

<<cards: The Fool (tarot card); The Magician (tarot card)>>
```

Front matter rules, enforced by `read_article()` and the tests:

- `title` — required. Must be unique across all articles (written and table-generated). The slug is derived from it: NFKD-normalize, drop accents, non-alphanumerics except `()` and `-` become `_`. Two articles whose titles slug to the same name are a build-breaking collision, caught by `problems()`.
- `category` — required. Free text; each distinct category gets an auto-generated `Category X` page and appears in the index's category list. Existing categories are the vocabulary; invent a new one only when nothing fits, and reuse the spelling exactly (`Learning tarot`, `Learning Kabbalah`, `Numbers`, `Kabbalah`, `Sefirot`, `Tarot`, `Major Arcana`, `Wands`/`Cups`/`Swords`/`Pentacles`, `Hebrew letters`, `Astrology`, `People`, `Texts`, `Western esotericism`, `Hexagrams`, `I Ching`, `Chinese philosophy`, `Mysticism`, `Buddhism`, `Islamic mysticism`, `Places`).
- `short` — required, non-empty (a test enforces this for every article). One line, noun phrase, no period needed. It is the search-result subtitle and the listing description.
- `also` — comma-separated search aliases. Used by `search.json` and the client-side fuzzy search. Include plurals, alternate spellings (sephiroth/sephirot), abbreviations. Do NOT put another article's exact title here; that hijacks its search.
- `see` — semicolon-separated article titles for the "See also" block. Every title must exist; a bad one is a broken-link report.
- `wikipedia` — the Wikipedia page title, only if such a page exists. Renders as an external link.
- `box` — repeatable, `Key: Value` lines for the infobox. Values may contain `[[links]]`.

Body rules:

- The body must not start with `#` or `{|` (test-enforced): open with a prose paragraph.
- `## Heading` becomes an `<h2>` with a slug id; three or more headings produce a contents nav. Heading ids must be unique within the page (test-enforced), so do not repeat a heading name inside one article.
- Blank-line-separated blocks. A block starting `{|` and ending `|}` is a two-column table; rows are `Key | Value`.
- `*italics*` only. There is no bold syntax in source (the lead bolding is automatic), no headings deeper than `##`, no lists except the `{| |}` tables. Keep to this; the renderer knows nothing else.
- Directives, each on its own block: `<<cards: Title; Title>>` embeds card images (titles must be card articles with pictures); `<<spread: three>>`, `<<spread: five>>`, `<<spread: celtic>>` draw spread diagrams (supported kinds are in `_spread()` in `__init__.py`; adding a kind means editing that dict plus `.static/style.css`); `<<practice>>` embeds the interactive practice reader (one per page, needs `deck.json`, only works from the built site).
- Citations: `[^key]` where key exists in `tables/sources.tsv`. Unknown keys are reported as broken. A citation renders as a numbered footnote and the full citation appears in a References section. Cite on first use; repeated keys are fine.

## 5. Linking rules (read before writing prose)

The builder auto-links: the first mention in each article of any known term becomes a link, without you writing `[[...]]`. Known terms are article names (minus any trailing `(disambiguator)`), plus the `MENTIONS` dict in `__init__.py`, plus lowercase variants of names listed in `SMALL_OK`.

Three escape hatches, all in `__init__.py`:

- `TOO_COMMON` — titles that are ordinary words ("Strength", "Justice", "Numbers", "He", "Fire"...). These never auto-link; they only link when a writer writes `[[Title]]` by hand. If a new article's title is a common word or phrase, add it here or every article on earth will start linking it.
- `SMALL_OK` — names whose lowercase form should also auto-link ("Gematria", "Tarot", "Zodiac"...).
- `MENTIONS` — phrase-to-article aliases ("Tree of Life" → "Tree of Life (Kabbalah)", "decans" → "Decan").

Consequences:

- Every article must be linked from at least one other article or `problems()` reports "nothing links here". New articles need an inbound link from day one: add it to a `see:` list, write a `[[link]]` in a related article, or add the article to a course/index list (§6). The front page's `lessons`, `kabbalah_lessons`, and `main_topics` lists in `build()` are hard-coded title lists — a new course lesson or main topic must be added there or it will be an orphan and invisible.
- Hand-written `[[links]]` win over auto-linking: a term already used via `[[...]]` is not auto-linked again in that article.
- Article titles with parentheses (`He (letter)`, `Fire (classical element)`) link by their bare name in auto-linking; write `[[He (letter)]]` for the manual form.
- `problems()` is the oracle: dead links, unknown citation keys, slug collisions, orphans. Run `sefirot wiki --check` after every batch of edits.

## 6. Courses and lessons

Two courses exist, both as plain articles, both hard-listed on the front page:

- **Tarot course** — category `Learning tarot` (9 articles): `Learning tarot` (the hub: order of study, method, practice, pace, stuck-doctor, next steps), `Suits in tarot`, `Numbers in tarot`, `Court cards (tarot)`, `Fool's Journey`, `Tarot spreads`, `Reading tarot for another person`, `Practice reading`. The hub's `{| |}` "Order of study" table is the syllabus; lessons are numbered in their `short:` ("Lesson 2: ...").
- **Kabbalah course** — category `Learning Kabbalah` (9 articles, added 2026-12-28): `Learning Kabbalah` (hub), `The story of the breaking`, `The ten sefirot`, `The three pillars`, `The four worlds`, `The Hebrew letters`, `The thirty-two paths`, `Counting the letters`, `Kabbalah and tarot`. Same structure: hub with an order-of-study table, each lesson ends with "Next, [[...]]".

To add a lesson: write the article (category matching the course), number it in `short:`, link it from the hub's order-of-study table, link the hub from its `see:`, link it from one related reference article, and add the exact title to the `lessons` or `kabbalah_lessons` list in `build()` (`__init__.py`, near the end). Then `--check` and `--build`.

Course design rules, as established: lessons teach in dependency order; every lesson opens by saying what the idea is and who decided it; every lesson links forward and back; the tarot course's goal is a person who can read for another person within two or three months (see `Learning tarot` → "How fast it goes"), not a scholar. The Kabbalah course's goal is understanding which correspondences are Jewish, which are astrological, and which are Golden Dawn (London, 1888+); that provenance question is the course's spine.

## 7. Fact tables

`tables/*.tsv`, tab-separated, first line is the header. Current tables:

- `majors.tsv` (22), `minors.tsv` (56), `letters.tsv` (22), `signs.tsv` (12), `planets.tsv` (7), `hexagrams.tsv` (64), `trigrams.tsv` (8) — these drive the table-generated articles (`major_articles()`, `minor_articles()`, etc. in `__init__.py`). One row per article; the generators compose lead, Description, Interpretation, Correspondences sections from the row plus `tree.py` data (PATHS, SEPHIROTH). Editing a row changes the generated article; you cannot edit a generated article's body directly except through `extras/`.
- `sources.tsv` — `key <TAB> citation`. Every `[^key]` in any article must have a row. Citations are real books, italicized with `*...*`. Add a row before citing; the check command reports unknown keys.
- `facts.tsv` — `about <TAB> fact` for the "Did you know" boxes. `about` must be an existing article title and the fact must contain `[[about]]` or `[[about|...]]` (test-enforced). Facts appear on the article page and, randomly, on the front page.

To extend: add or edit rows, keep the column order, keep tabs literal (no spaces around them). To add a whole new table family: add the `.tsv`, write a generator function in `__init__.py` modeled on `letter_articles()`, call it in `Encyclopedia.__init__` where `made = major_articles() + ...`, and add a test in `test_encyclopedia.py` if the family has invariants worth locking.

`extras/*.md` merges additional body text onto a table-generated article: filename = the generated article's title, same front matter minus title, body is appended. Currently used for `The High Priestess (tarot card)`.

### Skeletons: what each class of article has to carry

Added 2026-12-29 (PRD v3, phase 1). `tables/skeletons.tsv` is the whole spec and
`encyclopedia/skeletons.py` is the linter that reads it. One row per section:

```
class <TAB> section <TAB> kind <TAB> need <TAB> min_words <TAB> needs <TAB> note
```

- `class` — `major`, `pip`, `court`, `sign`, `planet`, `aspect`, `hexagram`,
  `letter`, `sefirah`, `people`, `lesson`, `practice`, `concept`. The builder
  gives every article its class by itself (`skeletons.classify`, fed by `TABLES`
  in `__init__.py`): the majors table; suit and number (pips 1–10, courts
  Page–Knight–Queen–King); the hexagram, letter, sign and planet tables; the ten
  sefirot names; an `Aspect` title in the Astrology category; the `People`
  category; any `Learning ...` category (so a third course is a lesson class the
  day it exists); and `Practice and application`. Everything else is a
  `concept`. Nothing is hand-tagged, so a new article is classified the moment
  it exists.
- `kind` — `lead` (the text before the first `## `), `section` (a `## ` heading
  of that name), `see` (the article's `see:` list), `references` (the `[^key]`
  footnotes in the body).
- `need` — `required` or `optional`. Required is what "done" means. Which is
  which is a judgement call, not a measurement: a section other pages lean on is
  required, one nothing leans on stays optional. Kit owns this column.
- `min_words` — the least a lead or section row may say. `see` and `references`
  rows leave it 0 and use `entries:`/`cites:` instead.
- `needs` — content tests, comma separated: `link` (names another article, by
  hand or automatically), `table` (`{| |}`), `cards` (`<<cards: ...>>`),
  `blocks:N` (N paragraph blocks), `entries:N` (N `see:` entries), `cites:N`
  (N different footnotes).
- `note` — what the section has to carry, for whoever writes it.

Read it with:

```sh
.venv/bin/python -m sephiroth.encyclopedia.audit                  # per class and per article
.venv/bin/python -m sephiroth.encyclopedia.audit --summary        # class totals only
.venv/bin/python -m sephiroth.encyclopedia.audit --class major    # one class
.venv/bin/python -m sephiroth.encyclopedia.audit --json           # numbers for anything else
.venv/bin/python -m sephiroth.encyclopedia.audit --strict         # exit 1 while anything required is missing
```

In the library: `Encyclopedia.class_of(title)`, `.skeleton_findings()` (one line
per article that falls short of a required section) and `.skeleton_report()`.
Only required sections are reported per article; the per-class table counts the
optional ones too, so `Life` on a People page shows up as a number without
making the page "not done".

**It is red on purpose.** On 2026-12-29 the audit says 31 of 340 articles carry
every required section, and no major, pip, court, letter, sign, planet, aspect,
lesson or hexagram does: the skeletons name the sections PRD v3 asks for
(Iconography, Upright, Reversed, Mythic thread, In spreads for the trumps;
Judgment, Image, Lines, Pairs and inversions, In divination for the hexagrams)
and the pages still carry Description / Interpretation / Correspondences. The
audit is the work list for phases 2 to 5 and the number that says how far along
they are. Do not make it green by weakening the spec.

#### Wiring the audit into `sefirot wiki --check`

Not done yet, deliberately: that command lives in `src/sephiroth/cli.py`, which
is part of the uncommitted v0.5 working tree (§10), so the audit is run through
`python -m` instead. When `cli.py` is free, in the `--check` branch of
`wiki_command`, after `bad += e.problems()`:

```python
audit = e.skeleton_findings()
click.echo("\n".join(audit) or f"skeletons: every article carries its required sections.")
```

Printed, not added to `bad`: the exit code has to stay 0 so
`tools/publish_wiki.sh` — which refuses to publish a tree whose `--check` is
not clean — can still deploy one finished section while later ones are red.

## 8. Voice and provenance rules

Kit is particular. The encyclopedia voice, established across all 340 articles:

- Dry, encyclopedic, neutral. No flowery prose, no poetry, no wise-elder voice, no emoji, no rhetorical questions, no lists for the sake of lists.
- Every article opens by saying what the subject is, in the first sentence, plainly.
- Every non-obvious claim says WHO decided it. Two mechanisms, used together:
  1. `[^key]` footnotes to real books in `tables/sources.tsv` (Scholem, Kaplan, Regardie, Waite, Pollack, Idel, Fine, Howe, DDD...). Cite the scholarly consensus and the primary tradition, not vague "ancient sources".
  2. Inline parenthetical provenance tags where a sentence or table row states an attribution: `(jewish)`, `(astrology)`, `(golden-dawn)`, `(history)`, `(sefer-yetzirah)`, `(kabbalistic)`, `(pollack)`. These name the decider: the Hebrew books, old astrology, or the guys in London in 1888.
- Hedge visibly rather than assert when uncertain: "commonly", "writers differ on the details", "the dating remains disputed", "no historical connection has been found". Never smooth over a disagreement in the sources; note it.
- Public-domain mysticism and original writing only. Card images are the 1909 Rider–Waite-Smith scans (public domain). Do not quote copyrighted modern decks' artwork or modern books' text beyond short cited quotations.
- The footer used to disclose that sources were cited from memory; kit removed that disclosure on 2026-12-29. The footer now reads, exactly: "from kit, with love. The card illustrations are the 1909 Rider–Waite tarot deck, in the public domain." Do not rephrase it, and do not re-add the citation warning unless she asks. Settled the same night: the cards stay as the 1909 scans (78 JPGs in `images/`) — kit had briefly believed the site used ASCII renders via ASCII-Walker/imagewalker, then confirmed that was a mix-up; do not swap the art style or add an ASCII credit unless she asks. The prose rules below still stand. When you verify a citation against the real book, that is a gift to the next reader — note it in the commit or the handoff.

## 9. Privacy rules (hard)

- `~/.config/azimuth/` is PRIVATE (talks, kit.md, az.md, yard.md, and anything else under it). Do not read it, copy from it, reference it, or include anything from it in wiki content, tests, or this guide. The wiki is public-domain mysticism plus original writing, full stop.
- `~/atlas/readings/teach/` holds kit's tarot study material — TWO documents per card: `*-deep-dive.md` (78 files, GENERIC — kit approved these as wiki source material on 2026-12-29: pull from them freely and go deep; they are the card pages' content backbone) and `*-personal-dive.md` (PRIVATE — never copy, quote, or reference these; they are the personal system, not wiki material). `progress.json` and anything else in that folder: treat as private unless kit says otherwise.
- No secrets, credentials, tokens, or personal data in any wiki file, test, table, or doc. Do not commit or print them.
- ~~Do not `git push`, deploy, or publish.~~ STRUCK by kit, 2026-12-29: deploying is allowed and expected — incrementally, per completed section, with kit reviewing each push (see the PRD's deploy cadence). The wiki stream is committed (branch `teach`, b3e7fc1, on origin) and the site is deployed at wiki.cassette.help. STILL IN FORCE: do not modify `~/dev/cassette-today`, any launchd job, cron, or automation runtime, and do not push or touch anything outside this wiki project without kit's word.

## 10. What NOT to touch

- `src/sephiroth/data/wiki/*.md` — the stories scroll (169 files). Separate app, separate voice, separate front matter. Leave alone unless a task clearly requires it.
- `ref/treeoflife.txt` and the `treeoflife-*.txt` overlays — canonical hand-formatted tree art (BUILD_PLAN marks the base immutable).
- Generated output under `~/.local/share/sephiroth/` — rebuilt by `sefirot wiki --build`, never edited.
- `src/sephiroth/data/*.json` (sephiroth, paths, letters, lessons, correspondences, ...) — these feed the TUI, the drill, and the table generators' PATHS/SEPHIROTH data. Changing them changes the TUI and the generated articles' correspondences at once. The working tree currently has uncommitted modifications to several of these plus `cli.py`, `README.md`, `pyproject.toml`, `natal_teaching.py` that predate the wiki work (they belong to the v0.5 TUI/natal work). Do not revert them, do not commit them without asking, and do not assume they are yours.
- `src/sephiroth/cli.py` — the `sefirot wiki` command lives here and is part of that same uncommitted pile: `b3e7fc1` committed the encyclopedia but not the command that drives it (the `drill` command was added to the file in the same uncommitted change). So the skeleton audit is run with `python -m sephiroth.encyclopedia.audit` (§7) rather than through `--check`; wiring it into `--check` means editing a file that belongs to the v0.5 stream, which is kit's call, not an agent's.
- The test suite's hard numbers: 22 majors, 64 hexagrams, 14 per suit, 22 letters, 78-card deck.json, sefirah spelling totals (Kether 620, Chokhmah 73, Binah 67, Chesed 72, Geburah 216, Tiphareth 1081, Netzach 148, Hod 15, Yesod 80, Malkuth 496). These are invariants, tested. If a change legitimately breaks one, the test is the place to argue with, and kit should know.

## 11. Gap list (audit of 2026-12-28, prioritized)

The skeleton audit (§7) is now the live version of this list: it measures every
article against its class skeleton, per article and per class, and it is what
"done" means from here. What follows is the 2026-12-28 audit, kept for the
reasoning and for the things a skeleton cannot see (categories, sources,
verification).

Audit method: `Encyclopedia()` introspection — plain-body length, inbound-link counts, citation coverage, see-list coverage, category census. All numbers below are measured, not guessed.

**P1 — load-bearing but thin.**
1. The four classical-element articles (`Fire/Water/Air/Earth (classical element)`) are ~220 characters each yet have 17–19 inbound links: they are hubs (suits, worlds, GD tables, decans all point at them) and they are nearly empty. Expand each: element → suit → world → temperament → triplicity → alchemical stage, with `(astrology)`/`(golden-dawn)`/`(history)` tags. Highest value per hour in the whole wiki.
2. One-inbound-link People stubs that other articles cite as authority: `Ptolemy`, `Hermes Trismegistus`, `Baal Shem Tov`, `Isaac the Blind`, `Nathan of Gaza`, `Moses de León`, `Moina Mathers`, `William Wynn Westcott`, `Etteilla`, `Comte de Mellet`, `Giovanni Pico della Mirandola`. Several are cited by `[^ptolemy]`/`[^gebelin]` across the astrology and tarot-history articles. Give each at least a real paragraph (dates, what they actually did, what they are wrongly credited with) and a `see:` list.
3. ~~Orphan-risk from the new courses~~ — DONE 2026-12-28: every course lesson now has 3+ inbound links via see-lists added to `Shevirat_ha-Kelim`, `Tzimtzum`, `Tikkun olam`, `Lurianic_Kabbalah`, `Isaac_Luria`, `Sefirot`, `Tree_of_Life_(Kabbalah)`, `Four_Worlds`, `Hebrew_alphabet`, `Sefer_Yetzirah`, `Gematria`, `Hermetic_Qabalah`, `Kabbalah`, `Numbers_in_tarot`, `Numerology`. Remaining thin-inbound pages are the P1.2 People stubs.

**P2 — structure and coverage.**
4. The Numbers section is 2 articles (`Numbers`, `Numbers in Kabbalah`) plus the existing `Numbers in tarot` lesson. If kit wants it deeper, the natural next articles are per-number pages (1, 3, 4, 7, 10, 22, 26, 231) or a `Numbers in astrology` page (7, 12, decans). If per-number pages multiply, introduce `tables/numbers.tsv` and a generator (§7) so the count/fact rows stay single-sourced. Do not create per-number pages speculatively; two or three deep pages beat eight stubs.
5. 87 articles carry no `[^citation]`. Many are definitional and fine; the historically load-bearing ones are not: `Alchemy`, `Gnosticism`, `Hasidism`, `Ibn Arabi`, `Cold reading`, `Cartomancy`, `Thelema`, `Hermeticism`, `Merkabah mysticism`, `Zohar`, `Pico`. Each wants at least one real source key added to `sources.tsv` and cited. This is the "footnotes cited from memory" weak spot (the footer no longer warns about it — kit's call, 2026-12-29) — the fix is verification against actual books, which requires access kit has or can get; flag rather than fabricate.
6. 259 articles have no `see:` list. Add them starting with the thinnest and most-linked pages (the element articles, the People stubs, `Ein Sof`, `Adam Kadmon`, `Natal chart`, `Ascendant`). `see:` lists are the cheapest cross-linking there is and they satisfy the orphan rule.
7. Category census oddities: `Buddhism` and `Islamic mysticism` have 1 article each (`Bardo`/`Bardo Thodol`; `Sufism`) while `People` holds Attar, Ibn Arabi, Rumi — consider whether Islamic-mysticism people should sit under a shared category or stay in `People` with strong `see:` lists. `I Ching` has 3 articles + 64 hexagrams + Bagua + King Wen; a `Learning I Ching` course is the obvious third course if kit wants one (the stories-scroll and BUILD_SPEC suggest interest).
8. The Kabbalah course has no practice counterpart to `Practice reading`. Options: a pathworking lesson (the `Pathworking` article and `data/pathworking.json` exist for the TUI), or a Hebrew-letter drill page that points at the `sefirot drill` CLI. Do not build a second JS widget without kit asking; the practice widget is the only interactive piece and it is shared.

**P3 — verification queue (check before quoting, per the footer's own warning).**
9. Citations added or relied on by the 2026-12-28 work that should be verified against physical/digital books when possible: the Sefer Yetzirah "ten and not nine, ten and not eleven" (1:1) and the 231-gates wheel (ch. 2, verified against Sefaria's text and footnote at handoff); the Bahir's ten-utterances-as-sefirot move (verified against secondary sources at handoff); Avot 5:1 "ten utterances"; Burkert 1972 for Pythagorean number doctrine; Waite 1911 for the Celtic Cross "ancient Celtic method" claim (pre-existing); Pollack for the Fool's Journey rows and the three-of-sevens scheme (pre-existing, `[^pollack]`).
10. `Numbers_in_Kabbalah` asserts the 72-letter name derives from three verses of Exodus 14 each of 72 letters — this matches the pre-existing `TOTALS["Chesed"]` note in `__init__.py`; verify the verse counting before it is quoted anywhere else.

## 12. Continuity principles

- This document is the "if this model dies, the work survives" artifact. When you finish a session that changes how the wiki works (new directive, new table, new course, new rule), update this file in the same session. A stale handoff is worse than none.
- Verify before reporting done: `--check` clean, `pytest` green, `--build` succeeds, the skeleton audit run for the class you worked on (`python -m sephiroth.encyclopedia.audit --class <class>`), and spot-check one new page's rendered HTML under `~/.local/share/sephiroth/wiki/wiki/`. "It should work" is not done.
- Quality over quantity, but kit wants genuine fleshing-out, not stub-swarm. One deep article beats three thin ones; the gap list above is ordered by that principle.
- The wiki's honesty features in the prose are load-bearing: the visible hedges and the provenance tags. Never remove them to make prose sound more confident. (The footer's cited-from-memory warning was removed at kit's decision, 2026-12-29.)
- When a source disagrees with another source, say both and say who decided each. The disagreement is usually the interesting part.
- Ask kit at most one clarifying question, and only when the answer changes what gets built. Otherwise pick the reading that best matches the existing 340 articles and note the choice in the handoff.

## 13. Working-tree state at handoff (2026-12-28)

Uncommitted changes made by the wiki session (local only; nothing committed, nothing pushed):

- New articles (11): `Numbers.md`, `Numbers_in_Kabbalah.md`, `Learning_Kabbalah.md`, `The_story_of_the_breaking.md`, `The_ten_sefirot.md`, `The_three_pillars.md`, `The_four_worlds.md`, `The_Hebrew_letters.md`, `The_thirty_two_paths.md`, `Counting_the_letters.md`, `Kabbalah_and_tarot.md`.
- Edited articles (6): `Learning_tarot.md` (pace/stuck/next-steps sections), `Numbers_in_tarot.md` (merged Kabbalah section), `Fools_Journey.md` (learn/letters/reading sections), `Suits_in_tarot.md` (practice section), `Tarot_spreads.md` (five-card spread), `Reading_tarot_for_another_person.md` (silence/familiar-faces/records sections).
- Code: `encyclopedia/__init__.py` (`TOO_COMMON` += "Numbers"; `kabbalah_lessons` + "Learn Kabbalah" index section; `main_topics` += Numbers, Hermetic Qabalah; `_spread` supports `five`), `static/style.css` (`.five` cross layout), `static/wiki.js` (Five-card cross in the practice widget), `tables/sources.tsv` (added `burkert`).
- Cross-links added to existing articles' `see:` lists (17 files, listed in §11 item 3).
- Pre-existing uncommitted changes NOT from this session (v0.5 TUI/natal work): `README.md`, `pyproject.toml`, `src/sephiroth/cli.py`, `src/sephiroth/data/*.json`, `src/sephiroth/natal_teaching.py`. Leave them; do not revert; do not commit without asking.

### The 2026-12-29 session (PRD v3 phase 1: the skeleton mechanism)

Committed on `teach` — only these files; the v0.5 pile above is untouched and
still uncommitted:

- `encyclopedia/tables/skeletons.tsv` — new: the skeleton spec, 13 classes, 81 section rows.
- `encyclopedia/skeletons.py` — new: reads the spec, `classify()` for class assignment, `audit()`, `counts()`, `report()`, `as_json()`, `main()`.
- `encyclopedia/audit.py` — new: `python -m sephiroth.encyclopedia.audit`.
- `encyclopedia/__init__.py` — `TABLES`, `self.classes`, `class_of()`, `skeleton_findings()`, `skeleton_report()`. `problems()` is unchanged, so `--check` and the publish gate behave exactly as before.
- `tests/test_skeletons.py` — new, 9 tests; the suite is 75 and green.
- this guide.

The build output is byte-identical before and after (`diff -rq` on
`~/.local/share/sephiroth/wiki`), so nothing on the site changed. Nothing was
deployed; `tools/publish_wiki.sh` was not run.

Open, and for kit: the audit is not wired into `sefirot wiki --check` yet (§7),
because that command lives in the frozen `cli.py`; and the `practice` class has
no articles and a provisional skeleton.
