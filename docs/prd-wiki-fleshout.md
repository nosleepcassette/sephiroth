# PRD: fleshing out the Mysticism Wiki

Date: 2026-12-29 · Author: wizvoice (with kit) · Status: DRAFT for kit's red-lines
Companion docs: `docs/wiki-handoff.md` (how the wiki works, cold-start), `docs/cassette-help-plan.md` (hosting).

## The problem, in one line

The wiki has 340 real articles (329 live), but the load-bearing ones are hollow: the four
classical-element articles are ~220 characters each while 17–19 other articles point at them,
and eleven People stubs (Ptolemy, Hermes Trismegistus, Baal Shem Tov…) are cited as
authorities by the astrology and tarot-history articles while having one paragraph or less.
Kit's words: "all the articles are so bare bones" — and the site could stand to be slightly,
and only slightly, more Wikipedia-esque.

## What this PRD is not

Not a rewrite of the voice (§8 of the handoff doc is law: dry, encyclopedic, who-decided-this
provenance). Not a growth race — one deep article beats three thin ones. Not a platform
migration — GitHub Pages + Cloudflare stays.

## MVP (phase 1 — the holes that hurt)

1. **Element hubs** — expand `Fire/Water/Air/Earth (classical element)`: element → suit →
   world → temperament → triplicity → alchemical stage, with `(astrology)`/`(golden-dawn)`/
   `(history)` provenance tags. The audit calls this the highest value per hour in the wiki.
2. **People stubs** — one real paragraph each (dates, what they actually did, what they are
   wrongly credited with) plus `see:` lists for: Ptolemy, Hermes Trismegistus, Baal Shem Tov,
   Isaac the Blind, Nathan of Gaza, Moses de León, Moina Mathers, William Wynn Westcott,
   Etteilla, Comte de Mellet, Pico della Mirandola.
3. **Cross-link floor** — `see:` lists for the most-linked pages that lack them (259 articles
   have none; start with `Ein Sof`, `Adam Kadmon`, `Natal chart`, `Ascendant`, the elements,
   the People stubs). Cheapest orphan-proofing there is.

**MVP exit:** every article cited as an authority has a real paragraph; no hub article under
~120 words; `--check` clean; tests green.

## Phase 2 — structure (Wikipedia-esque, slightly)

Deliberately short list. It should read as "the same wiki, dressed better":

- **Section skeleton** for long articles: lead → History/Origins → Description → See also →
  References. No forced headings on short definitional articles.
- **Stub banner**: articles under a length floor get a one-line "This article is a stub. You
  can help by—" no. No calls to action (no accounts, no editing). Just "This article is a
  stub." rendered from a `stub: yes` front-matter flag or a measured length, plus a
  `Category Stubs` page so the thin spots are findable.
- **Hatnotes**: for genuinely confusable pairs (`Pardes (legend)` vs orchard-legend citations,
  `Numbers` vs `Numbers in tarot`), a one-line italic "This article is about X. For Y, see
  [[Z]]." under the title.
- **About page** (`About_the_wiki`): what this is, whose it is ("from kit, with love"), and
  the public-domain status of the card images.
- **ASCII card art**: render the 78 card scans through imagewalker (the tool inside the
  skinwalker repo, currently private) and swap them into `images/`. Only then does the
  footer credit ASCII-Walker and link the repo (public by then).
- **Index upgrades**: per-category article counts already exist; add "featured"/"start" quality
  tiers only if kit wants them (open question 3).

## Phase 3 — content growth (only after MVP)

- `Learning I Ching` as the third course (the audit notes 64 hexagram articles already exist
  with no course — the spine is cheap to build on).
- Per-number pages via a `tables/numbers.tsv` generator — **two or three deep pages first**
  (7, 12, 22), never eight stubs (handoff §11.4).
- Kabbalah practice counterpart: a pathworking lesson pointing at the existing `sefirot`
  CLI drill. No second JS widget (handoff §11.8).
- Category cleanup: Buddhism/Islamic mysticism singleton categories (handoff §11.7).

## Non-goals (hard)

- No accounts, editing, talk pages, or user-generated anything.
- No second interactive widget; the practice reader stays the only one.
- No X/social posting, no cassette-today changes, no automation contact.
- No unverifiable citations: the verification queue (handoff §11.9–10) is flag-don't-fabricate;
  verification needs real books and is kit's superpower, not an agent's.

## Success criteria (all measured)

- `sefirot wiki --check`: zero problems. `pytest`: 66+ green.
- 0 articles with <1 inbound link that aren't course/index-listed.
- Every "authority" article ≥ 1 real paragraph + `see:` list.
- Live wiki.cassette.help matches local build (article count + footer), verified by curl.
- Footer reads exactly: "from kit, with love. Card illustrations are in the public domain."

## Open questions for kit (red-line these)

1. ~~**Footer final wording**~~ — resolved 2026-12-29, final: "from kit, with love. The
   card illustrations are the 1909 Rider–Waite tarot deck, in the public domain." Kit
   briefly wanted an ASCII-Walker credit, then confirmed the site has always served the
   1909 scans and the ASCII memory was a mix-up — no ASCII credit, no art swap.
2. **Publish cadence** — deploy per finished phase, or one big deploy at the end? (Publish
   script `tools/publish_wiki.sh` is ready; one run does check → build → privacy gate →
   push → live verify.)
3. **Quality tiers on the index** — want featured/stub badges visible, or keep the index
   flat and quiet?
4. **Third course** — I Ching now, or after the MVP holes are filled?

## Handoff to Weave (execution contract)

- `docs/wiki-handoff.md` remains the cold-start artifact; this PRD adds the what, it has the
  how. Read both before touching anything.
- alog discipline: `alog add --who <you> --project wiki --tag sephiroth-<topic>` at start,
  finish, and every handoff point. Check `alog now` before holding any file.
- Commit rule (handoff §13): the wiki-session work + footer change may be committed together
  when kit approves deploy; the v0.5 TUI/natal stream (README.md, pyproject.toml, cli.py,
  data/*.json, natal_teaching.py) stays uncommitted and untouched.
- Deploy rule: `tools/publish_wiki.sh` only, and verify the public artifact after (the script
  does; never trust a successful push as publication).
- Update `docs/wiki-handoff.md` in the same session that changes how the wiki works.
