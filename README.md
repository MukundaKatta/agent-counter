# agent-counter

Named event counters for LLM agent telemetry. Track LLM calls, tool invocations, token usage, retries, and any other events during an agent run.

`AgentCounter` is a tiny, dependency-free wrapper around a `dict[str, int]`. Counters are created lazily on first write, default to zero, and support both increment/decrement and direct assignment. The package is fully type-hinted and ships a [PEP 561](https://peps.python.org/pep-0561/) `py.typed` marker, so type checkers pick up the annotations automatically.

## Install

```bash
pip install agent-counter
```

Requires Python 3.9 or newer. No runtime dependencies.

## Usage

```python
from agent_counter import AgentCounter

counters = AgentCounter()

counters.increment("llm_calls")
counters.increment("input_tokens", by=512)
counters.increment("tool_calls", by=3)
counters.decrement("retries_remaining")

print(counters.get("llm_calls"))   # 1
print(counters.total())             # sum of all counters
print(counters.top(3))              # 3 highest counters
print(counters.to_dict())           # snapshot as plain dict
```

### Inside an agent loop

```python
from agent_counter import AgentCounter

counters = AgentCounter()

def run_agent(task: str) -> None:
    for step in range(MAX_STEPS):
        response = call_llm(task)            # your LLM call
        counters.increment("llm_calls")
        counters.increment("input_tokens", by=response.usage.input_tokens)
        counters.increment("output_tokens", by=response.usage.output_tokens)

        for tool_call in response.tool_calls:
            counters.increment("tool_calls")
            counters.increment(f"tool:{tool_call.name}")

        if response.is_final:
            break

    # Emit one structured telemetry record at the end of the run.
    print("run finished:", counters.to_dict())
    print("most-used tools:", counters.top(3))
```

`top(n)` and `bottom(n)` are safe to call with any `n`: a non-positive `n`
returns an empty list, and an `n` larger than the number of counters simply
returns all of them (sorted, ties broken alphabetically).

## Methods

| Method | Description |
|--------|-------------|
| `.increment(name, by=1)` | Increment counter, return new value |
| `.decrement(name, by=1)` | Decrement counter, return new value |
| `.set(name, value)` | Set counter to exact value |
| `.get(name, default=0)` | Return counter value |
| `.reset(name)` | Reset counter to zero (keeps it) |
| `.reset_all()` | Reset all counters to zero |
| `.has(name)` | True if counter exists |
| `.names()` | Sorted list of counter names |
| `.count()` | Number of distinct counters |
| `.total()` | Sum of all counter values |
| `.top(n)` | n counters with highest values |
| `.bottom(n)` | n counters with lowest values |
| `.to_dict()` | Snapshot as plain dict |
| `.remove(name)` | Delete a counter |
| `.clear()` | Remove all counters |

## Development

The test suite uses only the Python standard library, so no extra
dependencies are needed to run it:

```bash
python -m unittest discover -s tests
```

## License

MIT
