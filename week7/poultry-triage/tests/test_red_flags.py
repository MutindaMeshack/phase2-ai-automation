import json
from pathlib import Path

import pytest

from red_flags import find_red_flags

CASES = json.loads((Path(__file__).resolve().parent.parent / "sample_cases.json").read_text(encoding="utf-8"))


def ids(text):
    return [f["id"] for f in find_red_flags(text)]


@pytest.mark.parametrize("case", CASES, ids=[f"case{c['id']}" for c in CASES])
def test_sample_cases_match_expected(case):
    assert bool(find_red_flags(case["text"])) == case["expect_red_flag"]


def test_death_count_threshold():
    assert ids("3 birds died last night") == ["sudden_or_many_deaths"]
    assert ids("2 birds died last night") == []
    assert ids("one hen died") == []


def test_number_words_count():
    assert "sudden_or_many_deaths" in ids("three chicks have died since morning")


def test_many_died_phrases():
    assert "sudden_or_many_deaths" in ids("many birds died this week")
    assert "sudden_or_many_deaths" in ids("sudden deaths in the house")
    assert "sudden_or_many_deaths" in ids("the whole flock is sick")


def test_healthy_flock_phrases_do_not_trigger():
    assert ids("all the birds are eating well") == []
    assert ids("the whole flock looks fine today") == []


def test_negation_stops_false_alarms():
    assert ids("no blood in the droppings") == []
    assert ids("there is no twisted neck, only sneezing") == []
    assert ids("none have died, only a few are sneezing") == []


def test_bloody_droppings_flag_without_report():
    flags = find_red_flags("bloody droppings in a few chicks")
    assert [f["id"] for f in flags] == ["bloody_droppings"]
    assert flags[0]["report"] is False


def test_nervous_and_head_signs_ask_for_a_report():
    for text in ("a hen with a twisted neck", "birds are trembling and cannot stand",
                 "swollen head on two hens", "the comb is purple"):
        flags = find_red_flags(text)
        assert flags and flags[0]["report"] is True


def test_swollen_foot_is_not_a_head_sign():
    assert ids("her right foot is swollen") == []


def test_empty_and_wrong_types_give_no_flags():
    assert find_red_flags("") == []
    assert find_red_flags("   ") == []
    assert find_red_flags(None) == []
    assert find_red_flags(42) == []


def test_capital_letters_do_not_matter():
    assert ids("TWISTED NECK on one bird") == ["nervous_signs"]