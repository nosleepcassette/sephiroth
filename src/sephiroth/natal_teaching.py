"""Natal chart as Kabbalistic teaching — contextualized placements on the Tree.

Instead of just listing which paths are activated, this module weaves
natal placements into the Kabbalistic narrative: each placement becomes
a teaching about where the vessels broke most in YOUR Tree, where the
sparks are concentrated, and where tikkun is most needed.
"""

from __future__ import annotations

import json
from pathlib import Path

from .tree import PATHS, get_path
from .natal import SIGN_TO_PATH, get_natal_paths

# Astrolog profile loader
ASTROLOG_DIR = Path.home() / ".hermes" / "astrolog"

# Teaching context for each path — what it means kabbalistically
# when a natal planet activates that path
PATH_TEACHINGS = {
    11: "The Fool's path is the path of pure potential. A planet here means your {planet} operates at the threshold of creation — before form, before choice, before the leap becomes a landing. This is {sign} energy at its most radical: the willingness to step off the cliff of the known into the void of the possible.",
    12: "The Magician's path channels the infinite into the specific. A planet here means your {planet} is a maker — it takes raw material and shapes it. In {sign}, this making is filtered through the sign's quality: every act of {planet}-expression becomes an act of conscious creation.",
    13: "The High Priestess crosses the Abyss. A planet here means your {planet} walks the longest path on the Tree — from the Crown to the Heart, across the desert of the unconscious. In {sign}, this crossing is not a journey you take but one that takes you: the knowledge arrives before you seek it.",
    14: "The Empress gives form to wisdom. A planet here means your {planet} is the door through which creation passes from idea into embodiment. In {sign}, the fertility is specific: what grows in you wants to take a particular shape.",
    15: "The Emperor gives structure to force. A planet here means your {planet} builds frameworks — not for their own sake, but because raw wisdom needs a vessel. In {sign}, the structure serves the sign's domain: the empire you build is the one your soul chose before birth.",
    16: "The Hierophant transmits. A planet here means your {planet} is a teacher, a connector, a nail that joins wisdom to mercy. In {sign}, the transmission is colored by the sign's intelligence: what you pass on carries the signature of {sign}.",
    17: "The Lovers choose. A planet here means your {planet} stands at the fork between knowing and being, and must choose. In {sign}, the choice is not abstract — it is the most personal decision of your life, repeated in every relationship, every commitment, every moment where love requires sacrifice.",
    18: "The Chariot drives. A planet here means your {planet} is in motion — not wandering but directed, harnessing opposing forces toward a single aim. In {sign}, the chariot carries the sign's energy: the journey is the sign's territory, and you drive through it with {planet}'s engine.",
    19: "Strength holds the tension between mercy and severity. A planet here means your {planet} lives in the space between giving everything and cutting back. In {sign}, the lion you hold is the sign's force — and your {planet} is the hand that loves it into submission.",
    20: "The Hermit withdraws to illuminate. A planet here means your {planet} carries a lantern into solitude — not to escape, but to see further. In {sign}, the withdrawal is purposeful: what you find in the dark becomes the light others follow.",
    21: "The Wheel turns from severity back to mercy. A planet here means your {planet} rides the cycle — expansion and contraction, giving and taking, the palm opening and closing. In {sign}, the turning is the sign's rhythm, and your {planet} knows its tempo.",
    22: "Justice measures. A planet here means your {planet} holds the scales — weighing what is given against what is earned, what is mercy against what is severity. In {sign}, the judgment is the sign's wisdom: the balance you seek is {sign}'s truth.",
    23: "The Hanged Man surrenders. A planet here means your {planet} is suspended — not stuck, but inverting. In {sign}, the surrender is the sign's gift: what you let go of becomes the foundation for what you could never reach by grasping.",
    24: "Death transforms. A planet here means your {planet} carries the force of radical change — not ending but becoming. In {sign}, the transformation is the sign's territory: what dies in you is what {sign} has outgrown, and what is born is what {sign} has always intended.",
    25: "Temperance blends. A planet here means your {planet} pours between worlds — conscious and unconscious, waking and dreaming, head and heart. In {sign}, the blending creates a new compound: your {planet} in {sign} is neither one thing nor the other, but the alchemy between them.",
    26: "The Devil chains — but the chains are chosen. A planet here means your {planet} is bound to something. In {sign}, the binding is the sign's signature: what holds you is what {sign} most deeply values, and the question is not how to escape but whether you are choosing your chains consciously.",
    27: "The Tower shatters. A planet here means your {planet} carries the lightning that breaks inadequate structures. In {sign}, the shattering is the sign's revolution: what falls is what could not hold {sign}'s truth, and what remains is what was always real.",
    28: "The Star draws from the deep. A planet here means your {planet} is a conduit for inspiration — pulling beauty from below the surface and offering it to the world. In {sign}, the inspiration carries the sign's color: what you draw up is {sign}'s gift to the collective.",
    29: "The Moon illuminates the unconscious. A planet here means your {planet} operates in reflected light — seeing what is there by a light that is not its own. In {sign}, the projection is the sign's shadow: what you sense without naming is {sign}'s hidden face.",
    30: "The Sun clarifies. A planet here means your {planet} brings the light of day to what was dreamt in darkness. In {sign}, the clarity is the sign's gift: what you think through becomes a living image, radiant and undeniable.",
    31: "Judgement calls. A planet here means your {planet} is the trumpet that sounds at the boundary between dream and matter. In {sign}, the call is the sign's imperative: what demands to be born into the world is {sign}'s fire made flesh.",
    32: "The World completes. A planet here means your {planet} dances within the circle of incarnation — the willingness to be here, fully, in the body, in the world. In {sign}, the dance is the sign's seal on the covenant: you are here to mend what {sign} touches.",
}

