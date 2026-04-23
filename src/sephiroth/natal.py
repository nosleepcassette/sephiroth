"""Natal chart overlay for the Tree of Life.

Maps astrological placements to Tree paths, highlighting which paths
are most activated in a person's natal chart.
"""

from __future__ import annotations

from .tree import PATHS, Path

# maps' natal placements mapped to their zodiac signs
# Each sign corresponds to a Tree path
SIGN_TO_PATH = {}
for p in PATHS:
    # Most paths have a zodiac sign as their astro association
    astro = p.astrology.lower()
    if astro in ["air", "water", "fire", "earth"]:
        continue  # elemental associations, not zodiac
    if astro not in SIGN_TO_PATH:
        SIGN_TO_PATH[astro] = p

# maps' natal data
MAPS_NATAL = {
    "Sun": {"sign": "virgo", "degree": 6, "house": 10},
    "Moon": {"sign": "sagittarius", "degree": 24, "house": 12},
    "Mercury": {"sign": "virgo", "degree": 22, "house": 10},
    "Venus": {"sign": "leo", "degree": 18, "house": 9},
    "Mars": {"sign": "taurus", "degree": 5, "house": 6},
    "Jupiter": {"sign": "leo", "degree": 16, "house": 8},
    "Saturn": {"sign": "capricorn", "degree": 19, "house": 2},
    "Uranus": {"sign": "capricorn", "degree": 18, "house": 1},
    "Neptune": {"sign": "capricorn", "degree": 18, "house": 1},
    "Pluto": {"sign": "scorpio", "degree": 15, "house": 12},
    "North Node": {"sign": "aquarius", "degree": 8, "house": 3},
}


def get_natal_paths(natal_data: dict | None = None) -> list[dict]:
    """Get all Tree paths activated by a natal chart.
    
    Returns a list of dicts with planet, sign, path info.
    """
    if natal_data is None:
        natal_data = MAPS_NATAL
    
    results = []
    for planet, data in natal_data.items():
        sign = data["sign"].lower()
        path = SIGN_TO_PATH.get(sign)
        if path:
            results.append({
                "planet": planet,
                "sign": data["sign"],
                "degree": data["degree"],
                "house": data["house"],
                "path_number": path.path_number,
                "path_letter": path.letter,
                "path_letter_name": path.letter_name,
                "card": path.card,
                "connects": path.connects,
                "from_name": path.from_name,
                "to_name": path.to_name,
            })
    
    return results


def render_natal_overlay(natal_data: dict | None = None) -> str:
    """Render the natal chart mapped to Tree paths."""
    paths = get_natal_paths(natal_data)
    
    if not paths:
        return "No natal data available."
    
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  NATAL TREE — Your Chart on the Tree of Life")
    lines.append(f"{'═' * 60}")
    lines.append(f"")
    
    # Group by path number to see which paths are multiply activated
    path_counts: dict[int, list[dict]] = {}
    for p in paths:
        pn = p["path_number"]
        if pn not in path_counts:
            path_counts[pn] = []
        path_counts[pn].append(p)
    
    # Sort by activation count (most activated first)
    sorted_paths = sorted(path_counts.items(), key=lambda x: -len(x[1]))
    
    for path_num, activations in sorted_paths:
        first = activations[0]
        count_str = f"({len(activations)} activation{'s' if len(activations) > 1 else ''})"
        
        lines.append(f"  Path {path_num:2d} · {first['path_letter']} {first['path_letter_name']} · {first['card']}")
        lines.append(f"  {first['from_name']} → {first['to_name']}  {count_str}")
        
        for a in activations:
            lines.append(f"    {a['planet']:12s} {a['degree']:2d}° {a['sign'].capitalize()} (House {a['house']})")
        
        lines.append(f"")
    
    # Summary
    lines.append(f"  {'─' * 56}")
    lines.append(f"  Paths activated: {len(path_counts)} of 22")
    lines.append(f"  Most activated: Path {sorted_paths[0][0]} ({len(sorted_paths[0][1])} placements)")
    lines.append(f"")
    
    # Unactivated paths
    activated = set(path_counts.keys())
    unactivated = [p for p in PATHS if p.path_number not in activated]
    if unactivated:
        lines.append(f"  Unactivated paths ({len(unactivated)}):")
        for p in unactivated:
            lines.append(f"    Path {p.path_number:2d} · {p.letter_name:8s} · {p.card}")
    
    return "\n".join(lines)
