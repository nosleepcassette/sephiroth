# sephiroth

A CLI/TUI tool for studying the Tree of Life, the Kabbalistic structure of reality. Ten sephiroth, twenty-two paths, cross-referenced against tarot cards, Hebrew letters, astrology, and Liber 777 correspondences, plus a 12-lesson curriculum from "Where You Are" to "Walking the Paths."

**Also invoked as** `sefirot` (the transliterated Hebrew plural). Both commands run the same tool.

## demo

![sephiroth demo](docs/demo.gif)

Sped-up capture of the actual program. Full-length version: [`docs/demo.mp4`](docs/demo.mp4)

## quick start

```bash
cd ~/dev/sephiroth
pip install -e .        # or: uv sync && uv run sefirot
sefirot walk
```

`sefirot walk` opens the interactive Tree explorer, which is the main way to use this tool: arrow keys to move between sephiroth, Enter to select, `l` for lessons, `p` for pathworking, `n` to overlay natal data. The CLI subcommands documented below cover the same ground for scripting, one-off lookups, or piping output elsewhere.

Requires Python 3.11+, Rich, and Textual.

## what it is

sephiroth is a Kabbalah teaching engine, not a lookup table. It contains:

- **12-lesson structured curriculum**, from "Where You Are" (Malkuth) to "Walking the Paths" (the 22 gateways). Each lesson has teaching prose, connections to prior material, practice exercises, and reflection questions.
- **Full Kabbalistic cosmology**: Ein Sof, Tzimtzum, Shevirat Ha-Kelim, Tikkun Olam, the Five Worlds, the Three Pillars, the Three Triads, the Lightning Flash, Da'at.
- **Liber 777 correspondences**: every sephirah and path carries a divine name, archangel, angelic order, chakra, body part, metal, gemstone, perfume, plant, animal, mythical image, and color.
- **Hebrew letter teachings**: all 22 letters with Sefer Yetzirah classification (3 mother, 7 double, 12 simple), gematria values, shape descriptions, and cosmic functions.
- **22 pathworking meditations**: guided visualizations for walking each path of the Tree.
- **Natal chart overlay**: maps astrological placements onto Tree paths, showing which paths are most activated in a given chart.
- **Tarot integration**: each of the 22 paths corresponds to a Major Arcana card, with cross-references to deep-dive material in `~/readings/teach/`.
- **Card art**: ASCII tarot card art integrated into path detail views.

## current status

The working surface is a Python CLI/TUI package with:

- `sefirot` and `sephiroth` console commands
- base, path-number, card, letter, and art tree render modes
- editable tree templates in `ref/` for manual render cleanup
- `uv` project workflow via `uv sync`, `uv run`, and `uv build`
- Textual TUI navigation with per-sephirah token highlighting
- bundled JSON data for sephiroth, paths, lessons, letters, correspondences, and pathworking

Some roadmap items are scoped but not yet built: arbitrary natal profile computation, SVG export, transit overlays, and the `tree` subcommand shape described in the build spec.

## what it is NOT

- NOT part of augury (no readings, no divination, no spreads)
- NOT a gematria calculator (yet)
- NOT a Hebrew text analyzer
- NOT religion: a study tool for a mystical tradition, not a devotional practice

## usage

### interactive TUI

```bash
sefirot walk                     # launch the interactive Tree explorer
```

Navigate sephiroth with arrow keys, select with Enter, toggle lessons with `l`, start pathworking with `p`, overlay natal data with `n`.

### the tree

```bash
sefirot                          # show the Tree of Life
sefirot --cards                  # tarot cards on the paths
sefirot --letters                # Hebrew letters on the paths
sefirot --paths                  # path numbers on the lines
sefirot --natal                  # natal chart mapped to the Tree
sefirot natal                    # same natal teaching command, using the default profile
sefirot natal <name>             # look up a different saved profile (natal computation itself is still on the roadmap)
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
sefirot learn tzimtzum           # the divine contraction
sefirot learn shevirah           # the breaking of the vessels
sefirot learn tikkun             # repair of the world
sefirot learn worlds             # the Five Worlds — Adam Kadmon through Assiyah
sefirot learn pillars            # the Three Pillars — Severity, Balance, Mercy
sefirot learn triads             # the Three Triads — Supernal, Ethical, Astral
sefirot learn lightning          # the Lightning Flash and the Path of Return
sefirot learn daat               # the invisible sephirah in the Abyss
```

