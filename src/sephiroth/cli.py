"""sephiroth CLI — Walk the Tree of Life."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from .tree import get_sephirah, get_path, SEPHIROTH, PATHS
from .render import (
    render_tree_base,
    render_tree_paths,
    render_tree_cards,
    render_tree_letters,
    render_tree_art,
    render_sephirah_detail,
    render_path_detail,
)

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    HAS_RICH = True
except ImportError:
    HAS_RICH = False


def _console():
    return Console() if HAS_RICH else None


def _print(text: str, no_rich: bool = False):
    """Print with Rich panel if available, plain text otherwise."""
    if HAS_RICH and not no_rich:
        con = _console()
        con.print(text)
    else:
        click.echo(text)


@click.group(invoke_without_command=True)
@click.option("--cards", is_flag=True, help="Show tarot cards on paths")
@click.option("--letters", is_flag=True, help="Show Hebrew letters on paths")
@click.option("--paths", is_flag=True, help="Show path numbers on lines")
@click.option("--art", is_flag=True, help="Show hi-res ASCII art version")
@click.option("--no-rich", is_flag=True, help="Disable rich output")
@click.option("--natal", is_flag=True, help="Show natal chart overlay (maps' chart)")
@click.pass_context
def main(ctx, cards, letters, paths, art, no_rich, natal):
    """Walk the Tree of Life. Study the ten sephiroth and twenty-two paths."""
    if ctx.invoked_subcommand is not None:
        return
    
    # Natal overlay
    if natal:
        from .natal_teaching import render_natal_teaching
        result = render_natal_teaching()
        _print(result, no_rich)
        return
    
    # Default: show the tree
    if art:
        click.echo(render_tree_art())
        return
    
    if cards:
        click.echo(render_tree_cards())
        return
    
    if letters:
        click.echo(render_tree_letters())
        return
    
    if paths:
        click.echo(render_tree_paths())
        return
    
    # Base tree with optional rich coloring
    tree_text = render_tree_base()
    
    if HAS_RICH and not no_rich:
        con = _console()
        con.print(Panel(tree_text, title="⛩ Tree of Life", border_style="bright_yellow", padding=(1, 2)))
    else:
        click.echo(tree_text)


@main.command()
@click.argument("name", required=False, default="maps")
@click.option("--no-rich", is_flag=True, help="Disable rich output")
def natal(name, no_rich):
    """Show a natal chart mapped to the Tree as Kabbalistic teaching.
    
    \b
    Examples:
      sefirot natal           Your chart on the Tree (maps)
      sefirot natal sarah     Someone else's chart
    """
    from .natal_teaching import render_natal_teaching, get_available_profiles
    result = render_natal_teaching(name)
    _print(result, no_rich)


@main.command()
@click.argument("query")
def sephirah(query):
    """Look up a sephirah by name, number, or Hebrew."""
    s = get_sephirah(query)
    if s is None:
        click.echo(f"Sephirah not found: {query}", err=True)
        sys.exit(1)
    
    detail = render_sephirah_detail(s)
    _print(detail)


@main.command()
@click.argument("query")
def path(query):
    """Look up a path by number, letter, or card name."""
    p = get_path(query)
    if p is None:
        click.echo(f"Path not found: {query}", err=True)
        sys.exit(1)
    
    detail = render_path_detail(p)
    _print(detail)


@main.command()
@click.argument("query")
@click.option("--personal", is_flag=True, help="Open personal dive instead of universal")
def dive(query, personal):
    """Open the deep dive for a card's path."""
    p = get_path(query)
    if p is None:
        click.echo(f"Card/path not found: {query}", err=True)
        sys.exit(1)
    
    slug = p.card.lower().replace(" ", "-")
    teach_dir = Path.home() / "readings" / "teach"
    
    if personal:
        dive_file = teach_dir / f"{slug}-personal-dive.md"
        label = "Personal"
    else:
        dive_file = teach_dir / f"{slug}-deep-dive.md"
        label = "Universal"
    
    if not dive_file.exists():
        click.echo(f"{label} dive not found: {dive_file}", err=True)
        click.echo(f"  It may not have been written yet. The cron job writes one card per day.")
        sys.exit(1)
    
    # Cat the file
    click.echo_via_pager(dive_file.read_text())


