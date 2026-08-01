# sephiroth — Build Spec

## What It Is

A standalone CLI/TUI tool for studying the Tree of Life. Walks the ten sephiroth and twenty-two paths. Cross-references tarot cards, Hebrew letters, and astrological correspondences. Ties into the existing tarot deep dive system in `~/readings/teach/`. Designed to be beautiful, minimal, and self-contained.

## What It Is NOT

- NOT part of augury (no readings, no divination, no spreads)
- NOT a gematria calculator
- NOT a Bible code tool
- NOT a Hebrew text analyzer
- May later incorporate Hermetic/Qabalistic (Crowleyian) layers, but v1 is Tree-of-Life-as-structure

## Core Data Model

### The 10 Sephiroth

```
Number | Name        | English      | Meaning          | Planet    | Color (Traditional) | Pillar
-------|-------------|-------------|------------------|----------|--------------------|--------
1      | Kether      | Crown        | The Source       | Pluto*   | White              | Middle
2      | Chokhmah    | Wisdom       | The Father       | Neptune* | Grey/Silver        | Left (Passive)
3      | Binah       | Understanding| The Mother       | Saturn   | Black              | Left (Passive)
4      | Chesed      | Mercy        | The Builder      | Jupiter  | Blue               | Right (Active)
5      | Geburah     | Severity     | The Destroyer    | Mars     | Red                | Left (Passive)
6      | Tiphareth   | Beauty       | The Center       | Sun      | Gold/Yellow        | Middle
7      | Netzach     | Victory      | The Artist       | Venus    | Green              | Right (Active)
8      | Hod         | Splendor     | The Scientist    | Mercury  | Orange             | Left (Passive)
9      | Yesod       | Foundation   | The Dreamer      | Moon     | Violet/Purple      | Middle
10     | Malkuth     | Kingdom      | The Material     | Earth    | Citrine/Olive/Russet/Black | Middle
```

*Modern assignments; traditional Golden Dawn uses Primum Mobile for Kether and the Zodiac for Chokhmah.

### The 22 Paths

Each path connects two sephiroth, is assigned a Hebrew letter and a Major Arcana card (Golden Dawn system):

```
Path | Letter  | Name      | Card              | Connects         | Astrological Association
-----|---------|-----------|-------------------|------------------|-----------------------
11   | א Aleph | Ox        | The Fool (0)      | Kether → Chokhmah | Air
12   | ב Beth  | House     | The Magician (I)  | Kether → Binah    | Mercury
13   | ג Gimel | Camel     | The High Priestess| Kether → Tiphareth| Moon
14   | ד Daleth| Door      | The Empress (III) | Chokhmah → Binah  | Venus
15   | ה He    | Window    | The Emperor (IV)  | Chokhmah → Tiphareth | Aries
16   | ו Vav   | Nail/Hook | The Hierophant (V)| Chokhmah → Chesed | Taurus
17   | ז Zayin | Sword     | The Lovers (VI)   | Binah → Tiphareth | Gemini
18   | ח Cheth | Fence     | The Chariot (VII) | Binah → Geburah   | Cancer
19   | ט Teth  | Snake     | Strength (VIII)   | Chesed → Geburah  | Leo
20   | י Yod   | Hand      | The Hermit (IX)   | Chesed → Tiphareth| Virgo
21   | כ Kaph  | Palm      | Wheel of Fortune  | Geburah → Tiphareth | Jupiter
22   | ל Lamed | Ox-goad   | Justice (XI)      | Geburah → Tiphareth| Libra
23   | מ Mem   | Water     | The Hanged Man    | Geburah → Hod     | Water
24   | נ Nun   | Fish      | Death (XIII)      | Tiphareth → Netzach| Scorpio
25   | ס Samekh| Prop      | Temperance (XIV)  | Tiphareth → Yesod | Sagittarius
26   | ע Ayin  | Eye       | The Devil (XV)    | Tiphareth → Hod   | Capricorn
27   | פ Pe    | Mouth     | The Tower (XVI)   | Netzach → Hod     | Mars
28   | צ Tzaddi| Fishhook  | The Star (XVII)   | Netzach → Yesod   | Aquarius
29   | ק Qoph  | Back of Head | The Moon (XVIII)| Hod → Yesod       | Pisces
30   | ר Resh  | Head      | The Sun (XIX)     | Hod → Yesod       | Sun
31   | ש Shin  | Tooth     | Judgement (XX)    | Yesod → Malkuth   | Fire
32   | ת Tav   | Cross     | The World (XXI)   | Malkuth → (all)   | Saturn/Earth
```

