"""The skeleton linter: every article gets a class, and the spec is one we can trust."""
import json

import pytest

from sephiroth import encyclopedia as en
from sephiroth.encyclopedia import Article, skeletons


@pytest.fixture(scope="module")
def e():
    return en.Encyclopedia()


def test_every_article_gets_a_class(e):
    assert len(e.classes) == len(e.articles) == 340
    assert set(e.classes.values()) <= set(skeletons.CLASS_LABELS)
    for a in e.articles.values():       # the class comes from what the builder already knows
        assert e.class_of(a.title) == skeletons.classify(a.title, a.category, en.TABLES)


def test_the_classes_are_the_ones_the_prd_names(e):
    count = lambda c: sum(1 for v in e.classes.values() if v == c)
    assert (count("major"), count("pip"), count("court")) == (22, 40, 16)
    assert (count("hexagram"), count("letter"), count("sefirah")) == (64, 22, 10)
    assert (count("sign"), count("planet"), count("aspect")) == (12, 7, 1)
    assert count("lesson") == 18
    assert sum(count(c) for c in skeletons.CLASS_LABELS) == len(e.articles)


def test_the_cards_are_sorted_into_pips_and_courts(e):
    for suit in en.SUITS:
        for rank in range(1, 15):
            assert e.class_of(en.minor_title(suit, rank)) == ("pip" if rank <= 10 else "court")


def test_every_class_in_the_spec_has_a_label_and_a_skeleton():
    assert set(skeletons.CLASS_LABELS) == set(skeletons.SKELETONS)


def test_the_spec_says_what_it_means():
    for cls, rows in skeletons.SKELETONS.items():
        assert rows, cls
        kinds = [s.kind for s in rows]
        assert kinds.count("lead") == 1 and kinds.count("see") <= 1 and kinds.count("references") <= 1, cls
        assert len({s.name for s in rows}) == len(rows), cls        # no section twice
        for s in rows:
            assert s.need in ("required", "optional"), (cls, s.name)
            for token in s.needs:
                key, _, value = token.partition(":")
                assert key in skeletons.NEEDS, (cls, s.name, token)
                if key in skeletons.COUNTED:
                    assert value.isdigit() and int(value) > 0, (cls, s.name, token)
            if s.kind in ("lead", "section"):
                assert s.min_words > 0 or s.needs, (cls, s.name)
            else:
                assert s.min_words == 0, (cls, s.name)


def test_a_thin_page_is_caught_and_a_full_one_is_not():
    thin = Article("Nothing much", "Mysticism", "short", "One line only.")
    full = Article("The whole thing", "Mysticism", "short", "word " * 60, see=["A", "B", "C"])
    classes = {"Nothing much": "concept", "The whole thing": "concept"}
    assert [f.title for f in skeletons.audit([thin, full], classes)] == ["Nothing much"]


def test_the_audit_is_internally_consistent(e):
    found = {f.title for f in e.skeleton_findings()}
    assert found and found <= set(e.articles)
    by_class = skeletons.counts(e.articles.values(), e.classes, e.mention)
    assert set(by_class) == set(skeletons.SKELETONS)
    for cls, d in by_class.items():
        titles = [t for t, c in e.classes.items() if c == cls]
        assert d["articles"] == len(titles), cls
        assert d["complete"] == sum(1 for t in titles if t not in found), cls
        for s in d["sections"]:             # a section cannot pass more often than it exists
            assert 0 <= s["have"] <= d["articles"], (cls, s["name"])


def test_the_report_names_every_class(e):
    text = e.skeleton_report(per_article=False)
    assert "skeleton audit" in text and "340 articles" in text
    for cls in skeletons.SKELETONS:
        assert skeletons.CLASS_LABELS[cls] in text


def test_the_audit_runs_on_its_own(capsys):
    assert skeletons.main(["--json", "--summary"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["articles"] == 340 and set(data["classes"]) == set(skeletons.SKELETONS)
    assert skeletons.main(["--strict", "--class", "major", "--summary"]) == 1     # still to write
    assert skeletons.main(["--strict", "--class", "practice", "--summary"]) == 0  # nothing in it yet