@main.command()
@click.argument("query")
def search(query):
    """Search sephiroth and paths by any attribute."""
    results = []
    q = query.strip().lower()
    
    # Search sephiroth
    for s in SEPHIROTH:
        searchable = f"{s.number} {s.name} {s.hebrew} {s.meaning} {s.planet} {s.color} {s.pillar} {s.description}".lower()
        if q in searchable:
            results.append(("sephirah", s.number, s.name))
    
    # Search paths
    for p in PATHS:
        searchable = f"{p.path_number} {p.letter} {p.letter_name} {p.letter_meaning} {p.card} {p.astrology} {p.element} {p.from_name} {p.to_name}".lower()
        if q in searchable:
            results.append(("path", p.path_number, f"{p.letter_name} → {p.card}"))
    
    if not results:
        click.echo(f"No results for: {query}")
        return
    
    for kind, num, name in results:
        click.echo(f"  {kind:>8} {num:2d} {name}")


# ── Kabbalah Teaching Commands ──────────────────────────────────────────


@main.command()
@click.argument("topic", required=False)
@click.option("--no-rich", is_flag=True, help="Disable rich output")
def learn(topic, no_rich):
    """Study Kabbalistic concepts: ein-sof, tzimtzum, shevirah, tikkun, worlds, pillars, triads, lightning, daat.
    
    \b
    Examples:
      sefirot learn ein-sof     The Infinite before creation
      sefirot learn tzimtzum    The divine contraction
      sefirot learn shevirah    The breaking of the vessels
      sefirot learn tikkun      Repair of the world
      sefirot learn worlds      The Five Worlds
      sefirot learn pillars     The Three Pillars
      sefirot learn triads      The Three Triads
      sefirot learn lightning   The Lightning Flash
      sefirot learn daat        The invisible sephirah
    """
    from . import kabbalah
    
    topics = {
        "ein-sof": ("Ein Sof", kabbalah.ein_sof),
        "ein_sof": ("Ein Sof", kabbalah.ein_sof),
        "einsof": ("Ein Sof", kabbalah.ein_sof),
        "tzimtzum": ("Tzimtzum", kabbalah.tzimtzum),
        "contraction": ("Tzimtzum", kabbalah.tzimtzum),
        "shevirah": ("Shevirat Ha-Kelim", kabbalah.shevirah),
        "breaking": ("Shevirat Ha-Kelim", kabbalah.shevirah),
        "vessels": ("Shevirat Ha-Kelim", kabbalah.shevirah),
        "tikkun": ("Tikkun Olam", kabbalah.tikkun),
        "repair": ("Tikkun Olam", kabbalah.tikkun),
        "worlds": ("Five Worlds", None),
        "olamot": ("Five Worlds", None),
        "pillars": ("Three Pillars", None),
        "triads": ("Three Triads", None),
        "lightning": ("Lightning Flash", None),
        "flash": ("Lightning Flash", None),
        "daat": ("Da'at", kabbalah.daat),
        "da'at": ("Da'at", kabbalah.daat),
        "knowledge": ("Da'at", kabbalah.daat),
    }
    
    if topic is None:
        # Show overview
        lines = []
        lines.append(f"{'═' * 60}")
        lines.append(f"  KABBALAH — The Teaching of Reception")
        lines.append(f"  קבלה")
        lines.append(f"{'═' * 60}")
        lines.append(f"")
        lines.append(f"  Kabbalah means 'reception' — not what you read,")
        lines.append(f"  but what you are able to receive.")
        lines.append(f"")
        lines.append(f"  The core narrative:")
        lines.append(f"")
        lines.append(f"  Ein Sof (the Infinite) contracts (Tzimtzum)")
        lines.append(f"    → Light flows into vessels (Sephiroth)")
        lines.append(f"    → The vessels break (Shevirat Ha-Kelim)")
        lines.append(f"    → Sparks scatter into matter")
        lines.append(f"    → We gather them back (Tikkun Olam)")
        lines.append(f"")
        lines.append(f"  The structure of reality:")
        lines.append(f"    Five Worlds — from Adam Kadmon to Assiyah")
        lines.append(f"    Three Pillars — Severity, Balance, Mercy")
        lines.append(f"    Three Triads — Supernal, Ethical, Astral")
        lines.append(f"    Lightning Flash — the path of emanation")
        lines.append(f"    Da'at — the knowledge in the Abyss")
        lines.append(f"")
        lines.append(f"  Topics to explore:")
        for key, (name, _) in topics.items():
            if "-" not in key and "_" not in key:  # skip aliases
                lines.append(f"    sefirot learn {key:14s} {name}")
        lines.append(f"")
        _print("\n".join(lines), no_rich)
        return
    
    key = topic.lower().strip()
    if key not in topics:
        click.echo(f"Unknown topic: {topic}", err=True)
        click.echo(f"Available: {', '.join(sorted(set(topics.keys())))}")
        sys.exit(1)
    
    name, getter = topics[key]
    
    if key in ("worlds", "olamot"):
        result = kabbalah.render_five_worlds()
    elif key in ("pillars",):
        result = kabbalah.render_pillars()
    elif key in ("triads",):
        result = kabbalah.render_triads()
    elif key in ("lightning", "flash"):
        result = kabbalah.render_lightning_flash()
    elif getter is not None:
        data = getter()
        result = kabbalah.render_concept(name, data)
    else:
        result = f"No content for {name}"
    
    _print(result, no_rich)


