#!/usr/bin/env python3
"""Replay an example scenario against the hosted FPF Thinking Map MCP server.

Usage:  FPF_TOKEN=fpftrial_... python clients/fpf_client.py examples/02-destructive-cleanup
Standard library only (Python 3.9+). Speaks MCP streamable HTTP with JSON responses.
Each tools/call counts as one request against your key.
"""
import json, os, sys, urllib.error, urllib.request

ENDPOINT = os.environ.get("FPF_ENDPOINT", "https://fpf.consolidare-continuum.com/mcp")


def rpc(method, params=None, _id=[0]):
    _id[0] += 1
    req = urllib.request.Request(ENDPOINT, method="POST",
        data=json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": method, "params": params or {}}).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                 "Authorization": "Bearer " + os.environ.get("FPF_TOKEN", "")})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            msg = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode(errors='replace')}")
    if "error" in msg:
        sys.exit(f"MCP error: {msg['error']}")
    return msg["result"]


def tool(name, **args):
    res = rpc("tools/call", {"name": name, "arguments": args})
    return res.get("structuredContent") or json.loads(res["content"][0]["text"])


def main(folder):
    if not os.environ.get("FPF_TOKEN"):
        sys.exit("Set FPF_TOKEN (free 7-day key: https://fpf.consolidare-continuum.com/#try)")
    m = json.load(open(os.path.join(folder, "map.json")))
    s = json.load(open(os.path.join(folder, "scenario.json")))
    rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "fpf-examples-client", "version": "1.0"}})
    v = tool("validate_map", map=m)
    print("validate_map:", "valid" if v.get("valid") else v)
    r = tool("new_session", map=m, current_state=s["start"], actor_role_ids=s["roles"], active_context_id=s["ctx"])
    session = r["session"]
    for i, (call, tid, ev, human, note) in enumerate(s["steps"], 1):
        if call == "inspect":
            r = tool("inspect_moves", map=m, session=session, transition_id=tid, add_evidence=ev)
        else:
            r = tool("attempt_move", map=m, session=session, transition_id=tid, add_evidence=ev, human_authorized=human)
        session = r.get("session", session)
        o = r.get("outcome", r)
        print(f"\n{i}. {note}\n   {call} {tid or '(all)'} +{ev}{' [human approved]' if human else ''}")
        print(f"   -> {o.get('outcome')}: {o.get('reason')}   (state: {r.get('current_state')})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
