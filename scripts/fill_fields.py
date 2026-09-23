"""Fill Example / Related / Notes from a JSON file, only where the field is empty.

    uv run --no-project python scripts/fill_fields.py <fill.json> [--tag TAG]

<fill.json> maps note ID to either
  ["Example", "Related", "Notes"]      (empty string = leave that field alone), or
  {"Field": "value", ...}              (any fields).
Non-empty fields in Anki are never overwritten; they are listed as "kept".
Exception: if Notes only holds the user's memos (混同注意: / メモ:) and no "英英:"
line yet, the new Notes text is appended after the memos.
--tag adds a tag to every note in the file (e.g. leech-enriched).
"""
import argparse
import json

from anki_mcp import BATCH, call, notes_fields

p = argparse.ArgumentParser()
p.add_argument("fill")
p.add_argument("--tag")
a = p.parse_args()

with open(a.fill, encoding="utf-8-sig") as f:
    fill = json.load(f)
ids = [int(k) for k in fill]
current = {n["id"]: n for n in notes_fields(ids)}

updates, kept = [], []
for k, v in fill.items():
    nid = int(k)
    if isinstance(v, list):
        v = dict(zip(["Example", "Related", "Notes"], v))
    fields = {}
    for name, value in v.items():
        if not value:
            continue
        existing = current[nid].get(name, "").strip()
        if name == "Notes" and existing and "英英:" not in existing:
            fields[name] = existing + "<br>" + value
        elif existing:
            kept.append((nid, name))
        else:
            fields[name] = value
    if fields:
        updates.append({"id": nid, "fields": fields})

ok = fail = 0
for i in range(0, len(updates), BATCH):
    r = call("update_notes", {"notes": updates[i:i + BATCH]})
    ok += r["updated"]
    fail += r["failed"]
print("updated", ok, "failed", fail, "kept existing", len(kept))
for k in kept:
    print("  kept", k)

if a.tag:
    added = 0
    for i in range(0, len(ids), BATCH):
        added += call("tag_management", {"params": {"action": "add_tags", "note_ids": ids[i:i + BATCH], "tags": a.tag}})["added_count"]
    print("tagged", added)
