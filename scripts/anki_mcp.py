"""Minimal client for the Anki MCP server (streamable HTTP).

Lets scripts call the same tools as Claude's mcp__anki__* tools without passing
thousands of note IDs through the conversation. The server URL comes from
ANKI_MCP_URL (default http://127.0.0.1:3141/, the one in .mcp.json).
"""
import json
import os
import sys
import urllib.request

URL = os.environ.get("ANKI_MCP_URL", "http://127.0.0.1:3141/")
BATCH = 100  # the server rejects more than 100 notes per call

_session = None
_id = 0

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _post(payload):
    global _session
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if _session:
        headers["Mcp-Session-Id"] = _session
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=600) as r:
        _session = r.headers.get("Mcp-Session-Id") or _session
        body = r.read().decode("utf-8")
        ctype = r.headers.get("Content-Type", "")
    if not body.strip():
        return None
    if "text/event-stream" in ctype:
        msgs = [json.loads(l[5:]) for l in body.splitlines() if l.startswith("data:") and l[5:].strip()]
        return msgs[-1] if msgs else None
    return json.loads(body)


def _init():
    global _id
    _id += 1
    _post({"jsonrpc": "2.0", "id": _id, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "anki-claude-code-scripts", "version": "1"}}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"})


def call(tool, args):
    """Call an Anki MCP tool (name without the mcp__anki__ prefix) and return its result."""
    global _id
    if _session is None:
        _init()
    _id += 1
    resp = _post({"jsonrpc": "2.0", "id": _id, "method": "tools/call",
                  "params": {"name": tool, "arguments": args}})
    if "error" in resp:
        raise RuntimeError(resp["error"])
    res = resp["result"]
    if res.get("structuredContent") is not None:
        out = res["structuredContent"]
        return out.get("result", out) if isinstance(out, dict) and set(out) == {"result"} else out
    text = "".join(c.get("text", "") for c in res.get("content", []))
    try:
        return json.loads(text)
    except ValueError:
        if res.get("isError"):
            raise RuntimeError(text)
        return text


def find_all(query):
    """All note IDs matching an Anki search query."""
    ids, offset = [], 0
    while True:
        r = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += r["noteIds"]
        if not r.get("hasMore"):
            return ids
        offset += 500


def notes_fields(ids, fields=None):
    """[{id, cards, <field>: value, ...}] for the given note IDs."""
    out = []
    for i in range(0, len(ids), BATCH):
        args = {"notes": ids[i:i + BATCH]}
        if fields:
            args["include_fields"] = fields
        for n in call("notes_info", args)["notes"]:
            out.append({"id": n["noteId"], "cards": n["cards"],
                        **{k: v["value"] for k, v in n["fields"].items()}})
    return out


def count(query):
    return call("find_notes", {"query": query, "limit": 1})["total"]