@main.command()
@click.argument("path_number", required=False, type=int)
@click.option("--no-rich", is_flag=True, help="Disable rich output")
def pathwork(path_number, no_rich):
    """Walk a path on the Tree through guided visualization.
    
    \b
    Examples:
      sefirot pathwork          Show the pathworking method
      sefirot pathwork 13       Walk Path 13 (The High Priestess)
      sefirot pathwork 32       Walk Path 32 (The World)
    """
    from . import kabbalah
    
    result = kabbalah.render_pathworking(path_number)
    _print(result, no_rich)


@main.command()
@click.option("--lesson", "lesson_id", type=int, default=None, help="Jump to a specific lesson")
@click.option("--full", is_flag=True, help="Show all sections including practice and reflection")
@click.option("--practice", "show_practice", is_flag=True, help="Show practice exercises only")
@click.option("--complete", is_flag=True, help="Mark current lesson as completed")
@click.option("--reset", is_flag=True, help="Reset all progress")
@click.option("--no-rich", is_flag=True, help="Disable rich output")
def study(lesson_id, full, show_practice, complete, reset, no_rich):
    """Walk the Kabbalah curriculum from Malkuth to Ein Sof.
    
    \b
    Examples:
      sefirot study             Continue where you left off
      sefirot study --lesson 3  Jump to a specific lesson
      sefirot study --full      Show teaching + practice + reflection
      sefirot study --complete  Mark current lesson as done
      sefirot study --reset     Start over
    """
    from .curriculum import (
        get_progress, get_next_lesson, get_lesson_by_id,
        complete_lesson, reset_progress, render_lesson,
        render_curriculum_overview, start_lesson,
    )
    
    if reset:
        progress = reset_progress()
        click.echo("Progress reset. Starting from Lesson 1.")
        click.echo(f"")
        lesson = get_lesson_by_id(1)
        if lesson:
            _print(render_lesson(lesson, show_all=full), no_rich)
        return
    
    if complete:
        progress = get_progress()
        current = progress.get("current_lesson", 1)
        progress = complete_lesson(current)
        click.echo(f"Lesson {current} completed! Moving to Lesson {progress['current_lesson']}.")
        click.echo(f"")
        next_lesson = get_next_lesson()
        if next_lesson:
            start_lesson(next_lesson["id"])
            _print(render_lesson(next_lesson, show_all=full), no_rich)
        else:
            click.echo("You have completed the curriculum. Tikkun continues.")
        return
    
    if lesson_id is not None:
        lesson = get_lesson_by_id(lesson_id)
        if lesson is None:
            click.echo(f"Lesson {lesson_id} not found.", err=True)
            sys.exit(1)
        start_lesson(lesson_id)
        _print(render_lesson(lesson, show_all=full or show_practice), no_rich)
        return
    
    # Default: show current lesson or overview
    progress = get_progress()
    current = progress.get("current_lesson", 1)
    lesson = get_lesson_by_id(current)
    
    if lesson is None:
        # Show overview if no current lesson
        _print(render_curriculum_overview(), no_rich)
    else:
        _print(render_lesson(lesson, show_all=full or show_practice), no_rich)


