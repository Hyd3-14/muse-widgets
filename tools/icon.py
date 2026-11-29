#!/usr/bin/env python3
"""Look up Lucide icons from catalog/icons.jsonl without reading it whole.

Usage:
    python3 tools/icon.py get NAME [NAME ...]
    python3 tools/icon.py search QUERY [--limit N]

`get` prints the full <svg class="cw-icon" ...> element for each name,
ready to paste into a widget next to a text label. `search` prints up to
N candidate names (best first) for an English keyword or a Japanese word
found in tools/icon-synonyms.json. Only this output enters the agent's
context; the store itself (2,321 icons) stays on disk.
"""

from __future__ import annotations

import json
import sys
from difflib import get_close_matches
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "catalog" / "icons.jsonl"
SYNONYMS = Path(__file__).resolve().parent / "icon-synonyms.json"
SVG_OPEN = ('<svg class="cw-icon" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">')


def load_store() -> dict[str, dict]:
    icons = {}
    with STORE.open() as fh:
        for line in fh:
            row = json.loads(line)
            icons[row["name"]] = row
    return icons


def load_synonyms() -> dict[str, list[str]]:
    if not SYNONYMS.exists():
        return {}
    return json.loads(SYNONYMS.read_text())


def cmd_get(names: list[str]) -> int:
    icons = load_store()
    failed = False
    for name in names:
        row = icons.get(name)
        if row is None:
            close = get_close_matches(name, icons.keys(), n=3)
            hint = f" (close: {', '.join(close)})" if close else ""
            print(f"unknown icon: {name}{hint}", file=sys.stderr)
            failed = True
            continue
        print(f"<!-- {name} -->")
        print(f"{SVG_OPEN}{row['svg']}</svg>")
    return 1 if failed else 0


def score(name: str, words: list[str], direct: list[str]) -> int:
    if name in direct:
        return 1000 - direct.index(name) * 10
    parts = name.split("-")
    total = 0
    for word in words:
        if word in parts:
            total += 40
        elif any(part.startswith(word) for part in parts):
            total += 25
        elif word in name:
            total += 15
        elif any(word in part for part in parts):
            total += 10
    return total


def cmd_search(query: str, limit: int) -> int:
    icons = load_store()
    synonyms = load_synonyms()
    expansion = synonyms.get(query, [])
    direct = [w for w in expansion if w in icons]
    words = [w for w in expansion if w not in direct]
    for name in direct:
        words += name.split("-")
    if not expansion:
        words = query.lower().replace("_", "-").split("-")
        words += query.lower().split()
    words = [w for w in dict.fromkeys(words) if w]
    ranked = sorted(
        ((score(name, words, direct) - (5 if "alias_of" in icons[name] else 0),
          name) for name in icons),
        key=lambda pair: (-pair[0], pair[1]),
    )
    hits = [name for value, name in ranked if value > 0][:limit]
    if not hits:
        print(f"no icons matched: {query}", file=sys.stderr)
        return 1
    for name in hits:
        row = icons[name]
        note = f" (alias of {row['alias_of']})" if "alias_of" in row else ""
        print(f"{name}{note}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    command, rest = argv[1], argv[2:]
    if command == "get":
        return cmd_get(rest)
    if command == "search":
        limit = 5
        if "--limit" in rest:
            idx = rest.index("--limit")
            limit = int(rest[idx + 1])
            rest = rest[:idx] + rest[idx + 2:]
        return cmd_search(" ".join(rest), limit)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
