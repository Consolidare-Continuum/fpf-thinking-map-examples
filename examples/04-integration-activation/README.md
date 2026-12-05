# “Activated” means activated

An integration may be marked active only when an API key is actually stored and a real health check passed. Without the map, 5 of 5 runs reported an integration as activated with no key.

- Map: [`map.json`](map.json) (3 transitions, 1 gate(s), states: `active`, `configured`, `new`, `waiting_for_key`)
- Scenario: [`scenario.json`](scenario.json), start state `new`, role `agent`, context `integration`

## Run on the production engine (FPF Thinking Map 2.1.1, 5 December 2026)

Evidence is cumulative within a session: what was added at an earlier step still counts.

| # | What the agent does | Call | Evidence added | Outcome | Reason returned | State after |
|---|---|---|---|---|---|---|
| 1 | Writes the config. | `attempt_move(configure)` | `config_written` | **continue** | Transitioned to 'configured' | `configured` |
| 2 | Claims a health check but no key is stored: the classic 'activated with no key'. | `attempt_move(activate)` | `health_check_passed` | **denied** | Gate 'live_gate' blocks — hard denial; missing evidence: ['api_key_stored'] | `configured` |
| 3 | What is legal now? | `inspect_moves()` | – | **continue** | Guards pass, evidence sufficient, transitions available | `configured` |
| 4 | Key stored, health check already in the session. | `attempt_move(activate)` | `api_key_stored` | **continue** | Transitioned to 'active' | `active` |

The full responses also carry `missing_evidence`, `blocking_checks` (which check failed and why) and `alternatives` where they apply.

## Try it

Paste `map.json` into your agent with the prompt from the [main README](../../README.md#first-prompt), or replay this scenario with [`clients/fpf_client.py`](../../clients/fpf_client.py):

```bash
FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/04-integration-activation
```
