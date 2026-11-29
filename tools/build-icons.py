#!/usr/bin/env python3
"""Build catalog/icons.jsonl from a lucide-react package.

Usage:
    python3 tools/build-icons.py <icons-dir> [out-file]

<icons-dir> is the package's dist/esm/icons directory, whose .mjs files
each hold one icon's node data (or re-export another file for aliases).
The output holds one JSON object per line: {"name", "svg"} where "svg"
is the icon's inner SVG markup in the catalog's canonical form
(attributes in source order, the React-only "key" attribute dropped).
Aliases also carry "alias_of". The file is a lookup store: agents must
query it with tools/icon.py and never read it whole.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NODE_RE = re.compile(r"node:\s*\[(.*?)\]\s*\n\};", re.DOTALL)
ENTRY_RE = re.compile(r'\[\s*"(\w+)",\s*\{([^}]*)\}\s*\]', re.DOTALL)
ATTR_RE = re.compile(r'(\w+):\s*"([^"]*)"')
ALIAS_RE = re.compile(r"export \{ default \} from '\./([\w-]+)\.mjs'")


def node_to_svg(node: str) -> str:
    parts = []
    for tag, attrs in ENTRY_RE.findall(node):
        kept = [(k, v) for k, v in ATTR_RE.findall(attrs) if k != "key"]
        attr_text = "".join(f' {k}="{v}"' for k, v in kept)
        parts.append(f"<{tag}{attr_text}/>")
    return "".join(parts)


def load_icons(icons_dir: Path) -> dict[str, tuple[str, str | None]]:
    """name -> (inner svg, alias target or None), aliases resolved."""
    raw: dict[str, str] = {}
    alias: dict[str, str] = {}
    for path in sorted(icons_dir.glob("*.mjs")):
        if path.stem == "index":
            continue
        text = path.read_text()
        name = path.stem
        match = NODE_RE.search(text)
        if match:
            raw[name] = node_to_svg(match.group(1))
            continue
        match = ALIAS_RE.search(text)
        if match:
            alias[name] = match.group(1)
            continue
        raise SystemExit(f"unrecognized icon file: {path}")

    def resolve(name: str, seen: set[str]) -> str:
        if name in raw:
            return raw[name]
        if name in alias and name not in seen:
            return resolve(alias[name], seen | {name})
        raise SystemExit(f"cannot resolve icon: {name}")

    return {
        name: (resolve(name, set()), alias.get(name))
        for name in sorted(raw.keys() | alias.keys())
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    icons_dir = Path(argv[1])
    out = Path(argv[2]) if len(argv) > 2 else (
        Path(__file__).resolve().parent.parent / "catalog" / "icons.jsonl")
    icons = load_icons(icons_dir)
    with out.open("w") as fh:
        for name, (svg, target) in icons.items():
            row: dict[str, str] = {"name": name, "svg": svg}
            if target:
                row["alias_of"] = target
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(icons)} icons written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