NOTE: Path numbering follows the Golden Dawn convention (11-32), not the simpler sequential convention. The Fool is path 11 (Aleph), The World is path 32 (Tav).

## Architecture

```
sephiroth/
├── pyproject.toml
├── uv.lock
├── ref/
│   ├── treeoflife.txt          # canonical hand-formatted base tree
│   ├── treeoflife-paths.txt    # editable path-number overlay
│   ├── treeoflife-cards.txt    # editable tarot-card overlay
│   └── treeoflife-letters.txt  # editable Hebrew-letter overlay
├── tools/
│   └── export_tree_renders.py  # regenerates overlay starts + package mirror
├── src/
│   └── sephiroth/
│       ├── __init__.py
│       ├── cli.py           # Click/Typer CLI entry point
│       ├── tree.py           # Tree of Life data model
│       ├── render.py         # Tree rendering (ASCII + Unicode + SVG)
│       ├── natal.py          # Optional natal chart overlay
│       ├── tui.py            # Textual TUI
│       ├── data/             # bundled teaching JSON
│       └── ref/              # packaged mirror of ref/*.txt
└── README.md
```

Current implementation note: the source-of-truth editable art lives in top-level `ref/`; `src/sephiroth/ref/` exists so wheel installs preserve the same terminal art outside the repo checkout. Runtime loading should prefer top-level refs during development and package refs after install.

## CLI Interface

```bash
# Overview — render the Tree
sephiroth

# Specific sephirah
sephiroth sephirah tiphareth
sephiroth s 6

# Specific path (by number, letter, or card name)
sephiroth path 13
sephiroth path gimel
sephiroth path "the high priestess"

# Render the full tree with optional overlays
sephiroth tree                         # bare tree
sephiroth tree --cards                 # show tarot cards on paths
sephiroth tree --letters               # show Hebrew letters on paths
sephiroth tree --astrology             # show astrological associations
sephiroth tree --cards --letters       # combined

# Personal overlay — highlight paths active in natal chart
sephiroth tree --natal                 # highlight paths activated by current transits
sephiroth tree --natal --full          # show all natal placements mapped to paths

# Walk the tree — interactive TUI mode
sephiroth walk                         # start at Malkuth, navigate upward
sephiroth walk --start tiphareth       # start at a specific sephirah

# Search — find a path or sephirah by any attribute
sephiroth search virgo                 # find all paths with Virgo association
sephiroth search "high priestess"      # find the HP path
sephiroth search gimel                 # find the Gimel path

# Open the deep dive for a card's path
sephiroth dive "the high priestess"    # cat the deep dive from ~/readings/teach/
sephiroth dive fool --personal         # cat the personal dive

# Export
sephiroth tree --svg > tree.svg        # export as SVG
sephiroth tree --json                  # export as JSON
```

## Tree Rendering

This is the most important part. The Tree of Life is a GRAPH, not a simple hierarchy. It has 10 nodes and 22 edges with specific geometric relationships. The rendering MUST look good.

### Reference Art

maps hand-crafted several ASCII/Unicode renderings of the Tree. These live in `ref/` and serve as the visual spec for all render modes:

