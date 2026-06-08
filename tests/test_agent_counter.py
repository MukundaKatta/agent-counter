"""Tests for agent_counter.

Written against the standard-library :mod:`unittest` framework so the suite
runs with no third-party dependencies::

    python3 -m unittest discover -s tests
"""

from __future__ import annotations

import os
import sys
import unittest

# Make the package importable straight from the source tree without an
# editable install, so the suite runs in a bare environment.
_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from agent_counter import AgentCounter  # noqa: E402


class InitTest(unittest.TestCase):
    def test_empty(self):
        c = AgentCounter()
        self.assertEqual(c.count(), 0)
        self.assertEqual(c.total(), 0)

    def test_initial_dict(self):
        c = AgentCounter({"llm": 5, "tools": 3})
        self.assertEqual(c.get("llm"), 5)
        self.assertEqual(c.get("tools"), 3)

    def test_initial_dict_none(self):
        c = AgentCounter(None)
        self.assertEqual(c.count(), 0)

    def test_initial_values_coerced_to_int(self):
        c = AgentCounter({"a": 3.0})
        self.assertEqual(c.get("a"), 3)
        self.assertIsInstance(c.get("a"), int)

    def test_initial_dict_is_copied(self):
        source = {"a": 1}
        c = AgentCounter(source)
        source["a"] = 99
        self.assertEqual(c.get("a"), 1)


class IncrementTest(unittest.TestCase):
    def test_increment_default(self):
        c = AgentCounter()
        self.assertEqual(c.increment("calls"), 1)
        self.assertEqual(c.get("calls"), 1)

    def test_increment_by(self):
        c = AgentCounter()
        self.assertEqual(c.increment("tokens", by=100), 100)

    def test_increment_multiple(self):
        c = AgentCounter()
        c.increment("x")
        c.increment("x")
        c.increment("x")
        self.assertEqual(c.get("x"), 3)

    def test_increment_creates_counter(self):
        c = AgentCounter()
        self.assertFalse(c.has("new"))
        c.increment("new")
        self.assertTrue(c.has("new"))

    def test_increment_negative(self):
        c = AgentCounter()
        c.set("n", 10)
        c.increment("n", by=-3)
        self.assertEqual(c.get("n"), 7)

    def test_increment_returns_new_value(self):
        c = AgentCounter()
        c.set("n", 4)
        self.assertEqual(c.increment("n", by=6), 10)


class DecrementTest(unittest.TestCase):
    def test_decrement_default(self):
        c = AgentCounter()
        c.set("retries", 5)
        self.assertEqual(c.decrement("retries"), 4)

    def test_decrement_creates_at_zero(self):
        c = AgentCounter()
        self.assertEqual(c.decrement("new"), -1)

    def test_decrement_by(self):
        c = AgentCounter()
        c.set("n", 10)
        self.assertEqual(c.decrement("n", by=4), 6)

    def test_decrement_below_zero(self):
        c = AgentCounter()
        c.decrement("x")
        self.assertEqual(c.get("x"), -1)

    def test_decrement_negative_by_adds(self):
        c = AgentCounter()
        c.set("n", 5)
        self.assertEqual(c.decrement("n", by=-2), 7)


class SetTest(unittest.TestCase):
    def test_set_new(self):
        c = AgentCounter()
        c.set("x", 42)
        self.assertEqual(c.get("x"), 42)

    def test_set_overwrites(self):
        c = AgentCounter()
        c.set("x", 1)
        c.set("x", 99)
        self.assertEqual(c.get("x"), 99)

    def test_set_zero(self):
        c = AgentCounter()
        c.set("x", 0)
        self.assertTrue(c.has("x"))
        self.assertEqual(c.get("x"), 0)

    def test_set_negative(self):
        c = AgentCounter()
        c.set("x", -5)
        self.assertEqual(c.get("x"), -5)

    def test_set_coerces_to_int(self):
        c = AgentCounter()
        c.set("x", 3.7)
        self.assertEqual(c.get("x"), 3)
        self.assertIsInstance(c.get("x"), int)


class GetTest(unittest.TestCase):
    def test_get_missing_returns_zero(self):
        self.assertEqual(AgentCounter().get("missing"), 0)

    def test_get_missing_custom_default(self):
        self.assertEqual(AgentCounter().get("missing", -1), -1)

    def test_get_existing(self):
        c = AgentCounter()
        c.increment("x", by=7)
        self.assertEqual(c.get("x"), 7)


class HasContainsTest(unittest.TestCase):
    def test_has_after_increment(self):
        c = AgentCounter()
        c.increment("x")
        self.assertIs(c.has("x"), True)

    def test_has_not_set(self):
        self.assertIs(AgentCounter().has("x"), False)

    def test_contains(self):
        c = AgentCounter()
        c.set("x", 1)
        self.assertIn("x", c)
        self.assertNotIn("missing", c)

    def test_contains_non_string(self):
        c = AgentCounter()
        c.set("x", 1)
        self.assertNotIn(123, c)