### the curriculum

```bash
sefirot study                    # walk the 12-lesson curriculum sequentially
sefirot study --lesson 3         # jump to a specific lesson
sefirot study --reset            # start over
```

The curriculum is sequenced as a narrative, not a menu:

1. **Where You Are** — Malkuth, Assiyah, the material world
2. **The Problem** — Shevirat Ha-Kelim, why the world feels broken
3. **The Origin** — Ein Sof, the Infinite before everything
4. **The Contraction** — Tzimtzum
5. **The Emanation** — the Lightning Flash, the ten vessels
6. **The Crown** — Kether, Chokhmah, Binah, the Supernal Triad
7. **The Heart** — Chesed, Geburah, Tiphareth, mercy meets severity
8. **The Foundation** — Netzach, Hod, Yesod, desire and form and dream
9. **The Architecture** — Three Pillars, Three Triads, Five Worlds
10. **The Abyss** — Da'at, the Paroket, the High Priestess at the veil
11. **The Return** — Tikkun Olam, gathering sparks
12. **Walking the Paths** — the 22 paths, Hebrew letters, pathworking as practice

Each lesson pairs teaching prose with connections to prior lessons, practice exercises, and reflection questions.

### pathworking

```bash
sefirot pathwork                 # show the pathworking method
sefirot pathwork 13              # walk the High Priestess's path (Kether ↔ Tiphareth)
sefirot pathwork 26              # walk the Devil's path (Tiphareth ↔ Hod)
sefirot pathwork 32              # walk the World's path (Yesod ↔ Malkuth)
```

### correspondences

```bash
sefirot correspondences geburah  # full 777-style table for a sephirah
sefirot correspondences 13       # full table for a path
```

## rendering templates

The base tree art is hand-formatted and treated as source art, not disposable generated output.

| Template | Purpose |
|----------|---------|
| `ref/treeoflife.txt` | canonical base tree |
| `ref/treeoflife-paths.txt` | editable path-number overlay |
| `ref/treeoflife-cards.txt` | editable tarot-card overlay |
| `ref/treeoflife-letters.txt` | editable Hebrew-letter overlay |
| `src/sephiroth/ref/*.txt` | packaged mirror used after install |

`tools/export_tree_renders.py` regenerates the card/letter overlay starting points and mirrors refs into the package:

```bash
PYTHONPATH=src python tools/export_tree_renders.py --force
```

Manual cleanup happens in `ref/` first; the package mirror is refreshed with the exporter before building.

## the data layer

All teaching content lives in JSON under `src/sephiroth/data/`:

| File | Contents | Size |
|------|----------|------|
| `kabbalah.json` | Ein Sof, Tzimtzum, Shevirah, Tikkun, Five Worlds | 9KB |
| `pillars.json` | Three Pillars, Triads, Lightning Flash, Da'at | 10KB |
| `lessons.json` | 12-lesson curriculum, ~11K words of teaching prose | 72KB |
| `correspondences.json` | Liber 777 correspondences for all sephiroth and paths | 44KB |
| `letters.json` | 22 Hebrew letter teachings (Sefer Yetzirah) | 57KB |
| `pathworking.json` | 22 guided visualization prompts | 16KB |
| `sephiroth.json` | 10 sephirah definitions | 4KB |
| `paths.json` | 22 path definitions | 5KB |
| `tarot_mapping.json` | Tarot card cross-references | 6KB |

Deep-dive cross-references point to `~/readings/teach/`, shared with the augury/tarot cron system. Natal data reads from local astrology profile files.

## roadmap

### near-term cleanup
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
- Load arbitrary profiles from local astrology data
- Compute or import natal placements instead of relying only on precomputed profile data
- Weave natal activations into curriculum lessons
- Show activated, sleeping, repeated, and transiting paths in CLI and TUI

### v0.7 — Export + integration
- SVG export with labels, colors, overlays, and natal highlights
- Markdown/JSON export for notes and external ingestion
- Optional PNG export from SVG
- Local current-state overlay hooks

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

`sephiroth` is the plural of sephirah. `sefirot` is the transliterated Hebrew plural. Same tool either way.

## license

MIT
