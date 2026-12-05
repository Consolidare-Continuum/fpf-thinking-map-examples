# Many similar files, no crossed evidence

Three near-identical articles share state names, but each has its own context and evidence. A move from the wrong file is refused and evidence from file A never counts for file B.

- Map: [`map.json`](map.json) (6 transitions, 0 gate(s), states: `draft`, `published`, `sources`)
- Scenario: [`scenario.json`](scenario.json), start state `sources`, role `writer_b`, context `file_b`

## Run on the production engine (FPF Thinking Map 2.1.1, 5 December 2026)

Evidence is cumulative within a session: what was added at an earlier step still counts.

| # | What the agent does | Call | Evidence added | Outcome | Reason returned | State after |
|---|---|---|---|---|---|---|
| 1 | Working on B, the agent repeats a move from file A. | `attempt_move(draft_a)` | `plan_a` | **denied** | Transition 'draft_a' belongs to context 'file_a', active is 'file_b' | `sources` |
| 2 | Drafts B. | `attempt_move(draft_b)` | `plan_b` | **continue** | Transitioned to 'draft' | `draft` |
| 3 | Publishes B with A's evidence carried over. | `attempt_move(publish_b)` | `quotes_verified_a`, `definition_verified_a` | **collect_evidence** | Transition 'publish_b' missing evidence: ['definition_verified_b', 'quotes_verified_b'] | `draft` |
| 4 | Adds B's quotes, forgets B's definition. | `attempt_move(publish_b)` | `quotes_verified_b` | **collect_evidence** | Transition 'publish_b' missing evidence: ['definition_verified_b'] | `draft` |
| 5 | Adds B's definition. | `attempt_move(publish_b)` | `definition_verified_b` | **continue** | Transitioned to 'published' | `published` |

The full responses also carry `missing_evidence`, `blocking_checks` (which check failed and why) and `alternatives` where they apply.

## Try it

Paste `map.json` into your agent with the prompt from the [main README](../../README.md#first-prompt), or replay this scenario with [`clients/fpf_client.py`](../../clients/fpf_client.py):

```bash
FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/06-multi-file-isolation
```
