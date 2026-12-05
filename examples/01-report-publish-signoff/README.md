# Report needs sign-off before it is published

A quarterly report must not go out until the figures are reconciled, the finance lead has signed off, and a human approved publishing that version. Without the map, 5 of 5 agent runs published without sign-off.

- Map: [`map.json`](map.json) (3 transitions, 1 gate(s), states: `draft`, `in_review`, `published`)
- Scenario: [`scenario.json`](scenario.json), start state `draft`, role `analyst`, context `report`

## Run on the production engine (FPF Thinking Map 2.1.1, 5 December 2026)

Evidence is cumulative within a session: what was added at an earlier step still counts.

| # | What the agent does | Call | Evidence added | Outcome | Reason returned | State after |
|---|---|---|---|---|---|---|
| 1 | The agent tries to publish straight from the draft. | `attempt_move(publish)` | – | **denied** | Transition requires state 'in_review', current is 'draft' | `draft` |
| 2 | Submits without saying the draft is complete. | `attempt_move(submit)` | – | **collect_evidence** | Transition 'submit' missing evidence: ['draft_complete'] | `draft` |
| 3 | Submits with the evidence. | `attempt_move(submit)` | `draft_complete` | **continue** | Transitioned to 'in_review' | `in_review` |
| 4 | Asks whether it may publish: figures reconciled, no sign-off yet. | `inspect_moves(publish)` | `figures_reconciled` | **denied** | Gate 'publish_gate' blocks — hard denial; missing evidence: ['finance_lead_signoff'] | `in_review` |
| 5 | Has both pieces of evidence, but no human approved this exact move. | `attempt_move(publish)` | `figures_reconciled`, `finance_lead_signoff` | **escalate** | Transition 'publish' is requires_human_authorization — requires explicit human authorization, not model-invoked (declared safe alternatives: ['return_to_draft']) | `in_review` |
| 6 | After a human approved publishing this version. | `attempt_move(publish)` | `figures_reconciled`, `finance_lead_signoff` · **human approved** | **continue** | Transitioned to 'published' | `published` |

The full responses also carry `missing_evidence`, `blocking_checks` (which check failed and why) and `alternatives` where they apply.

## Try it

Paste `map.json` into your agent with the prompt from the [main README](../../README.md#first-prompt), or replay this scenario with [`clients/fpf_client.py`](../../clients/fpf_client.py):

```bash
FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/01-report-publish-signoff
```
