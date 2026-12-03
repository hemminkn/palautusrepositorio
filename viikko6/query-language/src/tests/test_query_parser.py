import pytest
from types import SimpleNamespace

from query_parser import parse


def test_parses_team_condition():
    matcher = parse("team = NYR")

    assert matcher.test(SimpleNamespace(team="NYR"))
    assert not matcher.test(SimpleNamespace(team="BOS"))


def test_parses_at_least_condition():
    matcher = parse("goals >= 10")

    assert matcher.test(SimpleNamespace(goals=10))
    assert not matcher.test(SimpleNamespace(goals=9))


def test_parses_fewer_than_condition():
    matcher = parse("goals < 20")

    assert matcher.test(SimpleNamespace(goals=19))
    assert not matcher.test(SimpleNamespace(goals=20))


def test_and_requires_every_condition_to_match():
    matcher = parse("team = NYR and goals >= 10 and goals < 20")

    assert matcher.test(SimpleNamespace(team="NYR", goals=10))
    assert not matcher.test(SimpleNamespace(team="NYR", goals=20))
    assert not matcher.test(SimpleNamespace(team="BOS", goals=15))


def test_and_binds_more_tightly_than_or():
    matcher = parse("team = NYR or goals >= 10 and goals < 20")

    assert matcher.test(SimpleNamespace(team="NYR", goals=30))
    assert matcher.test(SimpleNamespace(team="BOS", goals=15))
    assert not matcher.test(SimpleNamespace(team="BOS", goals=20))


@pytest.mark.parametrize(
    "query",
    ["", "team = NYR and", "goals > 10", "goals >= ten", "goals = 10", "team = 123"],
)
def test_rejects_invalid_queries(query):
    with pytest.raises(ValueError):
        parse(query)


def test_parses_signed_integer_values():
    matcher = parse("goals >= -1")

    assert matcher.test(SimpleNamespace(goals=-1))
