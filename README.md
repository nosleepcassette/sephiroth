# sephiroth

Walk the Tree of Life. Study the ten sephiroth and twenty-two paths.

## install

```bash
pip install -e ~/dev/sephiroth
```

## usage

```bash
# Show the Tree
sephiroth

# With path numbers
sephiroth --paths

# With tarot cards on paths
sephiroth --cards

# With Hebrew letters on paths
sephiroth --letters

# Hi-res ASCII art
sephiroth --art

# Look up a sephirah
sephiroth sephirah tiphareth
sephiroth sephirah 6

# Look up a path
sephiroth path gimel
sephiroth path 13
sephiroth path "the high priestess"

# Search by any attribute
sephiroth search virgo
sephiroth search moon
sephiroth search scorpio

# Open the deep dive for a card
sephiroth dive "the high priestess"
sephiroth dive fool --personal
```

## what it knows

- 10 sephiroth with names, Hebrew, meanings, planets, colors, pillars, positions
- 22 paths with Hebrew letters, tarot cards, astrological correspondences, elements
- Cross-references to `~/readings/teach/` deep dives (universal + personal)
- The lightning flash path (descent of creation)
- Reference ASCII art by maps

## coming next

- `--natal` flag to highlight paths activated by your natal chart
- SVG export for beautiful shareable trees
- Interactive `walk` mode for navigating the Tree
- Rich colored output with pillar highlighting
