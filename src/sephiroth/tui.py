"""Interactive TUI for sefirot — Walk the Tree of Life.

A full Textual TUI with:
- Navigable ASCII tree with highlighting
- Detail panels for sephiroth, paths, lessons, letters, correspondences
- Pathworking mode
- Hebrew letter browser
- Correspondence table viewer
- Natal overlay
- Dark esoteric aesthetic
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar, Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.widgets import Footer, Header, Static
from textual.binding import Binding
from textual.reactive import reactive
from textual.message import Message
from rich.text import Text
from rich.style import Style
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich.columns import Columns
from rich.box import HEAVY

from .tree import SEPHIROTH, PATHS, get_sephirah, get_path, paths_for_sephirah
from .render import render_tree_base, render_tree_cards, render_tree_letters, render_tree_paths
from .kabbalah import (
    render_pathworking, render_concept, ein_sof, daat,
    pathworking_for, render_five_worlds, render_pillars,
    render_triads, render_lightning_flash,
    tzimtzum, shevirah, tikkun,
)
from .curriculum import (
    get_progress, get_lesson_by_id, render_lesson,
    render_curriculum_overview, get_next_lesson,
    complete_lesson, _load_lessons,
)
from .natal import get_natal_paths, MAPS_NATAL

DATA_DIR = Path(__file__).parent / "data"


# ── Color Constants ────────────────────────────────────────────────────

SEPHIRAH_COLORS = {
    1: "bright_white",
    2: "bright_cyan",
    3: "grey70",
    4: "bright_blue",
    5: "bright_red",
    6: "bright_yellow",
    7: "bright_green",
    8: "bright_magenta",
    9: "medium_purple",
    10: "sandy_brown",
}

SEPHIRAH_GLYPHS = {
    1: "♔",   2: "☿",   3: "♄",   4: "♃",
    5: "♂",   6: "☉",   7: "♀",   8: "☿",
    9: "☽",   10: "♁",
}

PILLAR_ICONS = {"left": "◀", "middle": "◆", "right": "▶"}

SEPHIRAH_NAME_ALIASES = {
    2: ("CHOKHMAH", "CHOKHMA"),
    5: ("GEBURAH", "GEVURAH"),
}


def _load_correspondences() -> dict:
    with open(DATA_DIR / "correspondences.json", "r") as f:
        return json.load(f)

def _load_letters() -> dict:
    with open(DATA_DIR / "letters.json", "r") as f:
        return json.load(f)


def _sephirah_tokens(s) -> tuple[str, ...]:
    tokens = [f"[{s.number:02d}]", s.name.upper(), s.hebrew]
    tokens.extend(SEPHIRAH_NAME_ALIASES.get(s.number, ()))
    return tuple(dict.fromkeys(tokens))


def _style_tree_line(line: str, selected: int) -> Text:
    base_style = Style(color="grey37")
    matches = []

    for s in SEPHIROTH:
        is_selected = s.number == selected
        style = (
            Style(color="bright_yellow", bold=True, bgcolor="grey15")
            if is_selected
            else Style(color=SEPHIRAH_COLORS.get(s.number, "grey50"), dim=True)
        )
        for token in _sephirah_tokens(s):
            start = line.find(token)
            while start >= 0:
                matches.append((start, start + len(token), token, style))
                start = line.find(token, start + 1)

    if not matches:
        return Text(line, style=base_style)

    matches.sort(key=lambda match: (match[0], -(match[1] - match[0])))
    text = Text()
    pos = 0
    for start, end, token, style in matches:
        if start < pos:
            continue
        if start > pos:
            text.append(line[pos:start], style=base_style)
        text.append(token, style=style)
        pos = end
    if pos < len(line):
        text.append(line[pos:], style=base_style)
    return text


# ── Tree View Widget ───────────────────────────────────────────────────

class TreeView(Static):
    selected: reactive[int] = reactive(1)
    display_mode: reactive[str] = reactive("base")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._trees = {
            "base": render_tree_base(),
            "cards": render_tree_cards(),
            "letters": render_tree_letters(),
            "paths": render_tree_paths(),
        }

    def watch_selected(self, new_selected: int) -> None:
        self.update_display()

    def watch_display_mode(self, new_mode: str) -> None:
        self.update_display()

    def update_display(self) -> None:
        tree_text = self._trees.get(self.display_mode, self._trees["base"])
        text = Text()
        for line in tree_text.split("\n"):
            text.append(_style_tree_line(line, self.selected))
            text.append("\n")
        self.update(text)


# ── Detail Panel Widget ────────────────────────────────────────────────

class DetailPanel(Static):
    mode: reactive[str] = reactive("sephirah")
    selected_sephirah: reactive[int] = reactive(1)
    selected_path: reactive[int] = reactive(0)
    selected_lesson: reactive[int] = reactive(1)
    selected_letter: reactive[str] = reactive("")
    natal_active: reactive[bool] = reactive(False)

    def watch_selected_sephirah(self, new_val: int) -> None:
        if self.mode == "sephirah": self.update_display()
    def watch_selected_path(self, new_val: int) -> None:
        if self.mode == "path": self.update_display()
    def watch_selected_lesson(self, new_val: int) -> None:
        if self.mode == "lesson": self.update_display()
    def watch_selected_letter(self, new_val: str) -> None:
        if self.mode == "letter": self.update_display()
    def watch_mode(self, new_mode: str) -> None:
        self.update_display()

    def update_display(self) -> None:
        dispatch = {
            "sephirah": self._show_sephirah,
            "path": self._show_path,
            "lesson": self._show_lesson,
            "pathworking": self._show_pathworking,
            "letter": self._show_letter,
            "correspondences": self._show_correspondences,
            "curriculum": self._show_curriculum,
            "natal": self._show_natal,
            "help": self._show_help,
        }
        dispatch.get(self.mode, self._show_sephirah)()

    def _show_sephirah(self) -> None:
        s = get_sephirah(str(self.selected_sephirah))
        if not s:
            self.update("No sephirah selected"); return
        lines = []
        glyph = SEPHIRAH_GLYPHS.get(s.number, "●")
        pi = PILLAR_ICONS.get(s.pillar, "●")
        lines.append(f"[bold {SEPHIRAH_COLORS.get(s.number, 'white')}]{glyph} [{s.number:02d}] {s.name.upper()}[/]")
        lines.append(f"[dim]{s.hebrew} — {s.meaning}[/]")
        lines.append("")
        lines.append(f"  [bold]Planet[/bold]  {s.planet}")
        lines.append(f"  [bold]Color[/bold]   {s.color}")
        lines.append(f"  [bold]Pillar[/bold]  {pi} {s.pillar.capitalize()}")
        lines.append("")
        lines.append(f"[italic]{s.description}[/]")
        lines.append("")
        if self.natal_active:
            natal_paths = get_natal_paths()
            activated = [np for np in natal_paths
                        if any(s.number == p.connects[0] or s.number == p.connects[1]
                               for p in PATHS if p.path_number == np["path_number"])]
            if activated:
                lines.append("[bold bright_magenta]☽ Natal Activations:[/]")
                for np in activated:
                    lines.append(f"  [bright_magenta]{np['planet']:12s}[/] {np['degree']}° {np['sign'].capitalize()}")
                lines.append("")
        connected = paths_for_sephirah(s.number)
        if connected:
            lines.append(f"[bold]Connected Paths ({len(connected)}):[/]")
            lines.append(f"[dim]{'─' * 44}[/]")
            for p in connected:
                other = p.from_name if p.to_name == s.name else p.to_name
                d = "↑" if s.number < max(p.connects) else "↓"
                lines.append(f"  [bold]{d}[/] [bold cyan]Path {p.path_number:2d}[/] · {p.letter} {p.letter_name}")
                lines.append(f"     {p.card} · [dim]{s.name} ↔ {other}[/]")
                lines.append(f"     [dim]{p.astrology} · {p.element}[/]")
                lines.append("")
        lines.append("[dim]Enter = paths · c = correspondences · l = lessons · ? = help[/]")
        self.update("\n".join(lines))

    def _show_path(self) -> None:
        p = get_path(str(self.selected_path))
        if not p:
            self.update("No path selected"); return
        lines = []
        lines.append(f"[bold bright_cyan]⟡ PATH {p.path_number}[/]")
        lines.append(f"[bold]{p.letter} {p.letter_name}[/] — [italic]{p.letter_meaning}[/]")
        lines.append(f"[bold]{p.card}[/] (Major Arcana {p.card_number})")
        lines.append("")
        lines.append(f"  [bold]Route[/bold]      {p.from_name} [{p.connects[0]:02d}] → {p.to_name} [{p.connects[1]:02d}]")
        lines.append(f"  [bold]Astrology[/bold]  {p.astrology}")
        lines.append(f"  [bold]Element[/bold]    {p.element}")
        lines.append("")
        pw = pathworking_for(p.path_number)
        if pw:
            excerpt = pw.get("prompt", "")[:300]
            if len(pw.get("prompt", "")) > 300: excerpt += "..."
            lines.append("[bold]Pathworking Excerpt:[/]")
            lines.append(f"[dim italic]{excerpt}[/]")
            lines.append("")
            lines.append("[bold bright_green]Press p to start full pathworking[/]")
            lines.append("")
        slug = p.card.lower().replace(" ", "-")
        td = Path.home() / "readings" / "teach"
        lines.append("[bold]Deep Dives:[/]")
        lines.append(f"  [green]✓[/] Universal" if (td / f"{slug}-deep-dive.md").exists() else f"  [dim]✗ Universal (not yet written)[/]")
        lines.append(f"  [green]✓[/] Personal" if (td / f"{slug}-personal-dive.md").exists() else f"  [dim]✗ Personal (not yet written)[/]")
        lines.append("")
        lines.append("[dim]Escape = back · p = pathwork · c = correspondences · ? = help[/]")
        self.update("\n".join(lines))

    def _show_lesson(self) -> None:
        lesson = get_lesson_by_id(self.selected_lesson)
        if not lesson:
            self.update("No lesson found"); return
        progress = get_progress()
        completed = set(progress.get("completed", []))
        is_done = lesson["id"] in completed
        lines = []
        st = "[green]✓[/]" if is_done else "[bright_yellow]→[/]"
        lines.append(f"{st} [bold]LESSON {lesson['id']}: {lesson['title'].upper()}[/]")
        lines.append(f"[dim italic]{lesson.get('subtitle', '')}[/]")
        lines.append(f"[dim]{'═' * 48}[/]")
        lines.append("")
        sections = lesson.get("sections", {})
        teaching = sections.get("teaching", "")
        if teaching:
            dt = teaching[:1500] + ("..." if len(teaching) > 1500 else "")
            lines.append("[bold]Teaching:[/]")
            for para in dt.split("\n"):
                if para.strip(): lines.append(f"  {para.strip()}")
            if len(teaching) > 1500:
                lines.append(""); lines.append("[dim]... (use CLI for full text: sefirot study --full)[/]")
            lines.append("")
        connection = sections.get("connection", "")
        if connection:
            lines.append("[bold]Connection:[/]")
            for para in connection.split("\n"):
                if para.strip(): lines.append(f"  [dim]{para.strip()}[/]")
            lines.append("")
        lines.append("[dim]Practice & reflection: sefirot study --full[/]")
        lines.append("")
        total = len(_load_lessons())
        hints = []
        if self.selected_lesson > 1: hints.append("↑ = prev")
        if self.selected_lesson < total: hints.append("↓ = next")
        hints.append("Escape = back")
        lines.append(f"[dim]{' · '.join(hints)}[/]")
        self.update("\n".join(lines))

    def _show_pathworking(self) -> None:
        result = render_pathworking(self.selected_path)
        lines = result.split("\n")
        ml = []
        for line in lines:
            if "═" in line or "PATHWORKING" in line:
                ml.append(f"[bold bright_green]{line}[/]")
            elif line.strip().startswith("Close") or line.strip().startswith("Breathe"):
                ml.append(f"[italic]{line}[/]")
            else:
                ml.append(line)
        ml.append(""); ml.append("[dim]Escape = back to path[/]")
        self.update("\n".join(ml))

    def _show_letter(self) -> None:
        ld = _load_letters()
        letter = None; lt = None
        for cat in ["mother_letters", "double_letters", "simple_letters"]:
            for e in ld.get(cat, []):
                if e["name"].lower() == self.selected_letter.lower() or e["hebrew"] == self.selected_letter:
                    letter = e
                    lt = cat.replace("_letters", "").replace("mother", "Mother").replace("double", "Double").replace("simple", "Simple")
                    break
            if letter: break
        if not letter:
            self.update(f"Letter not found: {self.selected_letter}"); return
        tc = {"Mother": "bright_red", "Double": "bright_blue", "Simple": "bright_green"}
        c = tc.get(lt, "white")
        lines = []
        lines.append(f"[bold {c}]{letter['hebrew']}  {letter['name']}[/]")
        lines.append(f"[dim]{lt} Letter · Gematria: {letter['gematria_value']} · Meaning: {letter['meaning']}[/]")
        lines.append(f"[dim]{'═' * 48}[/]")
        lines.append("")
        if letter.get("element"): lines.append(f"  [bold]Element[/bold]  {letter['element']}")
        if letter.get("planet"): lines.append(f"  [bold]Planet[/bold]   {letter['planet']}")
        if letter.get("tarot_path"):
            po = get_path(str(letter["tarot_path"]))
            if po: lines.append(f"  [bold]Path[/bold]     {letter['tarot_path']} · {po.card}")
        lines.append("")
        shape = letter.get("shape_description", "")
        if shape:
            lines.append("[bold]Shape:[/]")
            lines.append(f"  [dim italic]{shape[:800]}{'...' if len(shape) > 800 else ''}[/]")
            lines.append("")
        syf = letter.get("sefer_yetzirah_function", "")
        if syf:
            lines.append("[bold]Sefer Yetzirah:[/]")
            lines.append(f"  [dim italic]{syf[:800]}{'...' if len(syf) > 800 else ''}[/]")
            lines.append("")
        teaching = letter.get("teaching", "")
        if teaching:
            lines.append("[bold]Teaching:[/]")
            for para in teaching[:1200].split("\n"):
                if para.strip(): lines.append(f"  {para.strip()}")
            if len(teaching) > 1200: lines.append("  ...")
            lines.append("")
        lines.append("[dim]Escape = back · Use CLI for full text[/]")
        self.update("\n".join(lines))

    def _show_correspondences(self) -> None:
        cd = _load_correspondences()
        if self.selected_path:
            p = get_path(str(self.selected_path))
            if p:
                entry = cd["paths"].get(str(p.path_number))
                if not entry:
                    self.update(f"No data for Path {p.path_number}"); return
                lines = []
                lines.append(f"[bold]CORRESPONDENCES: Path {p.path_number} · {p.card}[/]")
                lines.append(f"[dim]{p.letter} {p.letter_name}[/]")
                lines.append(f"[dim]{'═' * 48}[/]")
                lines.append("")
                for k, v in entry.items():
                    label = k.replace("_", " ").title()
                    if isinstance(v, dict):
                        parts = [f"{kk}: {vv}" for kk, vv in v.items()]
                        lines.append(f"  [bold]{label:18s}[/] {' | '.join(parts)}")
                    else:
                        lines.append(f"  [bold]{label:18s}[/] {str(v)[:200]}{'...' if len(str(v)) > 200 else ''}")
                lines.append(""); lines.append("[dim]Escape = back[/]")
                self.update("\n".join(lines)); return
        s = get_sephirah(str(self.selected_sephirah))
        if not s:
            self.update("No sephirah selected"); return
        entry = cd["sephiroth"].get(str(s.number))
        if not entry:
            self.update(f"No data for {s.name}"); return
        lines = []
        g = SEPHIRAH_GLYPHS.get(s.number, "●")
        lines.append(f"[bold {SEPHIRAH_COLORS.get(s.number, 'white')}]{g} CORRESPONDENCES: [{s.number:02d}] {s.name.upper()}[/]")
        lines.append(f"[dim]{s.hebrew}[/]")
        lines.append(f"[dim]{'═' * 48}[/]")
        lines.append("")
        for k, v in entry.items():
            label = k.replace("_", " ").title()
            if isinstance(v, dict):
                parts = [f"{kk}: {vv}" for kk, vv in v.items()]
                lines.append(f"  [bold]{label:18s}[/] {' | '.join(parts)}")
            else:
                vs = str(v)
                lines.append(f"  [bold]{label:18s}[/] {vs[:200]}{'...' if len(vs) > 200 else ''}")
        lines.append(""); lines.append("[dim]Escape = back · Enter = paths[/]")
        self.update("\n".join(lines))

    def _show_curriculum(self) -> None:
        lessons = _load_lessons()
        progress = get_progress()
        completed = set(progress.get("completed", []))
        current = progress.get("current_lesson", 1)
        lines = []
        lines.append("[bold]THE CURRICULUM — From Malkuth to Ein Sof[/]")
        lines.append(f"[dim]{len(completed)} of {len(lessons)} lessons completed[/]")
        lines.append(f"[dim]{'═' * 48}[/]")
        lines.append("")
        for l in lessons:
            lid = l["id"]
            st = "[green]✓[/]" if lid in completed else ("[bright_yellow]→[/]" if lid == current else " ")
            lines.append(f" {st} [bold]Lesson {lid:2d}[/]  {l['title']}")
            if l.get("subtitle"): lines.append(f"           [dim]{l['subtitle']}[/]")
        lines.append("")
        lines.append(f" Current: Lesson {current}")
        lines.append("")
        lines.append("[dim]Enter = study · ↑↓ = navigate · Escape = back[/]")
        self.update("\n".join(lines))

    def _show_natal(self) -> None:
        from .natal_teaching import render_natal_teaching
        result = render_natal_teaching()
        lines = result.split("\n")
        ml = []
        for line in lines:
            if "═" in line: ml.append(f"[bold bright_magenta]{line}[/]")
            elif "PATH" in line and "·" in line: ml.append(f"[bold cyan]{line}[/]")
            else: ml.append(line)
        ml.append(""); ml.append("[dim]Escape = back[/]")
        self.update("\n".join(ml))

    def _show_help(self) -> None:
        lines = []
        lines.append("[bold bright_yellow]⛩ SEFIROT — Tree of Life Explorer[/]")
        lines.append(f"[dim]{'═' * 48}[/]")
        lines.append("")
        lines.append("[bold]Navigation[/bold]")
        lines.append("  [bold]↑/↓[/]      Navigate sephiroth / paths / lessons")
        lines.append("  [bold]Enter[/]    Select / drill into paths")
        lines.append("  [bold]Escape[/]   Go back one level")
        lines.append("")
        lines.append("[bold]Modes[/bold]")
        lines.append("  [bold]l[/]        Lesson mode (curriculum)")
        lines.append("  [bold]t[/]        Toggle tree display (base/cards/letters/paths)")
        lines.append("  [bold]c[/]        Correspondence table")
        lines.append("  [bold]h[/]        Hebrew letter browser")
        lines.append("  [bold]n[/]        Natal overlay toggle")
        lines.append("  [bold]u[/]        Curriculum overview")
        lines.append("  [bold]?[/]        This help")
        lines.append("")
        lines.append("[bold]In Path Mode[/bold]")
        lines.append("  [bold]p[/]        Start pathworking meditation")
        lines.append("  [bold]c[/]        Show correspondences for this path")
        lines.append("")
        lines.append("[bold]In Lesson Mode[/bold]")
        lines.append("  [bold]↑/↓[/]      Previous / next lesson")
        lines.append("")
        lines.append("[bold]In Letter Mode[/bold]")
        lines.append("  [bold]↑/↓[/]      Cycle through 22 letters")
        lines.append("")
        lines.append("[bold]q[/]          Quit")
        lines.append("")
        lines.append("[dim]Press Escape to return[/]")
        self.update("\n".join(lines))


# ── Status Bar Widget ──────────────────────────────────────────────────

class StatusBar(Static):
    DEFAULT_CSS = """
    StatusBar {
        height: 1;
        dock: bottom;
        background: $primary;
        color: $text;
        padding: 0 1;
        content-align: left middle;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._mode = "sephirah"
        self._selected = 1
        self._natal_active = False
        self._tree_mode = "base"

    def set_mode(self, mode: str) -> None:
        self._mode = mode; self._refresh()

    def set_selected(self, number: int) -> None:
        self._selected = number; self._refresh()

    def set_natal(self, active: bool) -> None:
        self._natal_active = active; self._refresh()

    def set_tree_mode(self, mode: str) -> None:
        self._tree_mode = mode; self._refresh()

    def _refresh(self) -> None:
        s = get_sephirah(str(self._selected))
        name = s.name if s else "?"
        nm = " [bright_magenta]☽[/]" if self._natal_active else ""
        ml = {
            "sephirah": f"⛩ {name}", "path": "⟡ Path mode",
            "lesson": "📖 Lesson mode", "pathworking": "🕯 Pathworking",
            "letter": "א Letter mode", "correspondences": "◈ Correspondences",
            "curriculum": "📚 Curriculum", "natal": "☽ Natal Tree", "help": "? Help",
        }
        label = ml.get(self._mode, self._mode)
        tl = {"base": "Tree", "cards": "Cards", "letters": "Letters", "paths": "Paths"}
        tree_label = tl.get(self._tree_mode, "Tree")
        self.update(
            f"[bold]{label}[/]{nm}  [dim]│ {tree_label} │ ↑↓ Nav │ Enter Sel │ l Lesson │ t Tree │ c Corr │ h Letter │ n Natal │ ? Help[/]"
        )

    def on_mount(self) -> None:
        self._refresh()


# ── Main Application ───────────────────────────────────────────────────

class SephirothApp(App):
    TITLE = "⛩ sefirot — Tree of Life"
    SUB_TITLE = "Walk the ten sephiroth and twenty-two paths"

    CSS = """
    Screen {
        layout: vertical;
        background: $surface;
    }

    #main-container {
        layout: horizontal;
        height: 1fr;
    }

    #tree-panel {
        width: 55%;
        border: heavy $accent;
        border-title-color: $text;
        border-title-style: bold;
        padding: 0 1;
        overflow: auto scroll;
        scrollbar-size: 1 1;
        scrollbar-gutter: stable;
    }

    #detail-panel {
        width: 45%;
        border: heavy $accent;
        border-title-color: $text;
        border-title-style: bold;
        padding: 0 1;
        overflow: auto scroll;
        scrollbar-size: 1 1;
        scrollbar-gutter: stable;
    }
    """

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("up", "navigate_up", "Up", show=True),
        Binding("down", "navigate_down", "Down", show=True),
        Binding("enter", "select", "Select", show=True),
        Binding("l", "toggle_lesson", "Lesson", show=True),
        Binding("t", "cycle_tree_display", "Tree", show=True),
        Binding("c", "show_correspondences", "Corr", show=True),
        Binding("h", "toggle_letters", "Letters", show=True),
        Binding("n", "toggle_natal", "Natal", show=True),
        Binding("p", "start_pathwork", "Pathwork", show=True),
        Binding("u", "show_curriculum", "Curric", show=True),
        Binding("question_mark", "show_help", "Help", show=False),
        Binding("escape", "go_back", "Back", show=True),
        Binding("q", "quit", "Quit", show=True),
    ]

    def __init__(self):
        super().__init__()
        self._mode = "sephirah"
        self._selected_sephirah = 1
        self._selected_path_idx = 0
        self._connected_paths = []
        self._selected_lesson = 1
        self._letter_idx = 0
        self._all_letters = []
        self._prev_mode = "sephirah"

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Horizontal(id="main-container"):
            tv = TreeView(id="tree-panel")
            tv.selected = 1
            yield tv
            dp = DetailPanel(id="detail-panel")
            dp.selected_sephirah = 1
            dp.mode = "sephirah"
            yield dp
        sb = StatusBar(id="status-bar")
        yield sb
        yield Footer()

    def on_mount(self) -> None:
        progress = get_progress()
        self._selected_lesson = progress.get("current_lesson", 1)
        ld = _load_letters()
        self._all_letters = []
        for cat in ["mother_letters", "double_letters", "simple_letters"]:
            for e in ld.get(cat, []):
                self._all_letters.append(e["name"])
        tv = self.query_one("#tree-panel", TreeView)
        tv.selected = 1
        dp = self.query_one("#detail-panel", DetailPanel)
        dp.selected_sephirah = 1
        dp.mode = "sephirah"
        sb = self.query_one("#status-bar", StatusBar)
        sb._refresh()

    def _set_mode(self, mode: str) -> None:
        self._prev_mode = self._mode
        self._mode = mode
        dp = self.query_one("#detail-panel", DetailPanel)
        dp.mode = mode
        sb = self.query_one("#status-bar", StatusBar)
        sb.set_mode(mode)

    def _update_sephirah(self, number: int) -> None:
        self._selected_sephirah = number
        tv = self.query_one("#tree-panel", TreeView)
        tv.selected = number
        dp = self.query_one("#detail-panel", DetailPanel)
        dp.selected_sephirah = number
        sb = self.query_one("#status-bar", StatusBar)
        sb.set_selected(number)

    def action_navigate_up(self) -> None:
        if self._mode == "sephirah":
            self._selected_sephirah = max(1, self._selected_sephirah - 1)
            self._update_sephirah(self._selected_sephirah)
        elif self._mode == "path" and self._connected_paths:
            self._selected_path_idx = max(0, self._selected_path_idx - 1)
            p = self._connected_paths[self._selected_path_idx]
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_path = p.path_number
        elif self._mode == "lesson":
            self._selected_lesson = max(1, self._selected_lesson - 1)
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_lesson = self._selected_lesson
        elif self._mode == "letter" and self._all_letters:
            self._letter_idx = max(0, self._letter_idx - 1)
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_letter = self._all_letters[self._letter_idx]
        elif self._mode == "help":
            self.action_go_back()

    def action_navigate_down(self) -> None:
        if self._mode == "sephirah":
            self._selected_sephirah = min(10, self._selected_sephirah + 1)
            self._update_sephirah(self._selected_sephirah)
        elif self._mode == "path" and self._connected_paths:
            self._selected_path_idx = min(len(self._connected_paths) - 1, self._selected_path_idx + 1)
            p = self._connected_paths[self._selected_path_idx]
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_path = p.path_number
        elif self._mode == "lesson":
            self._selected_lesson = min(12, self._selected_lesson + 1)
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_lesson = self._selected_lesson
        elif self._mode == "letter" and self._all_letters:
            self._letter_idx = min(len(self._all_letters) - 1, self._letter_idx + 1)
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_letter = self._all_letters[self._letter_idx]

    def action_select(self) -> None:
        if self._mode == "sephirah":
            self._connected_paths = paths_for_sephirah(self._selected_sephirah)
            if self._connected_paths:
                self._selected_path_idx = 0
                self._set_mode("path")
                dp = self.query_one("#detail-panel", DetailPanel)
                dp.selected_path = self._connected_paths[0].path_number
        elif self._mode == "path":
            self._set_mode("pathworking")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_path = self._connected_paths[self._selected_path_idx].path_number
        elif self._mode == "curriculum":
            self._set_mode("lesson")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_lesson = self._selected_lesson
        elif self._mode == "lesson":
            from .curriculum import start_lesson
            start_lesson(self._selected_lesson)

    def action_toggle_lesson(self) -> None:
        if self._mode == "lesson":
            self._set_mode("sephirah")
        else:
            p = get_progress()
            self._selected_lesson = p.get("current_lesson", 1)
            self._set_mode("lesson")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_lesson = self._selected_lesson

    def action_cycle_tree_display(self) -> None:
        modes = ["base", "cards", "letters", "paths"]
        tv = self.query_one("#tree-panel", TreeView)
        cur = tv.display_mode
        try:
            idx = modes.index(cur)
            nxt = modes[(idx + 1) % len(modes)]
        except ValueError:
            nxt = "base"
        tv.display_mode = nxt
        sb = self.query_one("#status-bar", StatusBar)
        sb.set_tree_mode(nxt)

    def action_show_correspondences(self) -> None:
        if self._mode == "correspondences":
            self.action_go_back()
        else:
            self._set_mode("correspondences")

    def action_toggle_letters(self) -> None:
        if self._mode == "letter":
            self._set_mode("sephirah")
        else:
            self._set_mode("letter")
            dp = self.query_one("#detail-panel", DetailPanel)
            if self._all_letters:
                dp.selected_letter = self._all_letters[self._letter_idx]

    def action_toggle_natal(self) -> None:
        if self._mode == "natal":
            self._set_mode("sephirah")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.natal_active = False
            sb = self.query_one("#status-bar", StatusBar)
            sb.set_natal(False)
        else:
            self._set_mode("natal")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.natal_active = True
            sb = self.query_one("#status-bar", StatusBar)
            sb.set_natal(True)

    def action_start_pathwork(self) -> None:
        if self._mode == "path" and self._connected_paths:
            p = self._connected_paths[self._selected_path_idx]
            self._set_mode("pathworking")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.selected_path = p.path_number

    def action_show_curriculum(self) -> None:
        if self._mode == "curriculum":
            self._set_mode("sephirah")
        else:
            self._set_mode("curriculum")

    def action_show_help(self) -> None:
        if self._mode == "help":
            self.action_go_back()
        else:
            self._set_mode("help")

    def action_go_back(self) -> None:
        if self._mode == "help":
            self._set_mode(self._prev_mode)
        elif self._mode == "pathworking":
            self._set_mode("path")
            dp = self.query_one("#detail-panel", DetailPanel)
            if self._connected_paths:
                dp.selected_path = self._connected_paths[self._selected_path_idx].path_number
        elif self._mode == "path":
            self._set_mode("sephirah")
        elif self._mode == "correspondences":
            self._set_mode(self._prev_mode if self._prev_mode != "correspondences" else "sephirah")
        elif self._mode == "natal":
            self._set_mode("sephirah")
            dp = self.query_one("#detail-panel", DetailPanel)
            dp.natal_active = False
            sb = self.query_one("#status-bar", StatusBar)
            sb.set_natal(False)
        elif self._mode in ("lesson", "letter", "curriculum"):
            self._set_mode("sephirah")
        else:
            self._set_mode("sephirah")
