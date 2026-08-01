# sephiroth

A standalone CLI/TUI tool for studying the Tree of Life — the Kabbalistic structure of reality. Walk the ten sephiroth and twenty-two paths. Cross-reference tarot cards, Hebrew letters, astrological correspondences, and Liber 777 attributions. Learn Kabbalah from zero to Ein Sof. Map your natal chart onto the Tree. Walk the paths with your eyes closed.

**Also invoked as** `sefirot` — the transliterated Hebrew plural. Both commands are identical.

## screenshots

| | |
|---|---|
| ![Tree of Life](docs/screenshots/tree.png) `sefirot` | ![Tarot overlay](docs/screenshots/cards.png) `sefirot --cards` |
| ![Sephirah detail](docs/screenshots/sephirah.png) `sefirot sephirah tiphareth` | ![Correspondences](docs/screenshots/correspondences.png) `sefirot correspondences geburah` |

All four are real terminal captures of the actual program, not mockups.

## what it is

sephiroth is a Kabbalah teaching engine, not just a reference. It contains:

- **12-lesson structured curriculum** — from "Where You Are" (Malkuth) to "Walking the Paths" (the 22 gateways), each lesson with teaching prose, connections to prior material, concrete practice exercises, and open reflection questions
- **Full Kabbalistic cosmology** — Ein Sof, Tzimtzum, Shevirat Ha-Kelim, Tikkun Olam, the Five Worlds, the Three Pillars, the Three Triads, the Lightning Flash, Da'at
- **Liber 777 correspondences** — every sephirah and path has: divine name, archangel, angelic order, chakra, body part, metal, gemstone, perfume, plant, animal, mythical image, color
- **Hebrew letter teachings** — all 22 letters with Sefer Yetzirah classification (3 mother, 7 double, 12 simple), gematria values, shape descriptions, cosmic functions, and mystical significance
- **22 pathworking meditations** — guided visualization prompts for walking each path of the Tree
- **Natal chart overlay** — maps astrological placements to Tree paths, showing which paths are most activated in your chart
- **Tarot integration** — each of the 22 paths corresponds to a Major Arcana card, with cross-references to deep dive materials in `~/readings/teach/`
- **Card art** — ASCII tarot card art from the augury deck, integrated into path detail views

## current status

The current working surface is a Python CLI/TUI package with:

- `sefirot` and `sephiroth` console commands
- base, path-number, card, letter, and art tree render modes
- standalone editable tree templates in `ref/` for manual render cleanup
- `uv` project workflow via `uv sync`, `uv run`, and `uv build`
- Textual TUI navigation with per-sephirah token highlighting
- bundled JSON data for sephiroth, paths, lessons, letters, correspondences, and pathworking

Some roadmap items are partially scoped but not fully implemented yet: arbitrary natal profile computation, SVG export, transit overlays, and the future `tree` subcommand shape described in the build spec.

## what it is NOT

- NOT part of augury (no readings, no divination, no spreads)
- NOT a gematria calculator (yet)
- NOT a Hebrew text analyzer
- NOT religion — this is a study tool for a mystical tradition, not a devotional practice

## install

```bash
cd ~/dev/sephiroth
pip install -e .
```

Or with uv:

```bash
cd ~/dev/sephiroth
uv sync
uv run sefirot
```

Requires Python 3.11+, Rich, and Textual.

## usage

### the tree

```bash
sefirot                          # show the Tree of Life
sefirot --cards                  # tarot cards on the paths
sefirot --letters                # Hebrew letters on the paths
sefirot --paths                  # path numbers on the lines
sefirot --natal                  # your natal chart mapped to the Tree
sefirot natal                    # same natal teaching command, defaulting to maps
sefirot natal sarah              # profile lookup hook; natal computation is planned
```

### looking things up

