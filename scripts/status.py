"""Show how much of the SVL enrichment / leech work is left.

    uv run --no-project python scripts/status.py
"""
from anki_mcp import count

SVL = '"deck:英単語" tag:SVL12000'
rows = [
    ("SVL notes", SVL),
    ("  Example still empty", f"{SVL} Example:"),
    ("    active leeches", f"{SVL} Example: tag:leech -is:suspended"),
    ("    due within 7 days", f"{SVL} Example: -is:suspended prop:due<=7"),
    ("    due within 30 days", f"{SVL} Example: -is:suspended prop:due<=30"),
    ("Enriched leeches still suspended", '"deck:英単語" tag:leech-enriched is:suspended'),
    ("Due today (whole deck)", '"deck:英単語" is:due'),
]
for label, q in rows:
    print(f"{label:34}{count(q):>6}")