- **`ref/treeoflife.txt`** — THE PRIMARY. Clean Unicode box-drawing with Hebrew sephirah names, numbered sephiroth, and Da'at in the abyss. This is the base template for the terminal render.
- **`ref/treeoflife-paths.txt`** — Same structure with path numbers (11-32) labeled on the connecting lines. This is the template for `sephiroth tree --paths`.
- **`ref/sephiroth3d.txt`** — Isometric/3D box rendering of sephiroth as cubes. Good for splash screens or loading art.
- **`ref/treeoflife-hires.txt`** through **`hires4.txt`** — Full ASCII art illustrations of the Tree with detailed imagery. These are for onboarding, loading screens, or `--art` mode.

The primary render (`ref/treeoflife.txt`) looks like this:

```
    .══════════════════.
    ║ [01] KETHER   ║
    ║ כתר           ║
    '════════╦═════════'
           / ║ \
  .════════════.    ║    .════════════.
  ║ [03] BINAH ║──-─╬────║[02]CHOKHMAH║
  ║ בינה       ║    ║    ║ חכמה       ║
  '══════╦═════'    ║    '══════╦═════'
         ║  \_ [DA'AT] _/  ║
         ║    \  ║  /      ║
  .══════╩═════. /  ║  \ .═══════╩═════.
  ║[05] GEBURAH║/───╬───\║ [04]CHESED  ║
  ║ גבורה      ║   ║    ║ חסד         ║
  '══════╦═════'\_  ║  _/'═══════╦══════'
         ║  \____║____/  ║
         ║  / .══╩══. \   ║
         ║ /  ║[06] ║  \  ║
         ║/   ║ T   ║   \ ║
  .══════╩═════.  ║  .══════╩═════.
  ║ [08] HOD  ║──╬──║[07]NETZACH ║
  ║ הוד       ║  ║  ║ נצח        ║
  '══════╦═════'\_║_/'══════╦═════'
         ║  \____║____/  ║
         ║  / .══╩══. \   ║
         ║ /  ║[09] ║  \  ║
         ║/   ║ Y   ║   \ ║
    .════════╩═════════.
    ║ [10] MALKUTH  ║
    ║ מלכות         ║
    '══════════════════'
```

### Rendering Modes

1. **Base (default):** The clean `treeoflife.txt` template. Unicode box-drawing with Hebrew. Works in any modern terminal. This is what `sephiroth tree` prints.
2. **Paths overlay:** `treeoflife-paths.txt` template — path numbers (11-32) labeled on connecting lines. `sephiroth tree --paths`.
3. **Cards overlay:** `treeoflife-cards.txt` template — tarot abbreviations placed by hand so the base art is not mutated. `sephiroth --cards`.
4. **Letters overlay:** `treeoflife-letters.txt` template — Hebrew letters placed by hand. `sephiroth --letters`.
5. **Rich mode:** If `rich` library is available, use it for colored sephiroth (traditional colors), highlighted paths, and interactive selection. Color the three pillars differently (Left=dark blue, Middle=gold, Right=red).
6. **Splash/art mode:** `sephiroth tree --art` prints one of the hi-res ASCII art illustrations from `ref/treeoflife-hires*.txt`. For onboarding or aesthetic purposes.
7. **SVG export:** Generate a proper SVG with the traditional Tree geometry, labels, and path overlays. `sephiroth tree --svg > tree.svg`.

### Rendering Preservation Rules

- Never derive overlays by modifying `treeoflife.txt` in place.
- Keep generated overlays as starting points only; final alignment belongs in standalone files under `ref/`.
- `render_tree_cards()` and `render_tree_letters()` should prefer standalone templates and only fall back to generated replacement when templates are absent.
- Run `tools/export_tree_renders.py` when new overlay modes need starter files or when package refs need refreshing.
- Add snapshot tests before changing tree art: compare line count, maximum width, and exact template output for base/path/card/letter modes.

### SVG Coordinates

The Tree has well-known coordinate positions:

