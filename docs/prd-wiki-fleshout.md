# PRD v3: the Mysticism Wiki as a teaching tool

Date: 2026-12-29 · Author: wizvoice, from kit's direction · Status: v3 — intended as final; red-lines land here
Companion docs: `docs/wiki-handoff.md` (how the wiki works; kit is striking its rules as she reads — her word overrides),
`docs/cassette-help-plan.md` (hosting), `tools/publish_wiki.sh` (deploy), `~/atlas/readings/teach/` (card content source).

## What this wiki is for

One sentence: **an autodidactic teaching tool that teaches kit (and anyone) tarot, astrology,
and Kabbalah — and how to actually use them.** Not a reference museum of links: every page
teaches, every connection carries its own context, and the courses build a person who can
read for another person and hold a real conversation about the material.

The one-month goal, in kit's words: she can sit down and weave the narrative — explain why
the Major Arcana is the Fool's Journey, walk all 22 cards, and connect each one to the
secondary and tertiary material (element, letter, sefirah, suit) without notes. The wiki is
the instrument she studies from; the metric is whether it can teach her that.

## Priority order (v3's biggest change)

1. **Astrology and tarot — the flagship.** Both the section skeletons AND the lessons get
   built to the highest standard first. These are the two subjects kit wants at full depth —
   the ones she'll actually use and teach from.
