"""Run the skeleton audit on its own, without touching the frozen cli.py.

    .venv/bin/python -m sephiroth.encyclopedia.audit                 # every class, per article
    .venv/bin/python -m sephiroth.encyclopedia.audit --summary       # class totals only
    .venv/bin/python -m sephiroth.encyclopedia.audit --class major   # one class
    .venv/bin/python -m sephiroth.encyclopedia.audit --json          # for anything that reads numbers
    .venv/bin/python -m sephiroth.encyclopedia.audit --strict        # exit 1 while anything required is missing

The same audit is `Encyclopedia.skeleton_report()` and `skeleton_findings()`
in the library, which is what `sefirot wiki --check` should print once that
command's file is out of the v0.5 working tree.
"""

from .skeletons import main

if __name__ == "__main__":
    import sys

    sys.exit(main())