# What each planet represents kabbalistically
PLANET_TEACHINGS = {
    "Sun": "the core self, the Tiphareth consciousness, the central awareness that integrates all parts",
    "Moon": "the emotional body, the Yesod realm, the reflective consciousness that receives and dreams",
    "Mercury": "the mind, the Hod function, the intelligence that names, categorizes, and communicates",
    "Venus": "the heart's desire, the Netzach force, the attraction that draws beauty and love into form",
    "Mars": "the will, the Geburah function, the power to cut, to act, to push through resistance",
    "Jupiter": "expansion, the Chesed principle, the generosity that gives without limit",
    "Saturn": "structure, the Binah function, the constriction that gives form to the formless",
    "Uranus": "the revolutionary, the shattering force that breaks what has become rigid",
    "Neptune": "the dissolver, the mystic who erases boundaries and opens to the infinite",
    "Pluto": "the transformer, the death-and-rebirth force that destroys to regenerate",
    "North Node": "the soul's trajectory, the path of becoming, the direction you are evolving toward",
    "South Node": "the soul's history, the path of origin, the patterns you are evolving from",
    "Chiron": "the wound that heals, the broken vessel that becomes the teacher",
}


def load_profile(name: str) -> dict | None:
    """Load an astrolog profile by name."""
    profile_file = ASTROLOG_DIR / f"{name}_profile.json"
    if not profile_file.exists():
        return None
    with open(profile_file, "r") as f:
        return json.load(f)


def get_available_profiles() -> list[str]:
    """List all profiles with sufficient birth data."""
    profiles = []
    for f in sorted(ASTROLOG_DIR.glob("*_profile.json")):
        name = f.stem.replace("_profile", "")
        try:
            data = json.load(open(f))
            if data.get("birth", {}).get("date"):
                profiles.append(name)
        except (json.JSONDecodeError, KeyError):
            continue
    return profiles


