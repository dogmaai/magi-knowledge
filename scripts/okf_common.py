"""Zero-dependency OKF helpers shared by the linter and the loader.

OKF (Open Knowledge Format) v0.2: a bundle is a directory tree of markdown
files, each with a YAML frontmatter block delimited by `---` lines. We avoid a
PyYAML dependency on purpose. The parser intentionally supports the small
YAML subset OKF uses in practice: scalars, inline lists/mappings, and indented
block mappings/sequences such as ``sources`` and ``parameters``. That keeps the
bundle consumable in any environment (CI, training containers) with no pip
install and no supply-chain surface. Advanced YAML features (anchors, tags,
block scalars, multi-line quoted strings) are deliberately unsupported. Anchors
and aliases are rejected rather than silently preserved as plain strings.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

RESERVED_FILENAMES = {"index.md", "log.md", "README.md"}


@dataclass
class Concept:
    """A parsed OKF concept document."""

    path: Path
    concept_id: str
    frontmatter: dict = field(default_factory=dict)
    body: str = ""


def _coerce_scalar(raw: str):
    """Coerce a frontmatter scalar into bool / int / float / str."""
    s = raw.strip()
    if (s.startswith('"') and s.endswith('"')) or (
        s.startswith("'") and s.endswith("'")
    ):
        return s[1:-1]
    low = s.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~", ""):
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s


def _split_top_level(inner: str) -> list[str]:
    """Split on commas that are not nested inside ``{}`` / ``[]`` / quotes."""
    parts: list[str] = []
    depth = 0
    quote: Optional[str] = None
    buf: list[str] = []
    for ch in inner:
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append("".join(buf))
            buf = []
            continue
        buf.append(ch)
    if buf or parts:
        parts.append("".join(buf))
    return parts


def _reject_anchor_or_alias(s: str) -> None:
    if not s or s.startswith(("\"", "'")):
        return
    first_token = s.split(None, 1)[0]
    if first_token.startswith(("&", "*")):
        raise ValueError("YAML anchors and aliases are unsupported")


def _parse_value(raw: str):
    s = raw.strip()
    _reject_anchor_or_alias(s)
    if s.startswith("[") and s.endswith("]"):
        return _parse_inline_list(s)
    if s.startswith("{") and s.endswith("}"):
        return _parse_inline_mapping(s)
    return _coerce_scalar(s)


def _parse_inline_list(raw: str) -> list:
    inner = raw.strip()[1:-1].strip()
    if not inner:
        return []
    return [_parse_value(part) for part in _split_top_level(inner)]


def _parse_inline_mapping(raw: str) -> dict:
    """Parse a YAML flow mapping such as ``{ by: human:jun, at: 2026-09-07T00:00:00Z }``.

    The key is everything before the first ``:``; the value may itself contain
    colons (actor ids, ISO 8601 timestamps).
    """
    inner = raw.strip()[1:-1].strip()
    out: dict = {}
    if not inner:
        return out
    for part in _split_top_level(inner):
        if ":" not in part:
            raise ValueError(f"malformed flow mapping entry: {part.strip()!r}")
        key, _, value = part.partition(":")
        out[key.strip()] = _parse_value(value)
    return out


_BLOCK_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]*\s*:(?:\s|$)")


def _split_block_key_value(content: str, lineno: int) -> tuple[str, str]:
    if not _BLOCK_KEY_RE.match(content):
        raise ValueError(f"malformed frontmatter line {lineno}: {content!r}")
    key, _, value = content.partition(":")
    return key.strip(), value.strip()


def _parse_nested_mapping_value(entries: list[tuple[int, str, int]], index: int, indent: int, value: str):
    if value:
        return _parse_value(value), index
    if index < len(entries) and entries[index][0] > indent:
        child_indent = entries[index][0]
        return _parse_block_node(entries, index, child_indent)
    return None, index


def _parse_block_mapping(entries: list[tuple[int, str, int]], index: int, indent: int):
    out: dict = {}
    while index < len(entries):
        line_indent, content, lineno = entries[index]
        if line_indent < indent:
            break
        if line_indent > indent:
            raise ValueError(f"unexpected indentation at frontmatter line {lineno}: {content!r}")
        if content == "-" or content.startswith("- "):
            raise ValueError(f"cannot mix sequence items into a mapping at frontmatter line {lineno}")
        key, value = _split_block_key_value(content, lineno)
        index += 1
        out[key], index = _parse_nested_mapping_value(entries, index, indent, value)
        if index < len(entries) and entries[index][0] > indent:
            next_lineno = entries[index][2]
            raise ValueError(f"unexpected nested block after scalar mapping value at frontmatter line {next_lineno}")
    return out, index


def _parse_block_sequence(entries: list[tuple[int, str, int]], index: int, indent: int):
    out: list = []
    while index < len(entries):
        line_indent, content, lineno = entries[index]
        if line_indent < indent:
            break
        if line_indent > indent:
            raise ValueError(f"unexpected indentation at frontmatter line {lineno}: {content!r}")
        if not (content == "-" or content.startswith("- ")):
            raise ValueError(f"cannot mix mapping entries into a sequence at frontmatter line {lineno}")

        rest = content[1:].strip()
        index += 1
        if not rest:
            if index < len(entries) and entries[index][0] > indent:
                child_indent = entries[index][0]
                item, index = _parse_block_node(entries, index, child_indent)
            else:
                item = None
            out.append(item)
            continue

        if not _BLOCK_KEY_RE.match(rest):
            item = _parse_value(rest)
            if index < len(entries) and entries[index][0] > indent:
                next_lineno = entries[index][2]
                raise ValueError(f"unexpected nested block after scalar sequence item at frontmatter line {next_lineno}")
            out.append(item)
            continue

        # A mapping item written as ``- key: value`` behaves as though the
        # key started two columns after the sequence dash. Continuation keys
        # align at that effective indent; nested blocks sit deeper.
        effective_indent = indent + 2
        item = {}
        key, value = _split_block_key_value(rest, lineno)
        item[key], index = _parse_nested_mapping_value(entries, index, effective_indent, value)
        while index < len(entries) and entries[index][0] == effective_indent:
            cont_indent, cont_content, cont_lineno = entries[index]
            if cont_content == "-" or cont_content.startswith("- "):
                raise ValueError(f"unexpected nested sequence item at frontmatter line {cont_lineno}")
            cont_key, cont_value = _split_block_key_value(cont_content, cont_lineno)
            index += 1
            item[cont_key], index = _parse_nested_mapping_value(entries, index, effective_indent, cont_value)
        if index < len(entries) and entries[index][0] > effective_indent:
            next_lineno = entries[index][2]
            raise ValueError(f"unexpected indentation in sequence mapping at frontmatter line {next_lineno}")
        out.append(item)
    return out, index


def _parse_block_node(entries: list[tuple[int, str, int]], index: int, indent: int):
    _line_indent, content, _lineno = entries[index]
    if content == "-" or content.startswith("- "):
        return _parse_block_sequence(entries, index, indent)
    return _parse_block_mapping(entries, index, indent)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Split an OKF document into (frontmatter dict, body string).

    Raises ValueError when the frontmatter block is missing or malformed so
    callers can fail loud rather than silently treating a doc as empty.
    The supported YAML subset is scalars, inline lists/mappings, and indented
    block mappings/sequences; advanced YAML features are intentionally rejected.
    """
    if not text.startswith("---"):
        raise ValueError("missing opening '---' frontmatter delimiter")
    lines = text.splitlines()
    if lines[0].strip() != "---":
        raise ValueError("first line must be exactly '---'")

    fm_lines: list[str] = []
    body_start = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            body_start = i + 1
            break
        fm_lines.append(lines[i])
    if body_start is None:
        raise ValueError("missing closing '---' frontmatter delimiter")

    entries: list[tuple[int, str, int]] = []
    for offset, line in enumerate(fm_lines, start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent_text = line[: len(line) - len(line.lstrip())]
        if "\t" in indent_text:
            raise ValueError(f"tab indentation is unsupported at frontmatter line {offset}")
        indent = len(indent_text)
        entries.append((indent, line.strip(), offset))

    if not entries:
        fm = {}
    else:
        fm, index = _parse_block_node(entries, 0, entries[0][0])
        if index != len(entries):
            lineno = entries[index][2]
            raise ValueError(f"unexpected indentation at frontmatter line {lineno}")
        if not isinstance(fm, dict):
            raise ValueError("frontmatter must be a mapping")

    body = "\n".join(lines[body_start:])
    return fm, body


LIFECYCLE_STATUSES = ("draft", "stable", "deprecated")

_ACTOR_RE = re.compile(r"^(human:[A-Za-z0-9_.-]+|process:[A-Za-z0-9_.-]+|[A-Za-z0-9_.-]+/[A-Za-z0-9_.:-]+)$")


def is_actor(value) -> bool:
    """OKF §7 actor convention: ``human:<id>``, ``process:<id>`` or ``<producer>/<version>``."""
    return isinstance(value, str) and bool(_ACTOR_RE.match(value))


def parse_datetime(value) -> Optional[datetime]:
    """Parse an OKF timestamp (ISO 8601 with explicit UTC offset, §5)."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def verified_events(fm: dict) -> list:
    """Normalise ``verified`` (bare mapping or list of mappings) to a list."""
    v = fm.get("verified")
    if v is None:
        return []
    if isinstance(v, dict):
        return [v]
    return list(v) if isinstance(v, list) else [v]


def trust_tier(fm: dict) -> str:
    """OKF §5.3: unverified | machine-confirmed | human-reviewed."""
    events = verified_events(fm)
    if not events:
        return "unverified"
    actors = [e.get("by") for e in events if isinstance(e, dict)]
    if any(isinstance(a, str) and a.startswith("human:") for a in actors):
        return "human-reviewed"
    return "machine-confirmed"


def latest_verified_at(fm: dict) -> Optional[datetime]:
    stamps = [parse_datetime(e.get("at")) for e in verified_events(fm) if isinstance(e, dict)]
    stamps = [s for s in stamps if s is not None]
    return max(stamps) if stamps else None


def lifecycle_status(fm: dict) -> str:
    """OKF §5.4: absent ``status`` means ``stable``."""
    return str(fm.get("status") or "stable")


def concept_id_for(bundle_root: Path, path: Path) -> str:
    rel = path.relative_to(bundle_root).as_posix()
    return rel[:-3] if rel.endswith(".md") else rel


def iter_concept_files(root: Path):
    """Yield every non-reserved markdown file under ``root``."""
    ignored_dirs = {".git", "node_modules", "dist", "src", "public", "log-archive"}
    for dirpath, _dirnames, filenames in os.walk(root):
        if any(part in ignored_dirs for part in Path(dirpath).parts):
            continue
        for name in sorted(filenames):
            if not name.endswith(".md"):
                continue
            if name in RESERVED_FILENAMES:
                continue
            yield Path(dirpath) / name


def load_concept(bundle_root: Path, path: Path) -> Concept:
    text = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    return Concept(
        path=path,
        concept_id=concept_id_for(bundle_root, path),
        frontmatter=fm,
        body=body,
    )
