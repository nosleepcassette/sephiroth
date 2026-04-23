"""Kabbalah teaching engine — the substance behind the structure.

This module provides the actual esoteric content: Ein Sof, Tzimtzum,
the Five Worlds, the Three Pillars, the triads, the lightning flash,
Da'at, Shevirat Ha-Kelim, Tikkun Olam, and pathworking meditations.
"""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


def _load(name: str) -> dict:
    with open(DATA_DIR / name, "r") as f:
        return json.load(f)


# ── Core Kabbalistic Concepts ──────────────────────────────────────────


def ein_sof() -> dict:
    """Ein Sof — the Infinite before emanation."""
    return _load("kabbalah.json")["ein_sof"]


def tzimtzum() -> dict:
    """Tzimtzum — the divine contraction."""
    return _load("kabbalah.json")["tzimtzum"]


def shevirah() -> dict:
    """Shevirat Ha-Kelim — the breaking of the vessels."""
    return _load("kabbalah.json")["shevirah"]


def tikkun() -> dict:
    """Tikkun Olam — repair of the world."""
    return _load("kabbalah.json")["tikkun"]


def five_worlds() -> list[dict]:
    """The Five Worlds — Adam Kadmon through Assiyah."""
    return _load("kabbalah.json")["five_worlds"]["worlds"]


def daat() -> dict:
    """Da'at — the invisible sephirah in the Abyss."""
    return _load("pillars.json")["daat"]


# ── Pillar System ──────────────────────────────────────────────────────


def pillars() -> dict:
    """The Three Pillars — Severity, Balance, Mercy."""
    return _load("pillars.json")["three_pillars"]


def triads() -> list[dict]:
    """The Three Triads — Supernal, Ethical, Astral."""
    return _load("pillars.json")["triads"]


def lightning_flash() -> dict:
    """The Lightning Flash — the path of emanation."""
    return _load("pillars.json")["lightning_flash"]


# ── Pathworking ────────────────────────────────────────────────────────


def pathworking_all() -> dict:
    """All pathworking prompts and method."""
    return _load("pathworking.json")["pathworking"]


def pathworking_for(path_number: int) -> dict | None:
    """Get the pathworking prompt for a specific path."""
    pw = pathworking_all()
    return pw["paths"].get(str(path_number))


# ── Rendering ──────────────────────────────────────────────────────────


def render_concept(name: str, data: dict) -> str:
    """Render a Kabbalistic concept as formatted text."""
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  {name.upper()}")
    lines.append(f"  {data.get('hebrew', '')}")
    lines.append(f"  {data.get('meaning', '')}")
    lines.append(f"{'═' * 60}")
    lines.append(f"")
    lines.append(f"  {data.get('description', '')}")
    lines.append(f"")

    # Key concepts
    if "key_concepts" in data:
        lines.append(f"  Key Concepts:")
        for c in data["key_concepts"]:
            lines.append(f"    • {c}")
        lines.append(f"")

    # Stages
    if "stages" in data:
        lines.append(f"  Stages:")
        for s in data["stages"]:
            lines.append(f"    {s}")
        lines.append(f"")

    # Practices
    if "practices" in data:
        lines.append(f"  Practices:")
        for p in data["practices"]:
            lines.append(f"    • {p}")
        lines.append(f"")

    # Connections
    if "connections" in data:
        lines.append(f"  Connections:")
        for k, v in data["connections"].items():
            lines.append(f"    {k}: {v}")
        lines.append(f"")

    return "\n".join(lines)


def render_five_worlds() -> str:
    """Render the Five Worlds."""
    worlds = five_worlds()
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  THE FIVE WORLDS (Olamot)")
    lines.append(f"  עולמות")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    for w in worlds:
        lines.append(f"  ┌─────────────────────────────────────────────")
        lines.append(f"  │ {w['name']}  {w['hebrew']}")
        lines.append(f"  │ Meaning: {w['meaning']}")
        lines.append(f"  │ Level: {w['level']}")
        if "element" in w:
            lines.append(f"  │ Element: {w['element']}")
        if "correspondence" in w:
            lines.append(f"  │ YHWH: {w['correspondence']}")
        lines.append(f"  │ Sephiroth: {w.get('sephiroth', '—')}")
        lines.append(f"  │")
        # Word-wrap the description
        desc = w.get("description", "")
        words = desc.split()
        current = "  │ "
        for word in words:
            if len(current) + len(word) + 1 > 55:
                lines.append(current)
                current = f"  │ {word}"
            else:
                current += f" {word}" if current != "  │ " else f"{word}"
        if current.strip():
            lines.append(current)
        lines.append(f"  └─────────────────────────────────────────────")
        lines.append(f"")

    return "\n".join(lines)