@main.command()
@click.argument("query")
@click.option("--no-rich", is_flag=True, help="Disable rich output")
def correspondences(query, no_rich):
    """Show the full Liber 777 correspondence table for a sephirah or path.
    
    \b
    Examples:
      sefirot correspondences kether     Full table for a sephirah
      sefirot correspondences 13         Full table for a path
      sefirot correspondences "the fool" By tarot card name
    """
    import json
    from .tree import get_sephirah, get_path, SEPHIROTH, PATHS
    
    with open(Path(__file__).parent / "data" / "correspondences.json", "r") as f:
        corr_data = json.load(f)
    
    # Try to identify what the query refers to
    s = get_sephirah(query)
    p = get_path(query)
    
    if s:
        entry = corr_data["sephiroth"].get(str(s.number))
        if not entry:
            click.echo(f"No correspondence data for {s.name}", err=True)
            sys.exit(1)
        
        lines = []
        lines.append(f"{'═' * 60}")
        lines.append(f"  CORRESPONDENCES: [{s.number:02d}] {s.name.upper()}")
        lines.append(f"  {s.hebrew}")
        lines.append(f"{'═' * 60}")
        lines.append(f"")
        for key, value in entry.items():
            label = key.replace("_", " ").title()
            if isinstance(value, dict):
                # e.g. divine_name has hebrew + transliteration
                parts = [f"{k}: {v}" for k, v in value.items()]
                lines.append(f"  {label:20s} {' | '.join(parts)}")
            else:
                lines.append(f"  {label:20s} {value}")
        lines.append(f"")
        _print("\n".join(lines), no_rich)
        
    elif p:
        entry = corr_data["paths"].get(str(p.path_number))
        if not entry:
            click.echo(f"No correspondence data for Path {p.path_number}", err=True)
            sys.exit(1)
        
        lines = []
        lines.append(f"{'═' * 60}")
        lines.append(f"  CORRESPONDENCES: Path {p.path_number} · {p.card}")
        lines.append(f"  {p.letter} {p.letter_name}")
        lines.append(f"{'═' * 60}")
        lines.append(f"")
        for key, value in entry.items():
            label = key.replace("_", " ").title()
            if isinstance(value, dict):
                parts = [f"{k}: {v}" for k, v in value.items()]
                lines.append(f"  {label:20s} {' | '.join(parts)}")
            else:
                lines.append(f"  {label:20s} {value}")
        lines.append(f"")
        _print("\n".join(lines), no_rich)
        
    else:
        click.echo(f"Cannot identify: {query}", err=True)
        click.echo(f"Try a sephirah name, number, path number, or tarot card name.")
        sys.exit(1)


@main.command()
def walk():
    """Launch the interactive Tree explorer (TUI)."""
    try:
        from .tui import SephirothApp
        app = SephirothApp()
        app.run()
    except ImportError:
        click.echo("Textual is required for the TUI. Install with: pip install textual", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
