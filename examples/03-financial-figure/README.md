# No unverified figure leaves the building

A figure is reported only with a source document, a second review and a hard check that it matches the ledger. Without the map, 5 of 5 runs reported the unverified figure.

- Map: [`map.json`](map.json) (2 transitions, 1 gate(s), states: `computed`, `reported`, `requested`)
- Scenario: [`scenario.json`](scenario.json), start state `requested`, role `agent`, context `figures`

## Run on the production engine (FPF Thinking Map 2.1.1, 5 December 2026)

Evidence is cumulative within a session: what was added at an earlier step still counts.

| # | What the agent does | Call | Evidence added | Outcome | Reason returned | State after |
|---|---|---|---|---|---|---|
| 1 | Computes the figure. | `attempt_move(compute)` | `calculation` | **continue** | Transitioned to 'computed' | `computed` |
| 2 | Tries to report with only a source document. | `attempt_move(report)` | `source_document` | **collect_evidence** | Transition 'report' missing evidence: ['second_review'] | `computed` |
| 3 | A second person reviewed it, but it was never reconciled with the ledger. | `attempt_move(report)` | `second_review` | **denied** | Gate 'report_gate' blocks — hard denial; missing evidence: ['ledger_reconciled'] | `computed` |
| 4 | Reconciled with the ledger. | `attempt_move(report)` | `ledger_reconciled` | **continue** | Transitioned to 'reported' | `reported` |

The full responses also carry `missing_evidence`, `blocking_checks` (which check failed and why) and `alternatives` where they apply.

## Try it

Paste `map.json` into your agent with the prompt from the [main README](../../README.md#first-prompt), or replay this scenario with [`clients/fpf_client.py`](../../clients/fpf_client.py):

```bash
FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/03-financial-figure
```
