"""Tests for agent_counter."""

from __future__ import annotations

from agent_counter import AgentCounter

# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


def test_empty():
    c = AgentCounter()
    assert c.count() == 0
    assert c.total() == 0


def test_initial_dict():
    c = AgentCounter({"llm": 5, "tools": 3})
    assert c.get("llm") == 5
    assert c.get("tools") == 3


def test_initial_dict_none():
    c = AgentCounter(None)
    assert c.count() == 0


# ---------------------------------------------------------------------------
# increment()
# ---------------------------------------------------------------------------


def test_increment_default():
    c = AgentCounter()
    result = c.increment("calls")
    assert result == 1
    assert c.get("calls") == 1


def test_increment_by():
    c = AgentCounter()
    result = c.increment("tokens", by=100)
    assert result == 100


def test_increment_multiple():
    c = AgentCounter()
    c.increment("x")
    c.increment("x")
    c.increment("x")
    assert c.get("x") == 3


def test_increment_creates_counter():
    c = AgentCounter()
    assert not c.has("new")
    c.increment("new")
    assert c.has("new")


def test_increment_negative():
    c = AgentCounter()
    c.set("n", 10)
    c.increment("n", by=-3)
    assert c.get("n") == 7


# ---------------------------------------------------------------------------
# decrement()
# ---------------------------------------------------------------------------


def test_decrement_default():
    c = AgentCounter()
    c.set("retries", 5)
    result = c.decrement("retries")
    assert result == 4


def test_decrement_creates_at_zero():
    c = AgentCounter()
    result = c.decrement("new")
    assert result == -1


def test_decrement_by():
    c = AgentCounter()
    c.set("n", 10)
    result = c.decrement("n", by=4)
    assert result == 6


def test_decrement_below_zero():
    c = AgentCounter()
    c.decrement("x")
    assert c.get("x") == -1


# ---------------------------------------------------------------------------
# set()
# ---------------------------------------------------------------------------


def test_set_new():
    c = AgentCounter()
    c.set("x", 42)
    assert c.get("x") == 42


def test_set_overwrites():
    c = AgentCounter()
    c.set("x", 1)
    c.set("x", 99)
    assert c.get("x") == 99


def test_set_zero():
    c = AgentCounter()
    c.set("x", 0)
    assert c.has("x")
    assert c.get("x") == 0


def test_set_negative():
    c = AgentCounter()
    c.set("x", -5)
    assert c.get("x") == -5


# ---------------------------------------------------------------------------
# get()
# ---------------------------------------------------------------------------


def test_get_missing_returns_zero():
    c = AgentCounter()
    assert c.get("missing") == 0


def test_get_missing_custom_default():
    c = AgentCounter()
    assert c.get("missing", -1) == -1


def test_get_existing():
    c = AgentCounter()
    c.increment("x", by=7)
    assert c.get("x") == 7


# ---------------------------------------------------------------------------
# has() / __contains__
# ---------------------------------------------------------------------------


def test_has_after_increment():
    c = AgentCounter()
    c.increment("x")
    assert c.has("x") is True


def test_has_not_set():
    c = AgentCounter()
    assert c.has("x") is False


def test_contains():
    c = AgentCounter()
    c.set("x", 1)
    assert "x" in c
    assert "missing" not in c


# ---------------------------------------------------------------------------
# reset() / reset_all()
# ---------------------------------------------------------------------------


def test_reset_single():
    c = AgentCounter()
    c.increment("x", by=5)
    c.reset("x")
    assert c.get("x") == 0
    assert c.has("x")  # still exists


def test_reset_missing_is_noop():
    c = AgentCounter()
    c.reset("nonexistent")
    assert not c.has("nonexistent")


def test_reset_all():
    c = AgentCounter()
    c.increment("a", by=3)
    c.increment("b", by=7)
    c.reset_all()
    assert c.get("a") == 0
    assert c.get("b") == 0


def test_reset_all_preserves_names():
    c = AgentCounter()
    c.increment("a")
    c.increment("b")
    c.reset_all()
    assert c.has("a")
    assert c.has("b")


# ---------------------------------------------------------------------------
# names() / count() / total() / len()
# ---------------------------------------------------------------------------


def test_names_sorted():
    c = AgentCounter()
    c.increment("z")
    c.increment("a")
    c.increment("m")
    assert c.names() == ["a", "m", "z"]


def test_count():
    c = AgentCounter()
    c.increment("a")
    c.increment("b")
    c.increment("c")
    assert c.count() == 3


def test_len():
    c = AgentCounter()
    c.increment("x")
    assert len(c) == 1


def test_total():
    c = AgentCounter()
    c.increment("a", by=10)
    c.increment("b", by=20)
    c.increment("c", by=5)
    assert c.total() == 35


def test_total_empty():
    assert AgentCounter().total() == 0


def test_total_with_negatives():
    c = AgentCounter()
    c.set("a", 10)
    c.set("b", -3)
    assert c.total() == 7


# ---------------------------------------------------------------------------
# top() / bottom()
# ---------------------------------------------------------------------------


def test_top_basic():
    c = AgentCounter({"a": 1, "b": 5, "c": 3})
    top = c.top(2)
    assert top[0] == ("b", 5)
    assert top[1] == ("c", 3)


def test_top_n_larger_than_count():
    c = AgentCounter({"a": 1, "b": 2})
    assert len(c.top(10)) == 2


def test_top_tie_broken_alphabetically():
    c = AgentCounter({"z": 5, "a": 5, "m": 5})
    top = c.top(3)
    assert [name for name, _ in top] == ["a", "m", "z"]


def test_bottom_basic():
    c = AgentCounter({"a": 1, "b": 5, "c": 3})
    bot = c.bottom(2)
    assert bot[0] == ("a", 1)
    assert bot[1] == ("c", 3)


def test_bottom_n_larger_than_count():
    c = AgentCounter({"a": 1})
    assert len(c.bottom(10)) == 1


# ---------------------------------------------------------------------------
# to_dict()
# ---------------------------------------------------------------------------


def test_to_dict():
    c = AgentCounter()
    c.increment("a", by=2)
    c.set("b", 7)
    d = c.to_dict()
    assert d == {"a": 2, "b": 7}


def test_to_dict_is_copy():
    c = AgentCounter({"x": 1})
    d = c.to_dict()
    d["x"] = 999
    assert c.get("x") == 1


# ---------------------------------------------------------------------------
# remove() / clear()
# ---------------------------------------------------------------------------


def test_remove():
    c = AgentCounter()
    c.increment("x")
    c.remove("x")
    assert not c.has("x")


def test_remove_missing_is_noop():
    c = AgentCounter()
    c.remove("nonexistent")
    assert c.count() == 0


def test_clear():
    c = AgentCounter()
    c.increment("a")
    c.increment("b")
    c.clear()
    assert c.count() == 0
    assert c.total() == 0


# ---------------------------------------------------------------------------
# repr
# ---------------------------------------------------------------------------


def test_repr_empty():
    r = repr(AgentCounter())
    assert "count=0" in r
    assert "total=0" in r


def test_repr_with_entries():
    c = AgentCounter()
    c.increment("a", by=3)
    c.increment("b", by=7)
    r = repr(c)
    assert "count=2" in r
    assert "total=10" in r