```
Kether:     (0.5, 0.0)
Chokhmah:   (0.0, 0.25)
Binah:      (1.0, 0.25)
Chesed:     (0.0, 0.5)
Geburah:    (1.0, 0.5)
Tiphareth:  (0.5, 0.5)
Netzach:    (0.0, 0.75)
Hod:        (1.0, 0.75)
Yesod:      (0.5, 0.75)
Malkuth:    (0.5, 1.0)
```

SVG should support:
- Colored circles for sephiroth (traditional colors)
- Labeled paths with Hebrew letters
- Tarot card names on paths (toggle)
- Astrological symbols on paths (toggle)
- Lightning flash path highlighted
- Personal natal overlay (highlight paths activated by placements)
- Dark background (astral theme consistent with augury render)

### SVG Design Notes

- Background: deep dark (#0a0703, same as augury oracle_render BG)
- Sephiroth circles: filled with traditional color, gold (#f0c864) stroke
- Path lines: amber (#e6b250) with varying opacity for different paths
- Hebrew letters on paths in a proper Hebrew font (or Unicode fallback)
- Card names as hover text or small labels
- The three pillars visually distinct (left/column/right with subtle color tint)
- When `--natal` is used, paths activated by natal placements glow brighter

## Personal Layer (Optional)

When `--natal` flag is used, the tool reads maps' natal chart data and maps placements to Tree paths:

- Each natal planet's sign → the path associated with that sign's astrological correspondence
- For example: Sun in Virgo → Path 20 (Yod, The Hermit, Virgo)
- Moon in Sagittarius → Path 25 (Samekh, Temperance, Sagittarius)
- Venus in Leo → Path 19 (Teth, Strength, Leo)
- Saturn in Capricorn → Path 26 (Ayin, The Devil, Capricorn)
- Pluto in Scorpio → Path 24 (Nun, Death, Scorpio)

This creates a "natal tree" — a map of which paths are most activated in a person's chart. For maps, this would highlight:
- The Hermit path (Virgo Sun) — the analyst
- Temperance path (Sagittarius Moon) — the philosopher
- Strength path (Leo Venus) — the dramatic lover
- The Devil path (Capricorn Saturn) — the material disciplinarian
- Death path (Scorpio Pluto) — the transformer

This is the bridge between Kabbalah study and personal divination work.

## Upgrade Scope

### Stability and Hygiene

- Remove generated artifacts from version control and rely on `.gitignore`.
- Keep `uv.lock` current and verify `uv run sefirot --help` plus `uv build`.
- Add focused tests for JSON loading, cross-file path consistency, CLI smoke behavior, and render template drift.
- Align `pyproject.toml`, `__version__`, README, and build spec whenever version or command shape changes.

### Data Model Corrections

- Reconcile duplicate path connections in `paths.json` and `tarot_mapping.json`.
- Add explicit slugs and aliases for sephiroth, paths, letters, and cards.
- Treat path direction, path geometry, and display labels as separate fields so textual render decisions do not corrupt graph truth.
- Add validation tooling for 10 sephiroth, 22 paths, all correspondence entries, all pathworking prompts, and all letter records.

### CLI and Lookup QOL

- Add a `tree` command alias matching the spec while preserving current top-level flags.
- Accept slugged and abbreviated card lookups: `high-priestess`, `hp`, `ii`, `2`, `gimel`, `ג`.
- Make `study --lesson N` view-only or add an explicit `--start`/`--set-current` state-changing command.
- Add `profiles`, `natal --list`, and clearer messages when natal computation is unavailable.

### TUI Upgrades

- Move from token-level highlighting to coordinate-aware per-box highlighting.
- Highlight selected paths while browsing connected paths.
- Add path traversal: Enter on a path can move to the other sephirah, not only open pathworking.
- Replace single `_prev_mode` state with a mode stack.
- Improve correspondence, letter, and lesson views with paging/sections instead of long scroll-only panes.

### Export and Integration

- Add SVG export first, then optional PNG export.
- Export selected sephirah/path/natal views as Markdown and JSON.
- Provide atlas/cartographer-friendly output with stable IDs and back-links.
- Add mapsOS/current-state overlays as a separate optional layer.

## Desirable Features

- Daily pathworking mode with streak/history tracking.
- Bookmarks and personal notes per sephirah, path, lesson, and letter.
- Spaced repetition drills for letters, tarot correspondences, planets, signs, and path numbers.
- Filtered search by planet, sign, element, pillar, triad, world, tarot card, and Hebrew letter class.
- Side-by-side comparison of base/cards/letters/astrology/natal overlays.
- Transit-based path highlighting.
- Hermetic/Crowleyan overlay toggle.
- I Ching hexagram correspondences.
- Lightweight generated gallery for exported SVG trees.

## Cross-References

### To tarot deep dives

When displaying a path, `sephiroth` checks `~/readings/teach/` for existing deep dives:

```bash
$ sephiroth path gimel

PATH 13: Gimel (ג)
The High Priestess (II)
Kether ──── Tiphareth
Astrology: Moon
Meaning: Camel — the one who crosses the abyss

[deep dive available: ~/readings/teach/the-high-priestess-deep-dive.md]
[personal dive available: ~/readings/teach/the-high-priestess-personal-dive.md]

Use 'sephiroth dive "the high priestess"' to read.
```

### To augury card art

When displaying a path with its tarot card, include the ASCII art from augury's `art.py`. The card data will be extracted into a standalone format (see Task 2) that sephiroth can import.

## Implementation Priority

### v0.1 — Foundation
1. Data model: `tree.py`, `sephiroth.py`, `paths.py` with full JSON data
2. Basic CLI: `sephiroth`, `sephiroth sephirah <name>`, `sephiroth path <id>`
3. ASCII tree render with Unicode box-drawing
4. Cross-reference to `~/readings/teach/` deep dives
5. `sephiroth dive <card>` to open deep dives

### v0.2 — Beauty
6. SVG export with traditional Tree geometry, colored sephiroth, labeled paths
7. Rich TUI for `sephiroth walk` interactive mode
8. Card art integration (from decompiled augury deck)
9. Lightning flash path visualization

### v0.3 — Personal
10. Natal chart overlay (`--natal` flag)
11. Transit-based path highlighting
12. Personal "natal tree" — which paths are most activated
13. Integration with mapsOS for current-state path analysis

### v0.4 — Deeper
14. Hermetic/Qabalistic overlays (Crowley's attributions, 777 correspondences)
15. Pathworking mode — guided meditation prompts for each path
16. Relationship between paths (opposing paths, complementary paths)
17. Integration with I Ching hexagram correspondences

## File Locations

- **Repo:** `~/dev/sephiroth/`
- **Symlink:** `~/atlas/dev/sephiroth/` → `~/dev/sephiroth/`
- **Data:** bundled in the Python package under `src/sephiroth/data/`
- **Deep dive cross-refs:** reads from `~/readings/teach/` (shared with tarot cron)
- **Natal data:** reads from `~/atlas/readings/` (chart data files)

## Dependencies

- Python 3.11+
- uv for local workflow and lockfile management
- click (CLI)
- rich and textual (terminal rendering and TUI)
- Pillow (SVG → PNG export, optional)
- No external Hebrew font required (Unicode fallback; SVG can embed paths)

## Naming

`sephiroth` — the plural of sephirah. The tool IS the ten emanations. You walk them.

Alternative considered: `otiyyot` (Hebrew for "letters" — focuses on the 22 paths). Rejected because the Tree is more than its paths, and `sephiroth` is more recognizable.

## Relationship to Other Tools

- **augury** — separate. augury generates readings. sephiroth maps structure. They share card art data and deep dive output, but they don't depend on each other.
- **tarot card deep dives** — sephiroth READS them but doesn't write them. The cron jobs write them. sephiroth just knows where to find them.
- **astrolog** — sephiroth may READ transit data from astrolog output (for natal overlay), but doesn't call astrolog directly.
- **cartographer** — sephiroth output (SVG trees, path analysis) could be wired into atlas notes, but this is v2+ territory.
