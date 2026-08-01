"""Export editable Tree of Life render templates.

This keeps the hand-formatted base tree intact while giving overlay modes
their own standalone files for manual cleanup.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from sephiroth.render import render_tree_cards_generated, render_tree_letters_generated

ROOT = Path(__file__).resolve().parents[1]
REPO_REF_DIR = ROOT / "ref"
PACKAGE_REF_DIR = ROOT / "src" / "sephiroth" / "ref"

GENERATED_REFS = {
    "treeoflife-cards.txt": render_tree_cards_generated,
    "treeoflife-letters.txt": render_tree_letters_generated,
}


def write_generated_refs(force: bool = False) -> list[Path]:
    REPO_REF_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for filename, renderer in GENERATED_REFS.items():
        target = REPO_REF_DIR / filename
        if target.exists() and not force:
            continue
        target.write_text(renderer(), encoding="utf-8")
        written.append(target)
    return written


def mirror_package_refs() -> list[Path]:
    PACKAGE_REF_DIR.mkdir(parents=True, exist_ok=True)
    copied = []
    for source in sorted(REPO_REF_DIR.glob("*.txt")):
        target = PACKAGE_REF_DIR / source.name
        shutil.copyfile(source, target)
        copied.append(target)
    return copied


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Overwrite existing editable overlay refs")
    parser.add_argument("--no-package-mirror", action="store_true", help="Only write repo-local refs")
    args = parser.parse_args()

    written = write_generated_refs(force=args.force)
    copied = [] if args.no_package_mirror else mirror_package_refs()

    for path in written:
        print(f"wrote {path.relative_to(ROOT)}")
    for path in copied:
        print(f"mirrored {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