```bash
sefirot sephirah tiphareth       # detail on a sephirah — all connected paths
sefirot path 13                  # detail on a path — letter, card, art, deep dives
sefirot path "the high priestess" # same thing, by card name
sefirot search scorpio           # find everything related to Scorpio
sefirot dive "the devil"         # open the full deep dive (via pager)
sefirot dive "the fool" --personal # open the personal dive
```

### learning kabbalah

```bash
sefirot learn                    # overview of all Kabbalistic concepts
sefirot learn ein-sof            # the Infinite before creation
sefirot learn tzimtzum           # the divine contraction — the first act of love
sefirot learn shevirah           # the breaking of the vessels
sefirot learn tikkun             # repair of the world
sefirot learn worlds             # the Five Worlds — Adam Kadmon through Assiyah
sefirot learn pillars            # the Three Pillars — Severity, Balance, Mercy
sefirot learn triads             # the Three Triads — Supernal, Ethical, Astral
sefirot learn lightning          # the Lightning Flash + the Path of Return
sefirot learn daat               # the invisible sephirah in the Abyss
```

### the curriculum

```bash
sefirot study                    # walk the 12-lesson curriculum sequentially
sefirot study --lesson 3         # jump to a specific lesson
sefirot study --reset            # start over
```

The curriculum teaches Kabbalah as a narrative, not a menu:

1. **Where You Are** — Malkuth, Assiyah, the material world, the sparks are hidden HERE
2. **The Problem** — Shevirat Ha-Kelim, why the world feels broken
3. **The Origin** — Ein Sof, the Infinite before everything
4. **The Contraction** — Tzimtzum, the first act of love
5. **The Emanation** — the Lightning Flash, the ten vessels
6. **The Crown** — Kether, Chokhmah, Binah, the Supernal Triad
7. **The Heart** — Chesed, Geburah, Tiphareth, mercy meets severity
8. **The Foundation** — Netzach, Hod, Yesod, desire and form and dream
9. **The Architecture** — Three Pillars, Three Triads, Five Worlds
10. **The Abyss** — Da'at, the Paroket, the High Priestess at the veil
11. **The Return** — Tikkun Olam, gathering sparks, why you're here
12. **Walking the Paths** — the 22 paths, Hebrew letters, pathworking as practice

Each lesson has: teaching prose, connections to prior lessons, concrete practice exercises, and open reflection questions.

### pathworking

```bash
sefirot pathwork                 # show the pathworking method
sefirot pathwork 13              # walk the High Priestess's path (Kether → Tiphareth)
sefirot pathwork 26              # walk the Devil's path (Tiphareth → Hod)
sefirot pathwork 32              # walk the World's path (Yesod → Malkuth)
```

### correspondences

```bash
sefirot correspondences geburah  # full 777-style table for a sephirah
sefirot correspondences 13       # full table for a path
```

### interactive TUI

```bash
sefirot walk                     # launch the interactive Tree explorer
```

Navigate sephiroth with arrow keys, select with Enter, toggle lessons with `l`, start pathworking with `p`, overlay natal data with `n`.

## rendering templates

The base tree art is hand-formatted and should be treated as source art, not as disposable generated output.

| Template | Purpose |
|----------|---------|
| `ref/treeoflife.txt` | canonical base tree |
| `ref/treeoflife-paths.txt` | editable path-number overlay |
| `ref/treeoflife-cards.txt` | editable tarot-card overlay |
| `ref/treeoflife-letters.txt` | editable Hebrew-letter overlay |
| `src/sephiroth/ref/*.txt` | packaged mirror used after install |

`tools/export_tree_renders.py` can regenerate the card/letter overlay starting points and mirror refs into the package:

```bash
PYTHONPATH=src python tools/export_tree_renders.py --force
```

Manual cleanup should happen in `ref/` first. The package mirror can then be refreshed with the exporter before building.

## the data layer

All teaching content lives in JSON files under `src/sephiroth/data/`:

