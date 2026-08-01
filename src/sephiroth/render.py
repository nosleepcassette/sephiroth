"""Tree of Life rendering — Unicode box-drawing based on maps' hand-crafted templates."""

from __future__ import annotations

import json
from pathlib import Path as _PathLib

from .tree import (
    SEPHIROTH, PATHS, TAROT_MAPPING, Sephirah, Path,
    get_reference_art, has_reference_art, paths_for_sephirah,
)

# Card art from decompiled augury deck
_ART_JSON = _PathLib.home() / "atlas" / "readings" / "tarot-ascii-art.json"
_art_cache: dict | None = None


def _load_card_art() -> dict:
    global _art_cache
    if _art_cache is not None:
        return _art_cache
    if _ART_JSON.exists():
        with open(_ART_JSON, "r") as f:
            _art_cache = json.load(f)
    else:
        _art_cache = {}
    return _art_cache


def get_card_art(card_name: str) -> str | None:
    """Get ASCII art for a tarot card by name."""
    art = _load_card_art()
    slug = card_name.lower().replace(" ", "-").replace(",", "")
    return art.get(slug)


def render_tree_base() -> str:
    """Render the base Tree of Life using the hand-crafted treeoflife.txt template."""
    return get_reference_art("treeoflife")


def render_tree_paths() -> str:
    """Render the Tree with path numbers on connecting lines."""
    return get_reference_art("treeoflife-paths")


def render_tree_cards() -> str:
    """Render the Tree with tarot card names on paths."""
    if has_reference_art("treeoflife-cards"):
        return get_reference_art("treeoflife-cards")
    return render_tree_cards_generated()


def render_tree_cards_generated() -> str:
    """Generate a card overlay from the path template."""
    base = render_tree_paths()
    for path in PATHS:
        old = f"({path.path_number})"
        card_short = _abbreviate_card(path.card)
        base = base.replace(old, card_short, 1)
    return base


def render_tree_letters() -> str:
    """Render the Tree with Hebrew letters on paths."""
    if has_reference_art("treeoflife-letters"):
        return get_reference_art("treeoflife-letters")
    return render_tree_letters_generated()


def render_tree_letters_generated() -> str:
    """Generate a Hebrew-letter overlay from the path template."""
    base = render_tree_paths()
    for path in PATHS:
        old = f"({path.path_number})"
        base = base.replace(old, path.letter, 1)
    return base


def render_tree_art() -> str:
    """Render the hi-res ASCII art version."""
    return get_reference_art("treeoflife-hires")


def _abbreviate_card(name: str) -> str:
    """Abbreviate a card name to fit in the tree diagram."""
    abbrevs = {
        "The Fool": "Fool",
        "The Magician": "Magus",
        "The High Priestess": "HP",
        "The Empress": "Empres",
        "The Emperor": "Emper",
        "The Hierophant": "Hieroph",
        "The Lovers": "Lovers",
        "The Chariot": "Chriot",
        "Strength": "Strgth",
        "The Hermit": "Hermit",
        "Wheel of Fortune": "Wheel",
        "Justice": "Justce",
        "The Hanged Man": "HangMn",
        "Death": "Death",
        "Temperance": "Temper",
        "The Devil": "Devil",
        "The Tower": "Tower",
        "The Star": "Star",
        "The Moon": "Moon",
        "The Sun": "Sun",
        "Judgement": "Judge",
        "The World": "World",
    }
    return abbrevs.get(name, name[:6])


def render_sephirah_detail(s: Sephirah) -> str:
    """Render detailed information about a single sephirah."""
    pillar_emoji = {"left": "◀", "middle": "◆", "right": "▶"}
    lines = []
    lines.append(f"{'═' * 50}")
    lines.append(f"  {pillar_emoji.get(s.pillar, '●')} [{s.number:02d}] {s.name.upper()}")
    lines.append(f"  {s.hebrew}")
    lines.append(f"{'═' * 50}")
    lines.append(f"")
    lines.append(f"  Meaning:     {s.meaning}")
    lines.append(f"  Planet:      {s.planet}")
    lines.append(f"  Color:       {s.color}")
    lines.append(f"  Pillar:      {s.pillar.capitalize()} Pillar")
    lines.append(f"  Position:    ({s.position[0]}, {s.position[1]})")
    lines.append(f"")
    lines.append(f"  {s.description}")
    lines.append(f"")
    
    # Connected paths
    connected = paths_for_sephirah(s.number)
    if connected:
        lines.append(f"  Connected Paths ({len(connected)}):")
        lines.append(f"  {'─' * 46}")
        for p in connected:
            other = p.from_name if p.to_name == s.name else p.to_name
            direction = "↑" if s.number < max(p.connects) else "↓"
            lines.append(f"  Path {p.path_number:2d} · {p.letter} {p.letter_name} · {p.card}")
            lines.append(f"          {direction} {s.name} ↔ {other}")
            lines.append(f"          Astrology: {p.astrology} · Element: {p.element}")
            lines.append(f"")
    
    return "\n".join(lines)


def render_path_detail(p: Path) -> str:
    """Render detailed information about a single path."""
    lines = []
    lines.append(f"{'═' * 50}")
    lines.append(f"  PATH {p.path_number}: {p.letter} {p.letter_name}")
    lines.append(f"  {p.card} ({p.card_number})")
    lines.append(f"{'═' * 50}")
    lines.append(f"")
    lines.append(f"  Letter:       {p.letter} ({p.letter_name})")
    lines.append(f"  Meaning:      {p.letter_meaning}")
    lines.append(f"  Card:         {p.card} (Major Arcana {p.card_number})")
    lines.append(f"  Connects:     {p.from_name} ({p.connects[0]}) → {p.to_name} ({p.connects[1]})")
    lines.append(f"  Astrology:    {p.astrology}")
    lines.append(f"  Element:      {p.element}")
    lines.append(f"")
    
    # Card art
    art = get_card_art(p.card)
    if art:
        lines.append(f"  Card Art:")
        lines.append(f"  {'─' * 46}")
        for art_line in art.split("\n"):
            lines.append(f"  {art_line}")
        lines.append(f"")
    
    # Deep dive cross-reference
    slug = p.card.lower().replace(" ", "-")
    teach_dir = _PathLib.home() / "readings" / "teach"
    
    universal_dive = teach_dir / f"{slug}-deep-dive.md"
    personal_dive = teach_dir / f"{slug}-personal-dive.md"
    
    lines.append(f"  Deep Dives:")
    if universal_dive.exists():
        lines.append(f"  ✓ Universal:  ~/readings/teach/{slug}-deep-dive.md")
    else:
        lines.append(f"  ✗ Universal:  not yet written")
    if personal_dive.exists():
        lines.append(f"  ✓ Personal:   ~/readings/teach/{slug}-personal-dive.md")
    else:
        lines.append(f"  ✗ Personal:   not yet written")
    lines.append(f"")
    lines.append(f"  Use 'sephiroth dive \"{p.card}\"' to read.")
    
    return "\n".join(lines)
