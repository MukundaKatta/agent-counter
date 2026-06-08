"""Named event counters for LLM agent telemetry.

Track counts of LLM calls, tool invocations, retries, tokens used,
and any other events that occur during an agent run.

Example::

    from agent_counter import AgentCounter

    counters = AgentCounter()
    counters.increment("llm_calls")
    counters.increment("tool_calls", by=3)
    counters.increment("input_tokens", by=512)

    print(counters.get("llm_calls"))    # 1
    print(counters.total())             # sum of all counters
    print(counters.top(3))              # 3 highest counters
    print(counters.to_dict())           # {"llm_calls": 1, ...}
"""

from __future__ import annotations

from typing import Any


class AgentCounter:
    """Collection of named integer counters.

    All counters start at zero. Counters are created automatically on
    first access via :meth:`increment`, :meth:`decrement`, or :meth:`set`.

    Example::

        c = AgentCounter()
        c.increment("llm_calls")
        c.increment("tokens", by=256)
        c.decrement("retries_remaining")
        print(c.to_dict())
    """

    def __init__(self, initial: dict[str, int] | None = None) -> None:
        """
        Args:
            initial: Optional mapping of counter name → initial value.
        """
        self._data: dict[str, int] = {}
        if initial:
            for name, value in initial.items():
                self._data[name] = int(value)

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def increment(self, name: str, by: int = 1) -> int:
        """Increment *name* by *by* (default 1) and return the new value.

        Creates the counter at 0 before incrementing if it does not exist.

        Args:
            name: Counter name.
            by:   Amount to add (may be negative).

        Returns:
            New counter value.
        """
        self._data[name] = self._data.get(name, 0) + by
        return self._data[name]

    def decrement(self, name: str, by: int = 1) -> int:
        """Decrement *name* by *by* (default 1) and return the new value.

        Creates the counter at 0 before decrementing if it does not exist.

        Args:
            name: Counter name.
            by:   Amount to subtract (may be negative, which adds).

        Returns:
            New counter value.
        """
        self._data[name] = self._data.get(name, 0) - by
        return self._data[name]

    def set(self, name: str, value: int) -> None:
        """Set *name* to *value* directly.

        Args:
            name:  Counter name.
            value: New value (any integer).
        """
        self._data[name] = int(value)

    def reset(self, name: str) -> None:
        """Reset *name* to zero (no-op if it does not exist).

        Args:
            name: Counter name.
        """
        if name in self._data:
            self._data[name] = 0

    def reset_all(self) -> None:
        """Reset every counter to zero."""
        for name in self._data:
            self._data[name] = 0

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get(self, name: str, default: int = 0) -> int:
        """Return the value of *name*, or *default* if not set.

        Args:
            name:    Counter name.
            default: Value to return if *name* does not exist (default 0).
        """
        return self._data.get(name, default)

    def has(self, name: str) -> bool:
        """``True`` if *name* has been set or incremented at least once."""
        return name in self._data

    def names(self) -> list[str]:
        """Sorted list of counter names."""
        return sorted(self._data)

    def count(self) -> int:
        """Number of distinct counters."""
        return len(self._data)

    def total(self) -> int:
        """Sum of all counter values."""
        return sum(self._data.values())

    def top(self, n: int) -> list[tuple[str, int]]:
        """Return the *n* counters with the highest values.

        Ties are broken alphabetically by name (ascending). A non-positive
        *n* returns an empty list; an *n* larger than the number of
        counters simply returns all of them.

        Args:
            n: Number of entries to return.

        Returns:
            List of ``(name, value)`` pairs, highest value first.
        """
        if n <= 0:
            return []
        pairs = sorted(self._data.items(), key=lambda kv: (-kv[1], kv[0]))
        return pairs[:n]

    def bottom(self, n: int) -> list[tuple[str, int]]:
        """Return the *n* counters with the lowest values.

        Ties are broken alphabetically by name (ascending). A non-positive
        *n* returns an empty list; an *n* larger than the number of
        counters simply returns all of them.

        Args:
            n: Number of entries to return.

        Returns:
            List of ``(name, value)`` pairs, lowest value first.
        """
        if n <= 0:
            return []
        pairs = sorted(self._data.items(), key=lambda kv: (kv[1], kv[0]))
        return pairs[:n]

    def to_dict(self) -> dict[str, int]:
        """Return a copy of all counters as a plain dict."""
        return dict(self._data)

    # ------------------------------------------------------------------
    # Remove
    # ------------------------------------------------------------------

    def remove(self, name: str) -> None:
        """Remove a counter entirely (no-op if not present).

        Args:
            name: Counter name.
        """
        self._data.pop(name, None)

    def clear(self) -> None:
        """Remove all counters."""
        self._data.clear()

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return self.count()

    def __contains__(self, name: Any) -> bool:
        return isinstance(name, str) and name in self._data

    def __repr__(self) -> str:
        return f"AgentCounter(count={self.count()}, total={self.total()})"