2. **Kabbalah** — the existing course gets an application layer (see "Practice and
   application"); sefirah/letter pages follow the skeleton work.
3. **I Ching** — hexagram skeletons and the third course come after the flagship. The
   structure's already there (64 hexagram pages); it can wait its turn.
4. **People — deprioritized.** Still worth fleshing out eventually (they're cited as
   authorities), but they are not the point of the site and come last in the queue.

## The reinforcement rule (the pedagogy core)

**A link never travels alone.** Cross-references teach instead of just pointing. When the
Two of Cups mentions its sefirah, the sentence carries the re-teaching — "the Twos sit in
Chokhmah, the sephirah of raw outgoing force, which is why this card is about the first rush
of connection rather than settled love" — and the sefirah's page returns the favor:
"Chokhmah's tarot shadow is the Twos; in cups, that force arrives as..." Every connection
gets one clause of actual content at the site of the link, written better than that. The
existing pages say "this connects to X, X, X, X" with no context — that's the thing kit
wants dead. This is what turns an index into a curriculum: the reader who follows one link
already knows why it mattered. Every class skeleton carries this as a content standard.

## Skeletons per class (mechanism, restated plainly)

- **Skeletons live as data** (`tables/skeletons.tsv` or a builder dict): class → ordered
  sections, each `required` or `optional`, with a minimum-content test per section.
- **The builder assigns every article its class** from what it already knows (majors table,
  suit + number, hexagrams.tsv, letters.tsv, sefirot names, People category, else concept).
  No hand-tagging 340 files.
- **The linter audits skeletons.** `sefirot wiki --check` reports per article what's missing
  or underweight, per class. "Done" becomes a number, not a feeling.
- **Link weighting, in plain words:** if lots of other pages lean on a section (they cite
  Fire for the suit element), that section is required; if nothing leans on it, it stays
  optional. The wiki's own links decide what each page must carry. This can start as manual
  judgment and become automatic later — the linter is the part that matters first.

## The classes

- **Tarot card — Major Arcana (22).** Lead (number, Hebrew letter, astrological attribution,
  archetype) · Iconography (Pamela Colman Smith, 1909) · Upright · Reversed · Mythic thread ·
  In spreads · See also (with reinforcement clauses) · References.
  **Content source: `~/atlas/readings/teach/*-deep-dive.md` — the 78 generic dives, kit
  approved as source (2026-12-29); the `-personal-dive.md` files stay private.** These are
  already deep, well-written card studies; the job is adapting them to the skeleton, not
  writing from scratch.
- **Tarot card — Minor pips (40)** and **Courts (16)** — **courts are their own class**
  (kit confirmed). Pips: suit × number meaning · Upright · Reversed · In spreads · See also.
  Courts: the figure on the card · suit temperament · Upright · Reversed · Court dynamics ·
  See also. Deep-dives exist for all 78 cards.
- **Astrology: planets (7), signs (12), aspects.** Aspects join planets and signs as the
  third pillar — kit's call: aspects are the big shit a capital-A astrologer needs. Aspect
  pages (conjunction through opposition, plus the minors): angle, motion, quality, what the
  aspect does in a chart, famous pairings. The existing `Aspect (astrology)` article is the
  seed, not the ceiling. Table-driven like planets and signs, with real interpretive prose.
- **I Ching hexagram (64).** Lead (number, names, trigram pair) · Judgment · Image ·
  **Lines: FULL — all six line texts per hexagram** (kit delegated the depth call,
  2026-12-29: "the full I Ching, go for it") · Pairs and inversions · In divination ·
  See also. Line texts come from a public-domain translation (Legge 1899 or older) —
  source it, never fabricate; flag any line the source can't settle.
- **Hebrew letters (22) · Sefirot (10).** As specced in v2, with reinforcement clauses doing
  the teaching across the Kabbalah/tarot/astrology borders.
- **Practice and application (new class).** The gap kit named: the Kabbalah lesson tells a
  cool story — then what? Pages like "Kabbalah in everyday life", "Connecting to Ein Sof",
  "Tarot for yourself and for others", "Where mysticism becomes magic". This class is what
  makes the wiki a tool instead of a museum. A content-gap recheck runs under this lens once
  the skeletons land: what's missing for a learner trying to actually use this stuff.
- **People (~20).** Deprioritized; same skeleton as v2 when their turn comes.
- **Course lessons.** Objective · The lesson · Reinforcement links · Practice pointer ·
  Next lesson. Tarot and astrology lessons are flagship work; a Kabbalah application lesson
  set extends the existing course.

## Execution order

1. **Skeleton spec + builder class assignment + linter audit** — the mechanism, first.
2. **Tarot cards from the deep-dives** — 78 pages, content exists, adapt to skeleton, add
   reinforcement clauses. Highest volume-to-value ratio in the project.
3. **Astrology: aspects + planets + signs** skeletons and pages, then **astrology lessons**
   built robustly — the flagship's other half.
4. **Kabbalah application pages** + reinforcement passes across sefirot/letters/tarot.
5. **I Ching, then People** — after the flagship, in that order.

## Deploy cadence

Incremental, per completed section — one push when the I Ching section is done, not after
every article. Kit reviews each push. The handoff's deploy prohibition is struck
(2026-12-29); `tools/publish_wiki.sh` remains the only deploy path, and its live
verification (footer + article count) is the proof of publication.

## Weave

Model choice is Weave's entire job — send task types ("draft these 40 pip pages against the
skeleton", "verify these pages against the deep-dives and the sources"), let the router
pick. The PRD does not pick models. Kit reviews per-section results; agents never invent
facts; the generic deep-dives are the tarot content backbone.

## Named for later (out of scope now, recorded so Weave sees the direction)

- **Quizzes in the lessons** — test and refine knowledge, helpful feedback on wrong answers,
  never punishing.
- **The interactive teacher** — a model-backed tutor over the completed courses: generates
  questions from what you've studied, reads your zone of proximal development, tracks strong
  and weak areas, puts the right next thing in front of you, and offers different
  personalities and approaches (just-the-facts vs explain-it-in-your-own-words).
  Pedagogically grounded, not a chatbot bolted on. Kit decides when.
- **Visuals** — the wiki reads bare without images. FOUND 2026-12-29: full ASCII card
  renders exist at `~/atlas/readings/tarot-ascii/64/` — all 78 cards as .txt at 64 columns,
  with `render.py` and `backfill.py` right there (the render pipeline), plus a width
  experiment in `~/atlas/projects/tarot-ascii-sizes/`. Embedding them in the card pages
  (pre blocks, or a text/image toggle) is a kit-decided option — it would make an
  ASCII-Walker credit literally true. Beyond that: free/public-domain imagery, calculated
  charts and diagrams; nothing stolen, nothing paid for unless kit decides.

## Kit owns the rules

Handoff rules are defaults until kit strikes them; kit's word overrides, always. Struck so
far: the deploy prohibition; the teach-directory blanket ban (generic dives approved,
personal dives stay private). The floor that remains: provenance tags and visible hedges
(they're the voice, not bureaucracy); no stub-swarm (one deep article beats three thin
ones); no invented citations; no accounts or editing.

## Success criteria

- Skeleton audit green, class by class, in priority order: tarot, astrology, Kabbalah
  application, then the rest.
- The 78 card pages carry the depth of the generic deep-dives, in skeleton form, with
  reinforcement clauses.
- Astrology covers planets, signs, AND aspects; the astrology and tarot lessons are the
  strongest pages on the site.
- Content-gap recheck done from the learner's lens; application pages exist for tarot and
  Kabbalah.
- Deploys are per completed section, each reviewed by kit.
- The human metric: a month out, kit can weave the Fool's Journey out loud — all 22 cards,
  their letters, elements, and sefirot connections, without notes.

## Open questions

None. Resolved 2026-12-29: hexagram lines go FULL (all 64×6, public-domain source) — kit
delegated the call before bed. Everything else: see the resolved log below.

Resolved, for the record: footer wording final ("from kit, with love. The card
illustrations are the 1909 Rider–Waite tarot deck, in the public domain."); citation
disclosure removed at kit's decision, never re-add; ASCII swap dropped (mix-up); deploy
prohibition struck; teach-directory generic dives approved as source, personal dives stay
private; courts are their own class; exemplar gate dropped for now — the linter defines
done; model choice delegated to Weave routing; deploy cadence = per completed section with
kit review.

## Handoff to Weave (execution contract)

- `docs/wiki-handoff.md` stays the cold-start artifact (kit is editing its rules as she
  reads — obey the current file, not this summary). This PRD is the what; the handoff is
  the how.
- alog discipline: `alog add --who <you> --project wiki --tag sephiroth-<topic>` at start,
  finish, and every handoff point. Check `alog now` before holding any file.
- The wiki stream is committed: branch `teach`, commit b3e7fc1, on origin. The v0.5
  TUI/natal stream (README.md, pyproject.toml, cli.py, the seven modified `data/*.json`,
  natal_teaching.py, drill.py, drill.json, tests/test_tree_and_drill.py) stays uncommitted
  and untouched.
- Deploy rule: `tools/publish_wiki.sh` only, per completed section, kit reviews each push.
- Update `docs/wiki-handoff.md` in the same session that changes how the wiki works.
