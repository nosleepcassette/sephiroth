# sephiroth Build Plan — v0.4 through v0.6

## v0.4 — Curriculum + Basic TUI

### Data Layer
- [ ] `lessons.json`: 12-lesson structured curriculum (sequential Kabbalah teaching)
- [ ] Hebrew letter deep entries in `letters.json` (Safer Yetzirah classification, shapes, gematria, cosmic functions)
- [ ] Expanded sephirah data: divine names, archangels, angelic orders, body parts, chakras

### Curriculum Engine
- [ ] `kabbalah.py`: lesson loader, lesson renderer, progress tracker
- [ ] Progress stored in `~/.sefirot/progress.json`
- [ ] Each lesson: teaching → connection (to prior lessons) → practice → reflection
- [ ] Natal data woven into relevant lessons (Devil path in breaking-of-vessels lesson, etc.)

### CLI
- [ ] `sefirot study` — walk curriculum sequentially, remembers where you are
- [ ] `sefirot study --lesson N` — jump to specific lesson
- [ ] `sefirot study --reset` — start over
- [ ] `sefirot correspondences <sephirah>` — full 777-style correspondence table

### TUI (Textual)
- [x] `sefirot walk` — interactive TUI
- [x] Left panel: ASCII tree (navigable, with highlighting)
- [x] Per-sephirah token highlighting in shared rows (Chokhmah/Binah, Chesed/Geburah, Hod/Netzach no longer highlight as one row)
- [x] Right panel: detail view (sephirah/path/lesson/letter/correspondences depending on context)
- [x] Status bar: current mode, tree display mode, key hints
- [x] Sephirah selection shows: description, correspondences summary, connected paths, natal activations
- [x] Path selection shows: letter, card, astrology, pathworking prompt option, deep dive status
- [x] Lesson mode: navigate 12-lesson curriculum, page through teaching
- [x] Hebrew letter browser: all 22 letters with shape, Sefer Yetzirah, teaching
- [x] Correspondence browser: full Liber 777 tables for sephiroth and paths
- [x] Pathworking mode: full guided meditation in TUI
- [x] Natal overlay: toggle with N key
- [x] Tree display cycling: base/cards/letters/paths (T key)
- [x] Help screen (? key)

### Tree Rendering Preservation
- [x] Treat `ref/treeoflife.txt` as immutable source art; do not generate overlays by mutating the hand-formatted base tree
- [x] Keep each render mode in a standalone editable template: `treeoflife-paths.txt`, `treeoflife-cards.txt`, `treeoflife-letters.txt`, and optional `treeoflife-astrology.txt`
- [x] Update `render_tree_cards()` and `render_tree_letters()` to prefer standalone ref files when present, with generated fallback only for development
- [x] Add a `tools/export_tree_renders.py` helper to dump current generated overlays into `ref/` for manual cleanup/re-integration
- [ ] Add snapshot/smoke tests that compare tree render width/height and catch accidental formatting drift
- [x] Package `ref/*.txt` correctly so installed `sephiroth` keeps the same tree art outside the repo checkout

### Project Tooling
- [x] Add uv project lockfile and Python version pin
- [x] Add dev dependency group for test tooling
- [x] Add generated-artifact ignores for `.venv`, build outputs, egg-info, pycache, and `.DS_Store`
- [x] Verify `uv run sefirot` and `uv build`

## v0.5 — Deep Data + Natal as Teaching

### Data Layer
- [ ] Partzufim data (`partzufim.json`) — the five faces of God
- [ ] 10x5 worlds matrix (`worlds_matrix.json`) — each sephirah in each of the 5 worlds
- [ ] Correspondences table (`correspondences.json`) — Liber 777 core: 15 correspondences per sephirah/path
- [ ] Hebrew letter teachings complete (3 mother, 7 double, 12 simple with full entries)

### Natal Integration
- [ ] `sefirot --natal <name>` reads from `~/.hermes/astrolog/<name>_profile.json`
- [ ] Use astrolog binary to compute sign placements from profile data
- [ ] Natal teaching text generator — contextualizes placements within curriculum lessons
- [ ] `sefirot natal <name>` standalone command for full natal tree reading

### TUI Enhancement
- [ ] Path traversal in TUI: move between connected sephiroth, see the path between them
- [ ] Natal overlay toggle in TUI (press N to show/hide natal highlights)
- [ ] Correspondence browser in TUI detail panel
- [ ] Coordinate-aware box highlighting for whole individual sephirah boxes once standalone tree templates are stabilized
- [ ] Mode history stack for predictable Escape behavior across path, letter, correspondences, natal, and help views
- [ ] Show selected path on the tree while browsing connected paths

## v0.6 — Polish + Integration

### Integration
- [ ] Transit-based path highlighting (current planetary positions → active paths)
- [ ] mapsOS integration (current STATE/BODY/SPIRIT → sephirah emphasis)
- [ ] I Ching hexagram correspondences
- [ ] Hermetic/Crowleyan overlay toggle

### TUI Enhancement
- [ ] Pathworking mode in TUI (enter pathworking from path detail, full-screen meditation prompt)
- [ ] Lesson progress visible in TUI sidebar
- [ ] SVG export from TUI

## Build Priority for Tonight
1. lessons.json (curriculum content)
2. Expanded sephirah data (divine names, archangels, etc.)
3. Hebrew letter data
4. Curriculum engine in kabbalah.py
5. TUI with Textual (sefirot walk)
6. Correspondences table
7. Natal-as-teaching integration
