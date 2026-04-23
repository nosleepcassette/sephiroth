"""Rich-colored Tree of Life rendering."""

from __future__ import annotations

from pathlib import Path

try:
    from rich.console import Console
    from rich.text import Text
    from rich.panel import Panel
    from rich.style import Style
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

from .tree import SEPHIROTH, PATHS, Sephirah, Path

# Sephirah colors for Rich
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

PILLAR_LABELS = {"left": "◀ Passive", "middle": "◆ Middle", "right": "▶ Active"}


def render_rich_tree(console: Console | None = None) -> None:
    """Render the Tree with Rich-colored sephiroth."""
    if not HAS_RICH:
        from .render import render_tree_base
        print(render_tree_base())
        return

    if console is None:
        console = Console()

    from .render import render_tree_base
    tree_text = render_tree_base()

    text = Text()
    for line in tree_text.split("\n"):
        colored_line = _colorize_line(line)
        text.append(colored_line)
        text.append("\n")

    console.print(Panel(text, title="⛩ Tree of Life", border_style="bright_yellow", padding=(1, 2)))


def _colorize_line(line: str) -> Text:
    """Apply color to sephiroth names/numbers in a line."""
    text = Text()
    remaining = line

    # Find all sephiroth references in this line
    # Process them in order of appearance
    matches = []
    for s in SEPHIROTH:
        for pat in [f"[{s.number:02d}]", s.name.upper(), s.hebrew]:
            idx = remaining.find(pat)
            while idx >= 0:
                s_color = SEPHIRAH_COLORS.get(s.number, "white")
                matches.append((idx, idx + len(pat), pat, s_color))
                idx = remaining.find(pat, idx + 1)

    if not matches:
        text.append(line, style=Style(color="grey50"))
        return text

    # Sort by position and colorize
    matches.sort(key=lambda m: m[0])
    pos = 0
    for start, end, pat, color in matches:
        if start > pos:
            text.append(remaining[pos:start], style=Style(color="grey50"))
        text.append(pat, style=Style(color=color, bold=True))
        pos = end

    if pos < len(remaining):
        text.append(remaining[pos:], style=Style(color="grey50"))

    return text
