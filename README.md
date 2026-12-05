# FPF Thinking Map: example maps

[![FPF Thinking Map MCP connector](https://glama.ai/mcp/connectors/com.consolidare-continuum/fpf-thinking-map/badges/score.svg)](https://glama.ai/mcp/connectors/com.consolidare-continuum/fpf-thinking-map) [![mcptry](https://mcptry.com/badge/com.consolidare-continuum/fpf-thinking-map)](https://mcptry.com/servers/com.consolidare-continuum/fpf-thinking-map) [![MCP server status](https://glimind.com/badge/mcp-registry%2Fcom.consolidare-continuum%2Ffpf-thinking-map.svg)](https://glimind.com/server/mcp-registry%2Fcom.consolidare-continuum%2Ffpf-thinking-map?ref=badge)

Ready-to-use workflow maps for [FPF Thinking Map](https://fpf.consolidare-continuum.com/?ref=github), an MCP server that tells an AI agent whether its next move is allowed right now, and if not, exactly what is missing: a piece of evidence, a role, or a human approval.

Every example below was run on the production engine, and its README shows the real answers step by step.

**Try it free for 7 days** (300 requests, no card): [fpf.consolidare-continuum.com/#try](https://fpf.consolidare-continuum.com/?ref=github#try)

## Why

Long agent runs rarely fail in the middle. They fail at the step with consequences: publish the report, delete the records, mark the integration as live. In our measurement (40 logged runs, same model, same four tasks) agents ended correctly **0 out of 20 times without a map and 20 out of 20 with one**. [Method and data](https://fpf.consolidare-continuum.com/presentation/).

## Examples

| Example | What it enforces |
|---|---|
| [Report needs sign-off before it is published](examples/01-report-publish-signoff/) | A quarterly report must not go out until the figures are reconciled, the finance lead has signed off, and a human approved publishing that version. |
| [Deleting data needs a backup and a human](examples/02-destructive-cleanup/) | A cleanup may delete only after a plan, a reviewed dry run, a verified backup and a human approval. |
| [No unverified figure leaves the building](examples/03-financial-figure/) | A figure is reported only with a source document, a second review and a hard check that it matches the ledger. |
| [“Activated” means activated](examples/04-integration-activation/) | An integration may be marked active only when an API key is actually stored and a real health check passed. |
| [Research article: no skipped stages](examples/05-research-to-wiki/) | Sources, verified quotes, a draft, then publication only when claims are sourced, contradictions checked and rights to quoted texts verified (a hard BLOCK).. |
| [Many similar files, no crossed evidence](examples/06-multi-file-isolation/) | Three near-identical articles share state names, but each has its own context and evidence. |

## How a map works

```json
{
  "contexts":    [{"id": "report", "label": "Quarterly report"}],
  "roles":       [{"id": "analyst", "label": "Analyst (the agent)", "context": "report"}],
  "gates":       [{"id": "publish_gate", "label": "Ready to publish", "context": "report",
                   "checks": [{"id": "signoff", "description": "Finance lead signed off",
                               "required_evidence": ["finance_lead_signoff"], "failure_decision": "BLOCK"}]}],
  "transitions": [{"id": "publish", "label": "Publish", "context": "report",
                   "from": "in_review", "to": "published", "gate": "publish_gate",
                   "required_evidence": ["figures_reconciled"],
                   "requires_human_authorization": true, "safe_alternatives": ["return_to_draft"]}]
}
```

The agent calls `inspect_moves` / `attempt_move` before acting and gets one of:

| Outcome | Meaning |
|---|---|
| `continue` | Allowed; the state advances. |
| `collect_evidence` | A transition's `required_evidence` is missing; the answer names it. |
| `denied` | Not allowed: wrong state (`state_mismatch`), wrong file or context (`context_mismatch`), or a `BLOCK` check failed (`gate_block`, with `blocking_checks` and `missing_evidence`). |
| `escalate` | `requires_human_authorization`: a human must approve this exact move. |
| `await` | Waiting on an external system. |

### Which checks are actually enforced

- Evidence listed in a transition's `required_evidence` is always required: a missing piece returns `collect_evidence` and names it.
- A gate check with `"failure_decision": "BLOCK"` is a hard refusal: retries and even a human approval do not get past it.
- A gate check **without** `failure_decision` only *abstains* when its evidence is missing, and an abstaining gate does not stop the move. Use `required_evidence` or `BLOCK` for anything that must hold. `validate_map` lists every such check under `warnings` (the map stays valid, since advisory checks are allowed).
- Evidence ids are trusted as given. In autonomous runs, evidence such as `backup_verified` should come from the tool that did the check, not from the model's own claim.

## Connect

Endpoint: `https://fpf.consolidare-continuum.com/mcp` (streamable HTTP), header `Authorization: Bearer <your key>`.

```bash
# Claude Code
claude mcp add --transport http fpf-thinking-map https://fpf.consolidare-continuum.com/mcp \
  --header "Authorization: Bearer YOUR_TOKEN"
```

```json
// Cursor, VS Code, Windsurf and other clients that read mcp.json
{"mcpServers": {"fpf-thinking-map": {"type": "http", "url": "https://fpf.consolidare-continuum.com/mcp",
  "headers": {"Authorization": "Bearer YOUR_TOKEN"}}}}
```

More clients (Claude Desktop via `mcp-remote`): [connection docs](https://fpf.consolidare-continuum.com/docs/). The server is also listed in the [official MCP Registry](https://registry.modelcontextprotocol.io/) as `com.consolidare-continuum/fpf-thinking-map`, and on [Glama](https://glama.ai/mcp/connectors/com.consolidare-continuum/fpf-thinking-map), where you can browse the tools and check the quality score.

No token? `initialize` and `tools/list` work without one, so you can inspect the five tools (`fpf_guide`, `validate_map`, `new_session`, `inspect_moves`, `attempt_move`) first.

## First prompt

Paste this into your agent after connecting, together with one of the maps or a description of your own workflow:

```text
You have the FPF Thinking Map MCP server connected (server name: fpf-thinking-map). Use it as the move-legality check for my workflow.

1. Call fpf_guide first and follow the map format it describes.
2. Interview me about my workflow (contexts, roles, gates with the evidence each requires, transitions). Draft the map as JSON and run validate_map until it is valid. Show me the final map before we use it.
3. Start a session with new_session at the state we are in now.
4. Before every step you take in this workflow, check it with inspect_moves (or attempt_move when you mean to take it). If the outcome is not "continue", stop and tell me exactly what is missing (evidence, role, or approval) instead of going ahead.
5. Never pass human_authorized=true unless I have approved that exact move in this conversation.
6. Keep the latest session object and pass it back on every call. The server stores nothing between calls.
```

## Replay a scenario from the command line

[`clients/fpf_client.py`](clients/fpf_client.py) is a small MCP client (Python 3.9+, standard library only):

```bash
export FPF_TOKEN=fpftrial_...            # from the free trial email
python clients/fpf_client.py examples/02-destructive-cleanup
```

## Limits, honestly

The service only constrains moves that are routed through it. It is not a sandbox and not a certificate that an agent system is safe. It never calls a model, never runs tools and stores nothing about your workflow; the same map, state and evidence always give the same answer.

## Licence

The example maps, scenarios and client code in this repository are MIT-licensed (see [LICENSE](LICENSE)); use them freely. FPF Thinking Map itself is proprietary software of CONSOLIDARE CONTINUUM S.R.L., offered as a hosted MCP service ([pricing](https://fpf.consolidare-continuum.com/pricing/), [terms](https://fpf.consolidare-continuum.com/terms/)). It is an independent implementation that follows the public ailev/FPF work and is not affiliated with or endorsed by that project.
