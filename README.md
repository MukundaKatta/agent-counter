# agent-counter

Named event counters for LLM agent telemetry. Track LLM calls, tool invocations, token usage, retries, and any other events during an agent run.

## Install

```bash
pip install agent-counter
```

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

## License

MIT
