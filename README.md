# sephiroth

A standalone CLI/TUI tool for studying the Tree of Life — the Kabbalistic structure of reality. Walk the ten sephiroth and twenty-two paths. Cross-reference tarot cards, Hebrew letters, astrological correspondences, and Liber 777 attributions. Learn Kabbalah from zero to Ein Sof. Map your natal chart onto the Tree. Walk the paths with your eyes closed.

**Also invoked as** `sefirot` — the transliterated Hebrew plural. Both commands are identical.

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

Requires Python 3.11+, Rich, and Textual. All available via pip.

## usage

### the tree

```bash
sefirot                          # show the Tree of Life
sefirot --cards                  # tarot cards on the paths
sefirot --letters                # Hebrew letters on the paths
sefirot --paths                  # path numbers on the lines
sefirot --natal                  # your natal chart mapped to the Tree
sefirot --natal sarah            # someone else's chart (from ~/.hermes/astrolog/)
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

### v0.4 (current) — Curriculum + TUI
- 12-lesson curriculum engine with progress tracking
- Interactive TUI with Textual (sefirot walk)
- Correspondences browser
- Expanded natal integration (any profile from ~/.hermes/astrolog/)

### v0.5 — Deep Data + Natal as Teaching
- Partzufim (the five faces of God)
- 10x5 worlds matrix (each sephirah in each world)
- Natal data woven INTO curriculum lessons as contextual teaching
- Path traversal in TUI (move between connected sephiroth)

### v0.6 — Integration + Polish
- Transit-based path highlighting (current planetary positions → active paths)
- mapsOS integration (current STATE/BODY/SPIRIT → sephirah emphasis)
- I Ching hexagram correspondences
- Hermetic/Crowleyan overlay toggle
- SVG export

## naming

`sephiroth` — the plural of sephirah. The tool IS the ten emanations. You walk them.

`sefirot` — the transliterated Hebrew plural. Same tool, different mouthfeel.

## license

MIT
