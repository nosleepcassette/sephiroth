"""The wiki has to hold together, and its rules have to match the real ones."""

import pytest
from click.testing import CliRunner

from sephiroth import drill, wiki
from sephiroth.cli import main


@pytest.fixture(scope="module")
def w():
    return wiki.Wiki()


def test_nothing_broken(w):
    assert w.problems() == []


# The 36 decans, copied out by hand to check the rule: suit, Two to Ten.
DECANS = {
    "wands": "mars aries, sun aries, venus aries, saturn leo, jupiter leo, mars leo, mercury sagittarius, moon sagittarius, saturn sagittarius",
    "cups": "venus cancer, mercury cancer, moon cancer, mars scorpio, sun scorpio, venus scorpio, saturn pisces, jupiter pisces, mars pisces",
    "swords": "moon libra, saturn libra, jupiter libra, venus aquarius, mercury aquarius, moon aquarius, jupiter gemini, mars gemini, sun gemini",
    "pentacles": "jupiter capricorn, mars capricorn, sun capricorn, mercury taurus, moon taurus, saturn taurus, sun virgo, venus virgo, mercury virgo",
}


@pytest.mark.parametrize("suit", DECANS)
def test_decans(suit):
    got = []
    for n in range(2, 11):
        sign, planet, _ = wiki.decan(suit, n)
        got.append(f"{planet} {wiki.SIGNS[sign]}")
    assert ", ".join(got) == DECANS[suit]


def test_card_text_names_the_right_planet_and_sign(w):
    """The written line on each card can't mention a planet or sign that isn't its own."""
    for suit in wiki.SUITS:
        for n in range(2, 11):
            sign, planet, _ = wiki.decan(suit, n)
            words = set(w.pages[f"{wiki.RANKS[n - 1]}-of-{suit}"].body.lower().replace("'", " ").replace(".", " ").replace(",", " ").split())
            assert words & set(wiki.SLOWEST_FIRST) <= {planet}, (suit, n)
            assert words & set(wiki.SIGNS) <= {wiki.SIGNS[sign]}, (suit, n)


def test_sums(w):
    worth = {p.letter: v for p in wiki.PATHS for v in [int(w.pages[p.letter_name.lower()].facts[0].split("worth ")[1].split(".")[0])]}
    total = lambda word: sum(worth[c] for c in word.translate(drill.FINALS))
    assert (total("אהבה"), total("אחד"), total("יהוה")) == (13, 13, 26)


@pytest.mark.parametrize("text,id", [("five of cups", "five-of-cups"), ("5 of cups", "five-of-cups"), ("Gevurah", "geburah"),
                                     ("shattering", "shevirah"), ("moon", "moon"), ("the moon", "the-moon"),
                                     ("Tower", "the-tower"), ("love", "ahava"), ("Éliphas Lévi", "eliphas-levi")])
def test_find(w, text, id):
    assert w.find(text).id == id


def test_trail_is_joined_up(w):
    steps = w.trail("five-of-cups", "luria")
    here = "five-of-cups"
    for link in steps:
        assert here in (link.a, link.b)
        here = link.other(here)
    assert here == "luria"
    assert w.trail("mars", "mars") == []


def test_every_page_can_reach_every_other(w):
    for id in w.pages:
        assert w.trail("kether", id) is not None, id


def test_stories_make_one_loop(w):
    """Every story leads to another, and you can go all the way round."""
    stories = {p.id for p in w.pages.values() if p.kind == "story"}
    here, been = "the-pope-dies", set()
    while here not in been:
        been.add(here)
        here = w.pages[here].next
    assert been == stories
    assert all(p.hook and p.sure for p in w.pages.values() if p.kind == "story")


def test_the_is_said_once(w):
    import re
    for p in w.pages.values():
        said = wiki.LINK.sub(lambda m: m[2] or m[1], p.body)
        assert not re.search(r"\bthe the\b", said, re.I), p.id
        assert not re.search(r"[a-z,] The ", said), (p.id, said)


def test_build(w, tmp_path):
    import json
    wiki.build(w, tmp_path)
    data = json.loads((tmp_path / "data.json").read_text(encoding="utf-8"))
    assert set(data["pages"]) == set(w.pages)
    assert "VERSION" not in (tmp_path / "sw.js").read_text()
    assert (tmp_path / "index.html").exists()


@pytest.mark.parametrize("cmd,code", [(["wiki"], 0), (["wiki", "--check"], 0), (["wiki", "five", "of", "cups"], 0),
                                      (["why", "luria", "tower"], 0), (["wiki", "banana"], 1)])
def test_commands(cmd, code, tmp_path, monkeypatch):
    monkeypatch.setattr(drill, "CONFIG_FILE", tmp_path / "config.ini")
    assert CliRunner().invoke(main, cmd).exit_code == code