| File | Contents | Size |
|------|----------|------|
| `kabbalah.json` | Ein Sof, Tzimtzum, Shevirah, Tikkun, Five Worlds | 9KB |
| `pillars.json` | Three Pillars, Triads, Lightning Flash, Da'at | 10KB |
| `lessons.json` | 12-lesson curriculum with ~11K words of teaching prose | 72KB |
| `correspondences.json` | Liber 777 correspondences for all sephiroth and paths | 44KB |
| `letters.json` | 22 Hebrew letter teachings (Sefer Yetzirah) | 57KB |
| `pathworking.json` | 22 guided visualization prompts | 16KB |
| `sephiroth.json` | 10 sephirah definitions | 4KB |
| `paths.json` | 22 path definitions | 5KB |
| `tarot_mapping.json` | Tarot card cross-references | 6KB |

**Total: ~223KB of structured Kabbalistic teaching data.**

Deep dive cross-references point to `~/readings/teach/` (shared with the augury/tarot cron system). Natal data reads from `~/.hermes/astrolog/` profiles.

## how it connects to the atlas

sephiroth belongs in the atlas under the **teach** layer — it's a structured knowledge system for a specific mystical tradition, with cross-references to the divination system (augury) and the astrological system (astrolog). It's not a reading tool — it's a *learning* tool. It should sit alongside the tarot deep dives and the astrological profile data as one of the three pillars of the esoteric knowledge base.

The Tree of Life is also a natural indexing structure for the atlas itself — the ten sephiroth map to ten aspects of reality, and the twenty-two paths map to the connections between them. A future iteration could use the Tree as a navigational metaphor for the entire atlas.

## roadmap

### near-term cleanup
- Remove generated artifacts from version control (`.DS_Store`, `__pycache__`, `.egg-info`)
- Add snapshot tests for tree render width/height and overlay drift
- Fix path graph duplicates and align `paths.json`, `tarot_mapping.json`, render templates, and the build spec
- Add tolerant lookup aliases (`high-priestess`, `hp`, roman numerals, card numbers, Hebrew letters)
- Add a `tree` command alias for the spec-style interface while preserving top-level flags

### v0.5 — TUI + render polish
- Coordinate-aware highlighting for entire individual sephirah boxes
- Highlight the currently selected path while browsing connected paths
- Mode history stack for predictable Escape behavior
- Standalone astrology overlay template
- Better lesson/correspondence/pathworking layouts inside `sefirot walk`

### v0.6 — Natal as teaching
- Load arbitrary profiles from `~/.hermes/astrolog/`
- Compute or import natal placements instead of relying only on precomputed maps data
- Weave natal activations into curriculum lessons
- Show activated, sleeping, repeated, and transiting paths in CLI and TUI

### v0.7 — Export + atlas integration
- SVG export with labels, colors, overlays, and natal highlights
- Markdown/JSON export for notes and atlas ingestion
- Optional PNG export from SVG
- mapsOS/current-state overlay hooks

### desirable features
- Bookmark sephiroth, paths, lessons, and correspondence tables
- Personal notes and reflection journal per lesson/path
- Spaced repetition prompts for letters, paths, and correspondences
- Daily pathworking mode with recent-history tracking
- Search filters by planet, sign, element, pillar, triad, world, tarot card, and Hebrew letter class
- Side-by-side overlay comparison: cards vs letters vs astrology vs natal
- Hermetic/Crowleyan overlay toggle
- I Ching and hexagram correspondences
- Transit-based path highlighting
- Lightweight web/SVG gallery for exported trees

### deeper data
- Partzufim (the five faces of God)
- 10x5 worlds matrix (each sephirah in each of the five worlds)
- Relationship metadata between paths: complements, oppositions, shared letters/planets/elements
- Expanded traditional and modern correspondence layers

## naming

`sephiroth` — the plural of sephirah. The tool IS the ten emanations. You walk them.

`sefirot` — the transliterated Hebrew plural. Same tool, different mouthfeel.

## license

MIT
