#!/usr/bin/env python3
"""Check that relative links in the Markdown docs point at files that exist.

External links (http, mailto) are skipped: they would make CI depend on other people's servers.
Usage: python3 scripts/check_links.py [root]
"""
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SKIP_DIRS = {".git", "node_modules", ".pytest_cache"}


def broken_links(root: Path):
    for md in sorted(root.rglob("*.md")):
        if SKIP_DIRS & set(md.relative_to(root).parts):
            continue
        in_code = False
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            for target in LINK.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                if path and not (md.parent / path).exists():
                    yield md.relative_to(root), n, target


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    bad = list(broken_links(root))
    for f, n, target in bad:
        print(f"{f}:{n}: broken link -> {target}")
    print(f"{len(bad)} broken link(s)" if bad else "all relative links ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