class ResetTest(unittest.TestCase):
    def test_reset_single(self):
        c = AgentCounter()
        c.increment("x", by=5)
        c.reset("x")
        self.assertEqual(c.get("x"), 0)
        self.assertTrue(c.has("x"))  # still exists

    def test_reset_missing_is_noop(self):
        c = AgentCounter()
        c.reset("nonexistent")
        self.assertFalse(c.has("nonexistent"))

    def test_reset_all(self):
        c = AgentCounter()
        c.increment("a", by=3)
        c.increment("b", by=7)
        c.reset_all()
        self.assertEqual(c.get("a"), 0)
        self.assertEqual(c.get("b"), 0)

    def test_reset_all_preserves_names(self):
        c = AgentCounter()
        c.increment("a")
        c.increment("b")
        c.reset_all()
        self.assertTrue(c.has("a"))
        self.assertTrue(c.has("b"))


class AggregateTest(unittest.TestCase):
    def test_names_sorted(self):
        c = AgentCounter()
        c.increment("z")
        c.increment("a")
        c.increment("m")
        self.assertEqual(c.names(), ["a", "m", "z"])

    def test_count(self):
        c = AgentCounter()
        c.increment("a")
        c.increment("b")
        c.increment("c")
        self.assertEqual(c.count(), 3)

    def test_len(self):
        c = AgentCounter()
        c.increment("x")
        self.assertEqual(len(c), 1)

    def test_total(self):
        c = AgentCounter()
        c.increment("a", by=10)
        c.increment("b", by=20)
        c.increment("c", by=5)
        self.assertEqual(c.total(), 35)

    def test_total_empty(self):
        self.assertEqual(AgentCounter().total(), 0)

    def test_total_with_negatives(self):
        c = AgentCounter()
        c.set("a", 10)
        c.set("b", -3)
        self.assertEqual(c.total(), 7)


class TopBottomTest(unittest.TestCase):
    def test_top_basic(self):
        c = AgentCounter({"a": 1, "b": 5, "c": 3})
        top = c.top(2)
        self.assertEqual(top[0], ("b", 5))
        self.assertEqual(top[1], ("c", 3))

    def test_top_n_larger_than_count(self):
        c = AgentCounter({"a": 1, "b": 2})
        self.assertEqual(len(c.top(10)), 2)

    def test_top_tie_broken_alphabetically(self):
        c = AgentCounter({"z": 5, "a": 5, "m": 5})
        top = c.top(3)
        self.assertEqual([name for name, _ in top], ["a", "m", "z"])

    def test_top_zero_is_empty(self):
        c = AgentCounter({"a": 1, "b": 2})
        self.assertEqual(c.top(0), [])

    def test_top_negative_is_empty(self):
        # Regression: a negative n must not slice from the end and return
        # all-but-one counter; it should be treated as "no entries".
        c = AgentCounter({"a": 5, "b": 3, "c": 1, "d": 9})
        self.assertEqual(c.top(-1), [])
        self.assertEqual(c.top(-2), [])

    def test_bottom_basic(self):
        c = AgentCounter({"a": 1, "b": 5, "c": 3})
        bot = c.bottom(2)
        self.assertEqual(bot[0], ("a", 1))
        self.assertEqual(bot[1], ("c", 3))

    def test_bottom_n_larger_than_count(self):
        c = AgentCounter({"a": 1})
        self.assertEqual(len(c.bottom(10)), 1)

    def test_bottom_tie_broken_alphabetically(self):
        c = AgentCounter({"z": 5, "a": 5, "m": 5})
        bot = c.bottom(3)
        self.assertEqual([name for name, _ in bot], ["a", "m", "z"])

    def test_bottom_zero_is_empty(self):
        c = AgentCounter({"a": 1, "b": 2})
        self.assertEqual(c.bottom(0), [])

    def test_bottom_negative_is_empty(self):
        # Regression: see test_top_negative_is_empty.
        c = AgentCounter({"a": 5, "b": 3, "c": 1, "d": 9})
        self.assertEqual(c.bottom(-1), [])
        self.assertEqual(c.bottom(-2), [])


class ToDictTest(unittest.TestCase):
    def test_to_dict(self):
        c = AgentCounter()
        c.increment("a", by=2)
        c.set("b", 7)
        self.assertEqual(c.to_dict(), {"a": 2, "b": 7})

    def test_to_dict_is_copy(self):
        c = AgentCounter({"x": 1})
        d = c.to_dict()
        d["x"] = 999
        self.assertEqual(c.get("x"), 1)


class RemoveClearTest(unittest.TestCase):
    def test_remove(self):
        c = AgentCounter()
        c.increment("x")
        c.remove("x")
        self.assertFalse(c.has("x"))

    def test_remove_missing_is_noop(self):
        c = AgentCounter()
        c.remove("nonexistent")
        self.assertEqual(c.count(), 0)

    def test_clear(self):
        c = AgentCounter()
        c.increment("a")
        c.increment("b")
        c.clear()
        self.assertEqual(c.count(), 0)
        self.assertEqual(c.total(), 0)


class ReprTest(unittest.TestCase):
    def test_repr_empty(self):
        r = repr(AgentCounter())
        self.assertIn("count=0", r)
        self.assertIn("total=0", r)

    def test_repr_with_entries(self):
        c = AgentCounter()
        c.increment("a", by=3)
        c.increment("b", by=7)
        r = repr(c)
        self.assertIn("count=2", r)
        self.assertIn("total=10", r)


if __name__ == "__main__":
    unittest.main()