def render_natal_teaching(name: str = "maps", natal_data: dict | None = None) -> str:
    """Render natal chart as Kabbalistic teaching.

    This produces a reading that contextualizes each placement
    within the Tree of Life framework.
    """
    if natal_data is None:
        # Try to compute from profile
        from .natal import MAPS_NATAL, get_natal_paths
        if name == "maps":
            natal_paths = get_natal_paths()
        else:
            profile = load_profile(name)
            if profile is None:
                return f"Profile not found: {name}. Available: {', '.join(get_available_profiles())}"
            # For now, we need astrolog to compute placements
            # If profile doesn't have pre-computed placements, we can't proceed
            return f"Natal computation from profile not yet implemented for {name}. Use 'sefirot --natal' for maps' chart (pre-computed)."
    else:
        from .natal import get_natal_paths
        natal_paths = get_natal_paths(natal_data)

    if not natal_paths:
        return "No natal data available."

    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  YOUR NATAL TREE — Where the Sparks Are Concentrated")
    if name != "maps":
        lines.append(f"  For: {name.capitalize()}")
    lines.append(f"{'═' * 60}")
    lines.append(f"")
    lines.append(f"  The Tree of Life is not just a map of the cosmos.")
    lines.append(f"  It is a map of YOUR cosmos. Every planet in your chart")
    lines.append(f"  falls on a specific path — a specific connection between")
    lines.append(f"  two sephiroth, two aspects of the divine that flow into")
    lines.append(f"  each other through you. Your natal chart is not a snapshot")
    lines.append(f"  of the sky. It is a snapshot of the Tree, showing where")
    lines.append(f"  the light concentrates, where the vessels broke, and")
    lines.append(f"  where the tikkun — the repair — is most needed.")
    lines.append(f"")

    # Group by path
    path_groups: dict[int, list[dict]] = {}
    for p in natal_paths:
        pn = p["path_number"]
        if pn not in path_groups:
            path_groups[pn] = []
        path_groups[pn].append(p)

    # Sort by activation count
    sorted_paths = sorted(path_groups.items(), key=lambda x: -len(x[1]))

    for path_num, activations in sorted_paths:
        path_obj = get_path(str(path_num))
        if not path_obj:
            continue

        count_str = f"{len(activations)} activation{'s' if len(activations) > 1 else ''}"
        lines.append(f"  {'─' * 56}")
        lines.append(f"  PATH {path_num:2d} · {path_obj.letter} {path_obj.letter_name} · {path_obj.card}")
        lines.append(f"  {path_obj.from_name} → {path_obj.to_name}")
        lines.append(f"  {count_str}")
        lines.append(f"")

        for a in activations:
            planet = a["planet"]
            sign = a["sign"].capitalize()
            degree = a["degree"]
            house = a["house"]

            # Planet teaching
            planet_teaching = PLANET_TEACHINGS.get(planet, f"the force of {planet}")

            lines.append(f"  {planet} at {degree}° {sign} (House {house})")
            lines.append(f"  {planet} is {planet_teaching}.")
            lines.append(f"")

            # Path-specific teaching
            template = PATH_TEACHINGS.get(path_num, "A planet on this path means your {planet} walks between {from} and {to}.")
            teaching = template.format(
                planet=planet.lower(),
                sign=sign,
                from_s=path_obj.from_name,
                to_s=path_obj.to_name,
            )
            lines.append(f"  {teaching}")
            lines.append(f"")

    # Summary — the big picture
    lines.append(f"  {'═' * 56}")
    lines.append(f"  THE BIG PICTURE")
    lines.append(f"")
    most_activated = sorted_paths[0]
    most_path = get_path(str(most_activated[0]))
    lines.append(f"  Your most activated path is Path {most_activated[0]} ({most_path.card if most_path else '?'}).")
    lines.append(f"  This is where the vessels broke most dramatically in your Tree.")
    lines.append(f"  This is where the light leaks through the cracks. This is where")
    lines.append(f"  your deepest work lives — not because you are broken, but because")
    lines.append(f"  the breaking is the precondition for the repair.")
    lines.append(f"")
    lines.append(f"  Total paths activated: {len(path_groups)} of 22")
    lines.append(f"  Paths sleeping: {22 - len(path_groups)}")
    lines.append(f"")
    lines.append(f"  The sleeping paths are not absent. They are waiting. They will")
    lines.append(f"  activate when transits, progressions, or conscious pathworking")
    lines.append(f"  brings their energy online. The Tree is alive. Your chart is its")
    lines.append(f"  current snapshot. The full Tree is the destination.")

    return "\n".join(lines)