def render_pillars() -> str:
    """Render the Three Pillars."""
    p = pillars()
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  THE THREE PILLARS")
    lines.append(f"  שלוש עמודים")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    for key in ["left", "middle", "right"]:
        pillar = p[key]
        marker = {"left": "◀", "middle": "◆", "right": "▶"}[key]
        lines.append(f"  {marker} {pillar['name']}  ({pillar['hebrew']})")
        lines.append(f"  {marker} {pillar['meaning']}")
        lines.append(f"  {marker} Sephiroth: {', '.join(pillar['sephirah_names'])}")
        lines.append(f"  {marker} Temple Pillar: {pillar['pillar_name']}")
        lines.append(f"  {marker} Color: {pillar['color']}")
        lines.append(f"  {marker} Direction: {pillar['direction']}")
        lines.append(f"")
        # Word-wrap description
        desc = pillar.get("description", "")
        words = desc.split()
        current = "    "
        for word in words:
            if len(current) + len(word) + 1 > 56:
                lines.append(current)
                current = f"    {word}"
            else:
                current += f" {word}" if current != "    " else f"{word}"
        if current.strip():
            lines.append(current)
        lines.append(f"")
        # Shadow
        if "shadow" in pillar:
            lines.append(f"  ⚠ Shadow: {pillar['shadow']}")
            lines.append(f"")

    return "\n".join(lines)


def render_triads() -> str:
    """Render the three triads."""
    ts = triads()
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  THE THREE TRIADS")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    for t in ts:
        lines.append(f"  ┌─ {t['name']}")
        lines.append(f"  │ {', '.join(t['sephirah_names'])}")
        lines.append(f"  │ World: {t['world']}")
        lines.append(f"  │")
        # Word-wrap
        desc = t.get("meaning", "")
        words = desc.split()
        current = "  │ "
        for word in words:
            if len(current) + len(word) + 1 > 55:
                lines.append(current)
                current = f"  │ {word}"
            else:
                current += f" {word}" if current != "  │ " else f"{word}"
        if current.strip():
            lines.append(current)
        lines.append(f"  │")
        if "tarot_correspondence" in t:
            lines.append(f"  │ Tarot: {t['tarot_correspondence']}")
        lines.append(f"  └─────────────────────────────────────────────")
        lines.append(f"")

    return "\n".join(lines)


def render_lightning_flash() -> str:
    """Render the Lightning Flash with visual."""
    lf = lightning_flash()
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  THE LIGHTNING FLASH")
    lines.append(f"  ברק — The Path of Emanation")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    # Visual: show the flash descending
    order = lf["order"]
    names = lf["sephirah_names"]
    for i, (num, name) in enumerate(zip(order, names)):
        prefix = "  ⚡ " if i == 0 else "  ↓  "
        marker = "⚡" if i == 0 else " ↓ "
        if i == len(order) - 1:
            lines.append(f"  ⚡ [{num:02d}] {name} ← MANIFESTATION")
        else:
            lines.append(f"  {marker} [{num:02d}] {name}")

    lines.append(f"")
    # Description
    desc = lf.get("description", "")
    words = desc.split()
    current = "  "
    for word in words:
        if len(current) + len(word) + 1 > 58:
            lines.append(current)
            current = f"  {word}"
        else:
            current += f" {word}" if current != "  " else f"{word}"
    if current.strip():
        lines.append(current)
    lines.append(f"")

    # Countercurrent
    if "countercurrent" in lf:
        cc = lf["countercurrent"]
        lines.append(f"  {'─' * 56}")
        lines.append(f"  THE PATH OF RETURN (Ascending)")
        lines.append(f"  {cc['hebrew']} — {cc['meaning']}")
        lines.append(f"")
        desc2 = cc.get("description", "")
        words2 = desc2.split()
        current2 = "  "
        for word in words2:
            if len(current2) + len(word) + 1 > 58:
                lines.append(current2)
                current2 = f"  {word}"
            else:
                current2 += f" {word}" if current2 != "  " else f"{word}"
        if current2.strip():
            lines.append(current2)
        lines.append(f"")

    return "\n".join(lines)


def render_pathworking(path_number: int | None = None) -> str:
    """Render a pathworking prompt (or the method if no path specified)."""
    pw = pathworking_all()

    if path_number is None:
        # Show the method
        lines = []
        lines.append(f"{'═' * 60}")
        lines.append(f"  PATHWORKING — Walking the Tree")
        lines.append(f"{'═' * 60}")
        lines.append(f"")
        lines.append(f"  {pw['description']}")
        lines.append(f"")
        lines.append(f"  Method:")
        for step in pw["method"]:
            lines.append(f"    {step}")
        lines.append(f"")
        lines.append(f"  Available paths: sefirot pathwork <number>")
        lines.append(f"  Example: sefirot pathwork 13  (The High Priestess)")
        return "\n".join(lines)

    prompt = pathworking_for(path_number)
    if prompt is None:
        return f"No pathworking prompt for path {path_number}."

    from .tree import PATHS
    path_obj = next((p for p in PATHS if p.path_number == path_number), None)

    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  PATHWORKING · Path {path_number}")
    if path_obj:
        lines.append(f"  {path_obj.letter} {path_obj.letter_name} · {path_obj.card}")
    lines.append(f"  {prompt['connects']}")
    lines.append(f"{'═' * 60}")
    lines.append(f"")
    lines.append(f"  Close your eyes. Breathe. Read slowly.")
    lines.append(f"")
    # Render the prompt with line wrapping
    text = prompt.get("prompt", "")
    sentences = text.replace(". ", ".\n").split("\n")
    for sentence in sentences:
        words = sentence.strip().split()
        current = "  "
        for word in words:
            if len(current) + len(word) + 1 > 58:
                lines.append(current)
                current = f"  {word}"
            else:
                current += f" {word}" if current != "  " else f"{word}"
        if current.strip():
            lines.append(current)
    lines.append(f"")

    return "\n".join(lines)
