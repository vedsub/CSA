# Support Agent Callback Features

## Callback Features

| # | Feature | Hook | Returns on trigger |
| --- | --- | --- | --- |
| 1 | Initialise user session state | `before_agent` | `Content` if user unknown |
| 2 | Personalise the prompt | `before_model` | `None` (mutates request) |
| 3 | Authorisation and privacy | `before_tool` | error `dict` |
| 4 | Tool-result caching | `before_tool` + `after_tool` | cached `dict` / `None` |
| 5 | Ticket rate limit per session | `before_tool` + `after_tool` | error `dict` |
| 6 | Competitor guardrail | `before_model` | `LlmResponse` |

## Callback Chain Order

```python
before_model=[competitor_guardrail, personalize_prompt]
before_tool=[authorize_tool_call, rate_limit_tickets, cache_lookup]
after_tool=[cache_store, count_tickets, log_tool_call]
```
