"""Interactive TUI for sefirot — Walk the Tree of Life."""

from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Footer, Header, Static, RichLog
from textual.binding import Binding
from textual.reactive import reactive
from rich.text import Text
from rich.style import Style
from rich.panel import Panel
from rich.markdown import Markdown

from .tree import SEPHIROTH, PATHS, get_sephirah, get_path, paths_for_sephirah
from .render import render_tree_base
from .kabbalah import render_pathworking, render_concept, ein_sof, daat
from .curriculum import (
    get_progress, get_lesson_by_id, render_lesson,
    render_curriculum_overview, get_next_lesson,
)

DATA_DIR = Path(__file__).parent / "data"


# ── Color mapping ──────────────────────────────────────────────────────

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
    10: "bright_white",
}


class TreeView(Static):
    """The ASCII Tree of Life display with navigation highlighting."""

    selected: reactive[int] = reactive(1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._base_tree = render_tree_base()

    def watch_selected(self, new_selected: int) -> None:
        self.update_display()

    def update_display(self) -> None:
        text = Text()
        selected_name = ""
        for s in SEPHIROTH:
            if s.number == self.selected:
                selected_name = s.name
                break

        for line in self._base_tree.split("\n"):
            # Check if this line contains the selected sephirah
            is_selected_line = False
            for s in SEPHIROTH:
                if s.number == self.selected:
                    patterns = [f"[{s.number:02d}]", s.name.upper(), s.hebrew]
                    for pat in patterns:
                        if pat in line:
                            is_selected_line = True
                            break

            if is_selected_line:
                text.append(line + "\n", style=Style(color="bright_yellow", bold=True))
            else:
                # Dim other sephiroth, brighten structural chars
                found_other = False
                for s in SEPHIROTH:
                    if s.number != self.selected:
                        patterns = [f"[{s.number:02d}]", s.name.upper()]
                        for pat in patterns:
                            if pat in line:
                                color = SEPHIRAH_COLORS.get(s.number, "grey50")
                                text.append(line + "\n", style=Style(color=color))
                                found_other = True
                                break
                    if found_other:
                        break
                if not found_other:
                    text.append(line + "\n", style=Style(color="grey37"))

        self.update(text)


class DetailPanel(Static):
    """The right-side detail panel showing info about the selected item."""

    mode: reactive[str] = reactive("sephirah")  # sephirah, path, lesson, pathworking
    selected_sephirah: reactive[int] = reactive(1)
    selected_path: reactive[int] = reactive(0)
    selected_lesson: reactive[int] = reactive(1)
    natal_active: reactive[bool] = reactive(False)

    def watch_selected_sephirah(self, new_val: int) -> None:
        if self.mode == "sephirah":
            self.update_display()

    def watch_selected_path(self, new_val: int) -> None:
        if self.mode == "path":
            self.update_display()

    def watch_selected_lesson(self, new_val: int) -> None:
        if self.mode == "lesson":
            self.update_display()

    def watch_mode(self, new_mode: str) -> None:
        self.update_display()

    def update_display(self) -> None:
        if self.mode == "sephirah":
            self._show_sephirah()
        elif self.mode == "path":
            self._show_path()
        elif self.mode == "lesson":
            self._show_lesson()
        elif self.mode == "pathworking":
            self._show_pathworking()

    def _show_sephirah(self) -> None:
        s = get_sephirah(str(self.selected_sephirah))
        if not s:
            self.update("No sephirah selected")
            return

        pillar_icon = {"left": "◀", "middle": "◆", "right": "▶"}
        lines = []
        lines.append(f"[bold]{pillar_icon.get(s.pillar, '●')} [{s.number:02d}] {s.name.upper()}[/bold]")
        lines.append(f"[dim]{s.hebrew}[/dim]")
        lines.append("")
        lines.append(f"[bold]Meaning:[/bold]     {s.meaning}")
        lines.append(f"[bold]Planet:[/bold]      {s.planet}")
        lines.append(f"[bold]Color:[/bold]       {s.color}")
        lines.append(f"[bold]Pillar:[/bold]      {s.pillar.capitalize()}")
        lines.append("")
        lines.append(s.description)
        lines.append("")

        # Connected paths
        connected = paths_for_sephirah(s.number)
        if connected:
            lines.append(f"[bold]Connected Paths ({len(connected)}):[/bold]")
            for p in connected:
                other = p.from_name if p.to_name == s.name else p.to_name
                lines.append(f"  [bold]Path {p.path_number:2d}[/bold] · {p.letter} {p.letter_name} · {p.card}")
                lines.append(f"  [dim]  {s.name} ↔ {other} · {p.astrology}[/dim]")

        lines.append("")
        lines.append("[dim]Enter = select path  l = lesson  p = pathwork  n = natal[/dim]")

        self.update("\n".join(lines))

    def _show_path(self) -> None:
        p = get_path(str(self.selected_path))
        if not p:
            self.update("No path selected")
            return

        lines = []
        lines.append(f"[bold]PATH {p.path_number}: {p.letter} {p.letter_name}[/bold]")
        lines.append(f"[bold]{p.card} ({p.card_number})[/bold]")
        lines.append("")
        lines.append(f"[bold]Letter:[/bold]       {p.letter} ({p.letter_name}) — {p.letter_meaning}")
        lines.append(f"[bold]Connects:[/bold]     {p.from_name} → {p.to_name}")
        lines.append(f"[bold]Astrology:[/bold]    {p.astrology}")
        lines.append(f"[bold]Element:[/bold]      {p.element}")
        lines.append("")

        # Pathworking prompt excerpt
        from .kabbalah import pathworking_for
        pw = pathworking_for(p.path_number)
        if pw:
            prompt_text = pw.get("prompt", "")
            excerpt = prompt_text[:200] + "..." if len(prompt_text) > 200 else prompt_text
            lines.append("[bold]Pathworking Excerpt:[/bold]")
            lines.append(f"[dim]{excerpt}[/dim]")
            lines.append("")
            lines.append("[bold]Press p to start full pathworking[/bold]")

        lines.append("")
        lines.append("[dim]Escape = back to sephirah  p = pathwork[/dim]")

        self.update("\n".join(lines))

    def _show_lesson(self) -> None:
        lesson = get_lesson_by_id(self.selected_lesson)
        if not lesson:
            self.update("No lesson found")
            return

        rendered = render_lesson(lesson, show_all=True)
        # Convert to Rich-friendly format
        self.update(rendered)

    def _show_pathworking(self) -> None:
        from .kabbalah import pathworking_for
        pw = pathworking_for(self.selected_path)
        if not pw:
            self.update("No pathworking prompt for this path")
            return

        rendered = render_pathworking(self.selected_path)
        self.update(rendered)


class SephirothApp(App):
    """The interactive Tree of Life explorer."""

    TITLE = "⛩ sefirot — Tree of Life"
    CSS = """
    Screen {
        layout: horizontal;
    }

    #tree-panel {
        width: 60%;
        border: heavy $accent;
        padding: 1 2;
        overflow: auto scroll;
    }

    #detail-panel {
        width: 40%;
        border: heavy $accent;
        padding: 1 2;
        overflow: auto scroll;
    }

    #controls-bar {
        height: 3;
        dock: bottom;
        background: $surface;
        color: $text;
        padding: 0 2;
    }
    """

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("up", "navigate_up", "Up", show=True),
        Binding("down", "navigate_down", "Down", show=True),
        Binding("enter", "select", "Select", show=True),
        Binding("l", "toggle_lesson", "Lesson", show=True),
        Binding("p", "start_pathwork", "Pathwork", show=True),
        Binding("n", "toggle_natal", "Natal", show=True),
        Binding("escape", "go_back", "Back", show=True),
        Binding("q", "quit", "Quit", show=True),
    ]

    def __init__(self):
        super().__init__()
        self._mode = "sephirah"  # sephirah, path, lesson, pathworking
        self._selected_sephirah = 1
        self._selected_path_idx = 0
        self._connected_paths = []
        self._selected_lesson = 1

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            tree_view = TreeView(id="tree-panel")
            tree_view.selected = 1
            yield tree_view
            detail = DetailPanel(id="detail-panel")
            detail.selected_sephirah = 1
            detail.mode = "sephirah"
            yield detail
        yield Footer()

    def on_mount(self) -> None:
        # Load progress for lesson position
        progress = get_progress()
        self._selected_lesson = progress.get("current_lesson", 1)

        # Initialize display
        tree = self.query_one("#tree-panel", TreeView)
        tree.selected = 1
        detail = self.query_one("#detail-panel", DetailPanel)
        detail.selected_sephirah = 1

    def action_navigate_up(self) -> None:
        if self._mode == "sephirah":
            self._selected_sephirah = max(1, self._selected_sephirah - 1)
            self._update_views()
        elif self._mode == "path" and self._connected_paths:
            self._selected_path_idx = max(0, self._selected_path_idx - 1)
            path = self._connected_paths[self._selected_path_idx]
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.selected_path = path.path_number
        elif self._mode == "lesson":
            self._selected_lesson = max(1, self._selected_lesson - 1)
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.selected_lesson = self._selected_lesson

    def action_navigate_down(self) -> None:
        if self._mode == "sephirah":
            self._selected_sephirah = min(10, self._selected_sephirah + 1)
            self._update_views()
        elif self._mode == "path" and self._connected_paths:
            self._selected_path_idx = min(len(self._connected_paths) - 1, self._selected_path_idx + 1)
            path = self._connected_paths[self._selected_path_idx]
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.selected_path = path.path_number
        elif self._mode == "lesson":
            self._selected_lesson = min(12, self._selected_lesson + 1)
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.selected_lesson = self._selected_lesson

    def action_select(self) -> None:
        if self._mode == "sephirah":
            # Switch to path mode, show connected paths
            self._connected_paths = paths_for_sephirah(self._selected_sephirah)
            if self._connected_paths:
                self._selected_path_idx = 0
                self._mode = "path"
                detail = self.query_one("#detail-panel", DetailPanel)
                detail.mode = "path"
                detail.selected_path = self._connected_paths[0].path_number

    def action_toggle_lesson(self) -> None:
        if self._mode == "lesson":
            self._mode = "sephirah"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "sephirah"
        else:
            self._mode = "lesson"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "lesson"
            detail.selected_lesson = self._selected_lesson

    def action_start_pathwork(self) -> None:
        if self._mode == "path" and self._connected_paths:
            path = self._connected_paths[self._selected_path_idx]
            self._mode = "pathworking"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "pathworking"
            detail.selected_path = path.path_number

    def action_toggle_natal(self) -> None:
        detail = self.query_one("#detail-panel", DetailPanel)
        detail.natal_active = not detail.natal_active
        # Re-render with natal overlay info
        if detail.natal_active:
            from .natal import render_natal_overlay
            self.app.bell()  # audio feedback

    def action_go_back(self) -> None:
        if self._mode == "pathworking":
            self._mode = "path"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "path"
        elif self._mode == "path":
            self._mode = "sephirah"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "sephirah"
        elif self._mode == "lesson":
            self._mode = "sephirah"
            detail = self.query_one("#detail-panel", DetailPanel)
            detail.mode = "sephirah"

    def _update_views(self) -> None:
        tree = self.query_one("#tree-panel", TreeView)
        tree.selected = self._selected_sephirah
        detail = self.query_one("#detail-panel", DetailPanel)
        detail.selected_sephirah = self._selected_sephirah
