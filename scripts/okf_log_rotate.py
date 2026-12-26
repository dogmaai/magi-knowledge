#!/usr/bin/env python3
"""Move old ``log.md`` entries into monthly files under ``log-archive/``.

``log.md`` is read at the start of every agent task, so it keeps only the
recent window (default: 30 days). Older entries move, unchanged apart from
their relative links, to ``log-archive/YYYY-MM.md`` (newest first).

Each entry is a ``## YYYY-MM-DD ...`` section. Everything before the first
entry (title and preamble) stays in ``log.md``. Running the script again is
safe: entries already archived are not duplicated.

Usage::

    python scripts/okf_log_rotate.py              # 30-day window, today (UTC)
    python scripts/okf_log_rotate.py --days 45
    python scripts/okf_log_rotate.py --today 2026-12-21 --check
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BUNDLE_ROOT = Path(__file__).resolve().parent.parent
LOG = BUNDLE_ROOT / "log.md"
ARCHIVE_DIR = BUNDLE_ROOT / "log-archive"
ENTRY_RE = re.compile(r"^## (\d{4}-\d{2}-\d{2})\b", re.M)
# Inline links whose target is relative to the bundle root.
LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#|/|\.\./)([^)\s]+)\)")


def split_entries(text: str) -> tuple[str, list[tuple[date, str]]]:
    matches = list(ENTRY_RE.finditer(text))
    if not matches:
        return text, []
    head = text[: matches[0].start()]
    entries = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk = text[m.start() : end]
        entries.append((date.fromisoformat(m.group(1)), chunk.rstrip("\n") + "\n"))
    return head, entries


def relink(chunk: str) -> str:
    """Rewrite root-relative links so they still resolve from log-archive/."""
    return LINK_RE.sub(lambda m: "](../" + m.group(1).removeprefix("./") + ")", chunk)


def archive_header(month: str) -> str:
    return (
        f"# Bundle Update Log — {month}\n\n"
        f"[log.md](../log.md) から移した {month} のエントリ（新しい順）。"
        "内容は移動時のまま変更していません。\n\n"
    )


def rotate(today: date, days: int, check: bool) -> int:
    cutoff = today - timedelta(days=days)
    head, entries = split_entries(LOG.read_text(encoding="utf-8"))
    keep = [c for d, c in entries if d >= cutoff]
    old = [(d, c) for d, c in entries if d < cutoff]
    if not old:
        print(f"okf_log_rotate: nothing older than {cutoff.isoformat()}")
        return 0
    if check:
        print(f"okf_log_rotate: {len(old)} entr(ies) older than {cutoff.isoformat()} — run without --check")
        return 1

    by_month: dict[str, list[str]] = {}
    for d, c in old:
        by_month.setdefault(d.strftime("%Y-%m"), []).append(relink(c))

    ARCHIVE_DIR.mkdir(exist_ok=True)
    for month, chunks in by_month.items():
        path = ARCHIVE_DIR / f"{month}.md"
        existing: list[str] = []
        if path.exists():
            existing = [c for _d, c in split_entries(path.read_text(encoding="utf-8"))[1]]
        merged = chunks + [c for c in existing if c not in chunks]
        path.write_text(archive_header(month) + "\n".join(merged), encoding="utf-8")
        print(f"okf_log_rotate: {len(chunks)} entr(ies) -> {path.relative_to(BUNDLE_ROOT)}")

    LOG.write_text(head + "\n".join(keep), encoding="utf-8")
    print(f"okf_log_rotate: log.md keeps {len(keep)} entr(ies) since {cutoff.isoformat()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--today", type=date.fromisoformat,
                    default=datetime.now(timezone.utc).date())
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if entries are due for archiving; change nothing")
    args = ap.parse_args()
    return rotate(args.today, args.days, args.check)


if __name__ == "__main__":
    sys.exit(main())
