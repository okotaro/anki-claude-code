"""Fetch the next batch of notes to enrich, sorted by ID.

    uv run --no-project python scripts/fetch_batch.py <query> <out.json> [--limit 100]

Prints one line per note (id, Target, Meaning, Example) so the fields can be
written, and saves the same data to <out.json>.
"""
import argparse
import json

from anki_mcp import find_all, notes_fields

p = argparse.ArgumentParser()
p.add_argument("query")
p.add_argument("out")
p.add_argument("--limit", type=int, default=100)
a = p.parse_args()

notes = notes_fields(find_all(a.query), ["ID", "Target", "Meaning", "Example"])
notes.sort(key=lambda n: n["ID"])
batch = notes[:a.limit]
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(batch, f, ensure_ascii=False, indent=0)
print("matching", len(notes), "batch", len(batch))
for n in batch:
    print(f'{n["id"]}\t{n["Target"]}\t{n["Meaning"]}\t{n["Example"]}')
