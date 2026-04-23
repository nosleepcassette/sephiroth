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
- [ ] `sefirot walk` — interactive TUI
- [ ] Left panel: ASCII tree (navigable)
- [ ] Right panel: detail view (sephirah/path/lesson depending on context)
- [ ] Bottom bar: controls (arrows=navigate, enter=select, q=quit, l=lesson, p=pathwork)
- [ ] Sephirah selection shows: description, correspondences, connected paths, natal activations
- [ ] Path selection shows: letter, card, astrology, pathworking prompt option
- [ ] Lesson mode: right panel becomes lesson reader, arrow keys page through lesson sections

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
