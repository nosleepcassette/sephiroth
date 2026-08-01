"""Tree of Life data model."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).parent / "data"
PACKAGE_REF_DIR = Path(__file__).parent / "ref"
REPO_REF_DIR = Path(__file__).parent.parent.parent / "ref"
REF_DIR = REPO_REF_DIR
REF_DIRS = (REPO_REF_DIR, PACKAGE_REF_DIR)


@dataclass(slots=True)
class Sephirah:
    number: int
    name: str
    hebrew: str
    meaning: str
    planet: str
    color: str
    pillar: str  # "left", "middle", "right"
    position: tuple[float, float]
    description: str


@dataclass(slots=True)
class Path:
    path_number: int
    letter: str
    letter_name: str
    letter_meaning: str
    card: str
    card_number: int
    connects: tuple[int, int]  # (from_sephirah, to_sephirah)
    astrology: str
    element: str
    from_name: str = ""
    to_name: str = ""


def _load_sephiroth() -> list[Sephirah]:
    with open(DATA_DIR / "sephiroth.json", "r") as f:
        raw = json.load(f)
    result = []
    for s in raw:
        result.append(Sephirah(
            number=s["number"],
            name=s["name"],
            hebrew=s["hebrew"],
            meaning=s["meaning"],
            planet=s["planet"],
            color=s["color"],
            pillar=s["pillar"],
            position=tuple(s["position"]),
            description=s["description"],
        ))
    return result


def _load_paths() -> list[Path]:
    with open(DATA_DIR / "paths.json", "r") as f:
        raw = json.load(f)
    result = []
    for p in raw:
        result.append(Path(
            path_number=p["path"],
            letter=p["letter"],
            letter_name=p["letter_name"],
            letter_meaning=p["letter_meaning"],
            card=p["card"],
            card_number=p["card_number"],
            connects=tuple(p["connects"]),
            astrology=p["astrology"],
            element=p["element"],
        ))
    # Fill in names from sephiroth
    sephiroth = _load_sephiroth()
    name_map = {s.number: s.name for s in sephiroth}
    for p in result:
        p.from_name = name_map.get(p.connects[0], "?")
        p.to_name = name_map.get(p.connects[1], "?")
    return result


def _load_tarot_mapping() -> dict:
    with open(DATA_DIR / "tarot_mapping.json", "r") as f:
        return json.load(f)


# Module-level singletons
SEPHIROTH: list[Sephirah] = _load_sephiroth()
PATHS: list[Path] = _load_paths()
TAROT_MAPPING: dict = _load_tarot_mapping()

# Lookup helpers
SEPHIRAH_BY_NAME: dict[str, Sephirah] = {s.name.lower(): s for s in SEPHIROTH}
SEPHIRAH_BY_NUMBER: dict[int, Sephirah] = {s.number: s for s in SEPHIROTH}
PATH_BY_NUMBER: dict[int, Path] = {p.path_number: p for p in PATHS}
PATH_BY_LETTER: dict[str, Path] = {p.letter_name.lower(): p for p in PATHS}
PATH_BY_CARD: dict[str, Path] = {p.card.lower(): p for p in PATHS}

# Lightning flash order (the descent of creation)
LIGHTNING_FLASH = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]


def get_sephirah(query: str | int) -> Optional[Sephirah]:
    """Look up a sephirah by number, name, or Hebrew name."""
    if isinstance(query, int):
        return SEPHIRAH_BY_NUMBER.get(query)
    q = query.strip().lower()
    if q.isdigit():
        return SEPHIRAH_BY_NUMBER.get(int(q))
    result = SEPHIRAH_BY_NAME.get(q)
    if result:
        return result
    # Try Hebrew
    for s in SEPHIROTH:
        if s.hebrew == query.strip():
            return s
    return None


def get_path(query: str | int) -> Optional[Path]:
    """Look up a path by number, letter name, or card name."""
    if isinstance(query, int):
        return PATH_BY_NUMBER.get(query)
    q = query.strip().lower()
    if q.isdigit():
        return PATH_BY_NUMBER.get(int(q))
    # Try card name
    result = PATH_BY_CARD.get(q)
    if result:
        return result
    # Try removing "the " prefix
    if q.startswith("the "):
        result = PATH_BY_CARD.get(q[4:])
        if result:
            return result
    # Try letter name
    result = PATH_BY_LETTER.get(q)
    if result:
        return result
    return None


def paths_for_sephirah(number: int) -> list[Path]:
    """Get all paths connected to a given sephirah."""
    return [p for p in PATHS if number in p.connects]


def get_reference_art(name: str = "treeoflife") -> str:
    """Load a reference ASCII art file."""
    path = get_reference_art_path(name)
    if path.exists():
        return path.read_text()
    return f"(reference art '{name}' not found)"


def get_reference_art_path(name: str = "treeoflife") -> Path:
    """Find a reference art file, preferring repo-local editable refs."""
    for ref_dir in REF_DIRS:
        path = ref_dir / f"{name}.txt"
        if path.exists():
            return path
    return REF_DIRS[0] / f"{name}.txt"


def has_reference_art(name: str = "treeoflife") -> bool:
    """Return whether a reference art file exists in any supported ref dir."""
    return get_reference_art_path(name).exists()
