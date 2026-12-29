"""The plain encyclopedia: every link works, every fact from a table is right."""
import re

import pytest

from sephiroth import encyclopedia as en


@pytest.fixture(scope="module")
def e():
    return en.Encyclopedia()


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("wiki")
    en.build(out)
    return out


def test_nothing_is_broken(e):
    assert e.problems() == []


def test_every_article_opens_by_saying_what_it_is(e):
    for a in e.articles.values():
        assert a.short and a.category, a.title
        assert not a.body.startswith(("#", "{|")), a.title


def test_the_whole_deck_the_alphabet_and_all_hexagrams_are_in(e):
    count = lambda c: sum(a.category == c for a in e.articles.values())
    assert count("Major Arcana") == 22 and count("Hexagrams") == 64
    assert [count(s) for s in ("Wands", "Cups", "Swords", "Pentacles")] == [14] * 4
    assert sum(a.short == "Letter of the Hebrew alphabet" for a in e.articles.values()) == 22


def test_well_known_correspondences(e):
    text = lambda t: e.plain(e.articles[t])
    assert "Mars in Scorpio, 0° to 10°" in text("Five of Cups")
    assert "Path on the Tree of Life: 21, Chesed to Netzach" in text("Wheel of Fortune (tarot card)")
    assert "Astrology: Leo" in text("Strength (tarot card)") and "Astrology: Libra" in text("Justice (tarot card)")
    assert "Aries 0°–10°: Mars, Two of Wands" in text("Decan")
    assert "Astrology: Saturn" in text("Binah") and "Astrology: Moon" in text("Yesod")


def test_hexagram_lines_match_their_trigrams(e):
    # 11 Peace is earth over heaven, 63 is water over fire, 53 is wind over mountain
    for n, up, low in ((11, "earth", "heaven"), (63, "water", "fire"), (53, "wind or wood", "mountain")):
        assert re.search(rf"upper trigram is \w+ \({up}\) and the lower is \w+ \({low}\)", e.plain(e.articles[f"Hexagram {n}"]))


def test_letter_values_follow_the_alphabet():
    assert [int(r["value"]) for r in en.LETTERS] == [*range(1, 10), *range(10, 100, 10), 100, 200, 300, 400]


def test_every_link_in_the_built_pages_goes_somewhere(site):
    pages = {p.name: p.read_text(encoding="utf-8") for p in site.glob("*.html")}
    for name, text in pages.items():
        for target in re.findall(r'(?:href|src)="([^"]+)"', text):
            if target.startswith(("http", "#", "./")):
                continue
            assert (site / target).exists(), f"{name} -> {target}"
        assert "[[" not in text and "[^" not in text and "{|" not in text, name
        ids = re.findall(r' id="([^"]+)"', text)
        assert len(ids) == len(set(ids)), f"{name}: the same id twice"


def test_the_two_apps_keep_their_hands_off_each_others_copies():
    from sephiroth.wiki import WEB_DIR
    assert 'startsWith("sefirot-")' in (WEB_DIR / "sw.js").read_text()
    assert 'startsWith("mysticism-")' in (en.HERE / "static" / "sw.js").read_text()


def test_sefirot_spell_and_add_up(e):
    want = dict(Kether=620, Chokhmah=73, Binah=67, Chesed=72, Geburah=216, Tiphareth=1081, Netzach=148, Hod=15, Yesod=80, Malkuth=496)
    for name, total in want.items():
        assert f"Total: {total} " in e.plain(e.articles[name]) + " ", name
    assert 496 == sum(d for d in range(1, 496) if 496 % d == 0) == sum(range(32)) and 73 * 37 == 2701


def test_facts_are_about_real_articles(e):
    for f in e.facts:
        assert f["about"] in e.articles and f"[[{f['about']}" in f["fact"], f


def test_a_reading_can_be_dealt_from_a_full_deck(site):
    import json
    deck = json.loads((site / "deck.json").read_text(encoding="utf-8"))
    assert len(deck) == len({c[0] for c in deck}) == 78
    assert all(c[3] and c[4] for c in deck)
