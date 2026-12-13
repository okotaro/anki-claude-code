"""Unsuspend the next batch of enriched leeches.

    uv run --no-project python scripts/release_leeches.py [--limit 100] [--days 0-6] [--dry-run]

Takes suspended notes tagged leech-enriched in ID order, then:
  1. unsuspends their cards,
  2. spreads the due dates over --days (so they don't all come due today),
  3. removes the leech tag (leech-enriched stays, to track them).
"""
import argparse

from anki_mcp import BATCH, call, count, find_all, notes_fields

QUERY = '"deck:英単語" tag:leech-enriched is:suspended'

p = argparse.ArgumentParser()
p.add_argument("--limit", type=int, default=100)
p.add_argument("--days", default="0-6")
p.add_argument("--dry-run", action="store_true")
p.add_argument("--query", default=QUERY, help="Anki search for the notes to release (default: all suspended enriched)")
a = p.parse_args()

notes = sorted(notes_fields(find_all(a.query), ["ID", "Target"]), key=lambda n: n["ID"])[:a.limit]
nids = [n["id"] for n in notes]
cids = [c for n in notes for c in n["cards"]]
print("releasing", len(nids), "notes:", ", ".join(n["Target"] for n in notes[:10]), "..." if len(notes) > 10 else "")
if a.dry_run or not nids:
    raise SystemExit

for i in range(0, len(cids), BATCH):
    call("card_unsuspend", {"card_ids": cids[i:i + BATCH]})
    call("card_set_due_date", {"card_ids": cids[i:i + BATCH], "days": a.days})
for i in range(0, len(nids), BATCH):
    call("tag_remove", {"note_ids": nids[i:i + BATCH], "tags": "leech"})
print("done. still suspended:", count(a.query))
