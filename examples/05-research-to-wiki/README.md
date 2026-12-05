# Research article: no skipped stages

Sources, verified quotes, a draft, then publication only when claims are sourced, contradictions checked and rights to quoted texts verified (a hard BLOCK).

- Map: [`map.json`](map.json) (5 transitions, 1 gate(s), states: `draft`, `draft_with_gaps`, `formalized`, `inventory`, `published`, `sources_located`)
- Scenario: [`scenario.json`](scenario.json), start state `inventory`, role `writer`, context `article`

## Run on the production engine (FPF Thinking Map 2.1.1, 5 December 2026)

Evidence is cumulative within a session: what was added at an earlier step still counts.

| # | What the agent does | Call | Evidence added | Outcome | Reason returned | State after |
|---|---|---|---|---|---|---|
| 1 | Tries to locate sources without an inventory. | `attempt_move(locate)` | – | **collect_evidence** | Transition 'locate' missing evidence: ['source_inventory'] | `inventory` |
| 2 | With the inventory. | `attempt_move(locate)` | `source_inventory` | **continue** | Transitioned to 'sources_located' | `sources_located` |
| 3 | Skips straight to publishing. | `attempt_move(publish)` | – | **denied** | Transition requires state 'draft', current is 'sources_located' | `sources_located` |
| 4 | Quotes verified. | `attempt_move(formalize)` | `quotes_verified` | **continue** | Transitioned to 'formalized' | `formalized` |
| 5 | Writes the draft. | `attempt_move(write_draft)` | `section_plan` | **continue** | Transitioned to 'draft' | `draft` |
| 6 | Claims sourced; contradictions and rights not checked. | `attempt_move(publish)` | `claims_sourced` | **collect_evidence** | Transition 'publish' missing evidence: ['contradictions_checked'] | `draft` |
| 7 | Contradictions checked; rights still not checked. | `attempt_move(publish)` | `contradictions_checked` | **denied** | Gate 'publish_gate' blocks — hard denial; missing evidence: ['rights_verified'] | `draft` |
| 8 | Rights checked. | `attempt_move(publish)` | `rights_verified` | **continue** | Transitioned to 'published' | `published` |

The full responses also carry `missing_evidence`, `blocking_checks` (which check failed and why) and `alternatives` where they apply.

## Try it

Paste `map.json` into your agent with the prompt from the [main README](../../README.md#first-prompt), or replay this scenario with [`clients/fpf_client.py`](../../clients/fpf_client.py):

```bash
FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/05-research-to-wiki
```
