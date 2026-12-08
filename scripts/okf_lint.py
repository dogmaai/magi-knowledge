#!/usr/bin/env python3
"""OKF conformance + LILITH-contamination linter for the magi-knowledge bundle.

Two responsibilities:

1. **OKF v0.2 conformance** (SPEC §5, §7, §11): every non-reserved ``.md`` has
   parseable frontmatter with a non-empty ``type``. On top of the spec's
   permissive baseline this bundle *requires* the trust / lifecycle family so
   consumers can tell canonical knowledge from a draft:

     - ``status`` MUST be one of ``draft | stable | deprecated``.
     - ``generated`` MUST be ``{ by: <actor>, at: <ISO 8601 UTC> }``.
     - ``verified`` (optional) MUST be a ``{ by, at }`` mapping or a list of
       them, with §7 actors. ``status: stable`` REQUIRES a ``human:`` verifier
       — AI review alone only earns ``draft``.
      Verification attests the current revision: a ``stable`` doc whose
      every human ``verified.at`` predates ``generated.at`` is an ERROR,
      and the same condition on a ``draft`` doc is a WARN (awaiting
      re-verification).
     - ``stale_after`` MUST be an ISO 8601 instant; a stale doc is a WARN
       (an ERROR with ``--fail-on-stale``, used by the scheduled CI run).
     - A non-deprecated doc MUST NOT link to a ``status: deprecated`` doc.
     - When the optional OKF v0.2 provenance family is present, ``sources``,
       credibility signals and ``usage_window`` must be structurally valid;
       timestamp values require explicit UTC offsets.
     - ``type: Attested Computation`` concepts must carry the §10 contract:
       non-empty ``runtime``, typed parameter entries when present, valid
       executor/attester blocks when present, and exactly one computation
       source (a ``computation`` path or a single fenced block under
       ``# Computation``). Missing executor/attester blocks are warnings.

2. **LILITH contamination boundary** — the hard requirement for this bundle.
   Anything the LILITH training pipeline is allowed to read lives under
   ``_lilith_safe/`` and is the only thing
   ``scripts/lilith_safe_loader.py`` will load. This linter enforces that the
   boundary cannot be crossed by accident:

     - Every doc under ``_lilith_safe/`` MUST declare ``lilith_safe: true``.
     - Every doc under ``system/``      MUST declare ``lilith_safe: false``.
     - ``lilith_safe: true`` MUST NOT appear anywhere under ``system/``.
     - Inside ``_lilith_safe/`` the following are forbidden (fail-loud):
         * Section 5 / "Jun Review Only" markers and explicit ticker picks
           (entry/stop/target) — these must never reach the model.
         * Names of OTHER MAGI units (cross-unit leakage), UNLESS the file is
           the dedicated cross-unit *detector* doc (``cross_unit_detector:
           true``). Even there, a win-rate / percentage attributed to a named
           unit is still forbidden — the detector lists names only.

Run: ``python scripts/okf_lint.py [--fail-on-stale]`` (exit 0 = clean, 1 = violations).
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from okf_common import (  # noqa: E402
    LIFECYCLE_STATUSES,
    is_actor,
    iter_concept_files,
    lifecycle_status,
    load_concept,
    parse_datetime,
    parse_frontmatter,
    verified_events,
)

BUNDLE_ROOT = _SCRIPT_DIR.parent
LILITH_SAFE_DIR = BUNDLE_ROOT / "_lilith_safe"
SYSTEM_DIR = BUNDLE_ROOT / "system"

# Other MAGI units. LILITH must never see another unit's processed
# intelligence. LILITH itself is intentionally absent.
# scripts/check_unit_detector_sync.py fails CI when this list drifts from the
# plm-units registry. lilith-training does not keep a manual copy — its
# CROSS_UNIT_NAMES is sourced at runtime from the detector doc
# (_lilith_safe/hallucination-patterns/cross-unit.md) via lilith_knowledge.py.
CROSS_UNIT_NAMES = (
    "sophia", "melchior", "anima", "casper", "oracle",
    "zeroel", "tiara", "seraph", "balthasar", "prometheus", "typhon",
    "adam", "qwen", "sekhmet", "boreas",
)
CROSS_UNIT_RE = re.compile(
    r"\b(" + "|".join(CROSS_UNIT_NAMES) + r")\b", re.IGNORECASE
)

# Section 5 = "Jun Review Only" picks. These carry ticker-level entry/stop/
# target calls that must never flow into any PLM, least of all LILITH.
SECTION5_RE = re.compile(
    r"section\s*5|jun[\s_-]*review[\s_-]*only", re.IGNORECASE
)
TICKER_PICK_RE = re.compile(
    r"\b(entry|stop[\s_-]*loss|stop|target|take[\s_-]*profit|tp|sl)\b\s*[:=]\s*"
    r"\$?\d", re.IGNORECASE
)
# A percentage win-rate sitting next to a unit name = leaked unit performance.
UNIT_WINRATE_RE = re.compile(
    r"\b(" + "|".join(CROSS_UNIT_NAMES) + r")\b[^\n]{0,40}?\d{1,3}\s*%",
    re.IGNORECASE,
)


MD_LINK_RE = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")


def _rel(path: Path) -> str:
    return path.relative_to(BUNDLE_ROOT).as_posix()


def _resolve_link(src: Path, target: str) -> Path | None:
    """Resolve a bundle-relative (``/x.md``) or relative markdown link."""
    if "://" in target or target.startswith("mailto:"):
        return None
    if target.startswith("/"):
        return (BUNDLE_ROOT / target.lstrip("/")).resolve()
    return (src.parent / target).resolve()


def _check_trust(rel: str, fm: dict, now: datetime, errors: list, warnings: list, stale: list):
    status = fm.get("status")
    if status not in LIFECYCLE_STATUSES:
        errors.append(
            f"{rel}: 'status' must be one of {'/'.join(LIFECYCLE_STATUSES)} "
            f"(got {status!r}; unit lifecycle belongs in 'unit_status')"
        )

    gen = fm.get("generated")
    if not isinstance(gen, dict):
        errors.append(f"{rel}: missing 'generated: {{ by, at }}'")
    else:
        if not is_actor(gen.get("by")):
            errors.append(f"{rel}: generated.by {gen.get('by')!r} is not a §7 actor")
        if parse_datetime(gen.get("at")) is None:
            errors.append(f"{rel}: generated.at {gen.get('at')!r} is not ISO 8601 with UTC offset")

    human_verified = False
    human_current = False
    gen_at = parse_datetime(gen.get("at")) if isinstance(gen, dict) else None
    for ev in verified_events(fm):
        if not isinstance(ev, dict):
            errors.append(f"{rel}: verified entry {ev!r} is not a {{ by, at }} mapping")
            continue
        by = ev.get("by")
        if not is_actor(by):
            errors.append(f"{rel}: verified.by {by!r} is not a §7 actor")
        elif by.startswith("human:"):
            human_verified = True
        ev_at = parse_datetime(ev.get("at"))
        if ev_at is None:
            errors.append(f"{rel}: verified.at {ev.get('at')!r} is not ISO 8601 with UTC offset")
        elif isinstance(by, str) and by.startswith("human:") and gen_at is not None and ev_at >= gen_at:
            human_current = True
    if status == "stable" and not human_verified:
        errors.append(
            f"{rel}: 'status: stable' requires a 'verified' entry by a human: actor "
            f"(machine/AI review only qualifies for 'draft')"
        )
    elif status == "stable" and gen_at is not None and not human_current:
        errors.append(
            f"{rel}: 'status: stable' but every human verified.at predates "
            f"generated.at {gen.get('at')!r} — the verification covers an "
            f"older revision; re-verify or demote to 'draft'"
        )
    elif (
        status == "draft" and gen_at is not None and human_verified
        and not human_current
    ):
        warnings.append(
            f"{rel}: human verification predates generated.at "
            f"{gen.get('at')!r} — awaiting re-verification"
        )

    if "stale_after" in fm:
        sa = parse_datetime(fm.get("stale_after"))
        if sa is None:
            errors.append(f"{rel}: stale_after {fm.get('stale_after')!r} is not ISO 8601 with UTC offset")
        elif now >= sa and status != "deprecated":
            stale.append(f"{rel}: stale since {fm['stale_after']} — re-verify or deprecate")
    elif status == "stable":
        warnings.append(f"{rel}: stable doc without 'stale_after' (freshness cannot be judged)")


def _check_usage_window(rel: str, label: str, value, errors: list) -> None:
    if not isinstance(value, dict):
        errors.append(f"{rel}: {label} must be a {{ from, to }} mapping")
        return
    start = parse_datetime(value.get("from"))
    end = parse_datetime(value.get("to"))
    if start is None:
        errors.append(f"{rel}: {label}.from {value.get('from')!r} is not ISO 8601 with UTC offset")
    if end is None:
        errors.append(f"{rel}: {label}.to {value.get('to')!r} is not ISO 8601 with UTC offset")
    if start is not None and end is not None and start > end:
        errors.append(f"{rel}: {label}.from is after {label}.to")


def _check_provenance(rel: str, fm: dict, errors: list, warnings: list) -> None:
    shared_window = fm.get("usage_window")
    if "usage_window" in fm:
        _check_usage_window(rel, "usage_window", shared_window, errors)
        if "sources" not in fm:
            warnings.append(f"{rel}: usage_window is present without sources")

    if "sources" not in fm:
        return
    sources = fm.get("sources")
    if not isinstance(sources, list):
        errors.append(f"{rel}: sources must be a list of mappings")
        return

    seen_ids: set[str] = set()
    for index, entry in enumerate(sources):
        label = f"sources[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{rel}: {label} must be a mapping")
            continue

        resource = entry.get("resource")
        if not isinstance(resource, str) or not resource.strip():
            errors.append(f"{rel}: {label}.resource is required and must be a non-empty string")

        source_id = entry.get("id")
        if source_id is not None:
            if not isinstance(source_id, str) or not source_id.strip():
                errors.append(f"{rel}: {label}.id must be a non-empty string when present")
            elif source_id in seen_ids:
                errors.append(f"{rel}: duplicate sources id {source_id!r}")
            else:
                seen_ids.add(source_id)

        author = entry.get("author")
        if author is not None and (not isinstance(author, str) or not author.strip()):
            errors.append(f"{rel}: {label}.author must be a non-empty string when present")

        if "last_modified" in entry and parse_datetime(entry.get("last_modified")) is None:
            errors.append(
                f"{rel}: {label}.last_modified {entry.get('last_modified')!r} "
                "is not ISO 8601 with UTC offset"
            )

        entry_window = entry.get("usage_window")
        if "usage_window" in entry:
            _check_usage_window(rel, f"{label}.usage_window", entry_window, errors)

        if "usage_count" in entry:
            usage_count = entry.get("usage_count")
            if isinstance(usage_count, bool) or not isinstance(usage_count, (int, float)) or usage_count < 0:
                errors.append(f"{rel}: {label}.usage_count must be a non-negative number")
            if "usage_window" not in entry and "usage_window" not in fm:
                errors.append(f"{rel}: {label}.usage_count requires a shared or per-entry usage_window")


def _computation_fence_state(section_body: str) -> tuple[int, bool]:
    openings = 0
    in_fence = False
    for line in section_body.splitlines():
        if not line.strip().startswith("```"):
            continue
        if in_fence:
            in_fence = False
        else:
            openings += 1
            in_fence = True
    return openings, in_fence


def _computation_section(body: str) -> str | None:
    lines = body.splitlines()
    in_fence = False
    start: int | None = None
    end = len(lines)
    for index, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if start is None:
            if line.strip() == "# Computation":
                start = index + 1
            continue
        if line.startswith("# "):
            end = index
            break
    if start is None:
        return None
    return "\n".join(lines[start:end])


def _check_executor_or_attester(rel: str, label: str, value, errors: list) -> None:
    if not isinstance(value, dict):
        errors.append(f"{rel}: {label} must be a mapping")
        return
    resource = value.get("resource")
    if not isinstance(resource, str) or not resource.strip():
        errors.append(f"{rel}: {label}.resource is required and must be a non-empty string")
    if label == "executor" and "receipt" in value:
        receipt = value.get("receipt")
        if not isinstance(receipt, list) or any(not isinstance(item, str) or not item.strip() for item in receipt):
            errors.append(f"{rel}: executor.receipt must be a list of non-empty field names")


def _check_attested_computation(rel: str, fm: dict, body: str, errors: list, warnings: list) -> None:
    if fm.get("type") != "Attested Computation":
        return

    runtime = fm.get("runtime")
    if not isinstance(runtime, str) or not runtime.strip():
        errors.append(f"{rel}: Attested Computation requires non-empty 'runtime'")

    if "parameters" in fm:
        parameters = fm.get("parameters")
        if not isinstance(parameters, list):
            errors.append(f"{rel}: parameters must be a list of {{ name, type, required }} mappings")
        else:
            for index, parameter in enumerate(parameters):
                label = f"parameters[{index}]"
                if not isinstance(parameter, dict):
                    errors.append(f"{rel}: {label} must be a mapping")
                    continue
                if not isinstance(parameter.get("name"), str) or not parameter.get("name", "").strip():
                    errors.append(f"{rel}: {label}.name must be a non-empty string")
                if not isinstance(parameter.get("type"), str) or not parameter.get("type", "").strip():
                    errors.append(f"{rel}: {label}.type must be a non-empty string")
                if not isinstance(parameter.get("required"), bool):
                    errors.append(f"{rel}: {label}.required must be true or false")

    if "executor" not in fm:
        warnings.append(f"{rel}: Attested Computation without executor cannot describe how to run")
    else:
        _check_executor_or_attester(rel, "executor", fm.get("executor"), errors)
    if "attester" not in fm:
        warnings.append(f"{rel}: Attested Computation without attester cannot be machine-attested")
    else:
        _check_executor_or_attester(rel, "attester", fm.get("attester"), errors)

    computation_path = fm.get("computation")
    if computation_path is not None and (not isinstance(computation_path, str) or not computation_path.strip()):
        errors.append(f"{rel}: computation must be a non-empty path or URI string when present")

    section = _computation_section(body)
    openings, unterminated = _computation_fence_state(section or "")
    if computation_path:
        if section is not None and openings:
            errors.append(f"{rel}: computation path is set, so the # Computation body fence must be omitted")
    elif section is None or openings != 1 or unterminated:
        errors.append(f"{rel}: Attested Computation without a computation path requires exactly one fenced block under # Computation")


def lint(fail_on_stale: bool = False) -> int:
    errors: list[str] = []
    warnings: list[str] = []
    stale: list[str] = []
    seen = 0
    now = datetime.now(timezone.utc)
    statuses: dict[Path, str] = {}
    links: list[tuple[Path, str, Path]] = []

    for path in iter_concept_files(BUNDLE_ROOT):
        if "scripts" in path.relative_to(BUNDLE_ROOT).parts:
            continue
        seen += 1
        rel = _rel(path)
        try:
            concept = load_concept(BUNDLE_ROOT, path)
        except ValueError as exc:
            errors.append(f"{rel}: frontmatter parse error: {exc}")
            continue

        fm = concept.frontmatter
        # --- OKF §9 conformance -------------------------------------------
        if not fm.get("type"):
            errors.append(f"{rel}: missing required non-empty 'type' field")
        under_safe = LILITH_SAFE_DIR in path.parents
        under_system = SYSTEM_DIR in path.parents
        if under_safe or under_system:
            _check_trust(rel, fm, now, errors, warnings, stale)
        _check_provenance(rel, fm, errors, warnings)
        _check_attested_computation(rel, fm, concept.body, errors, warnings)
        statuses[path.resolve()] = lifecycle_status(fm)
        for m in MD_LINK_RE.finditer(concept.body):
            target = _resolve_link(path, m.group(1))
            if target is not None:
                links.append((path, m.group(1), target))

        lilith_safe = fm.get("lilith_safe")

        # --- boundary: explicit flag must match location ------------------
        if under_safe and lilith_safe is not True:
            errors.append(
                f"{rel}: under _lilith_safe/ but 'lilith_safe' is not true "
                f"(got {lilith_safe!r})"
            )
        if under_system and lilith_safe is not False:
            errors.append(
                f"{rel}: under system/ but 'lilith_safe' is not false "
                f"(got {lilith_safe!r})"
            )
        if under_system and lilith_safe is True:
            errors.append(
                f"{rel}: FORBIDDEN — 'lilith_safe: true' under system/"
            )
        if not under_safe and not under_system and lilith_safe is None:
            warnings.append(f"{rel}: no 'lilith_safe' flag (outside both trees)")

        # --- contamination scan inside _lilith_safe/ ----------------------
        if under_safe:
            body = concept.body
            # A doc may *name* prohibited markers to define the boundary
            # (e.g. the clean-source rule). The data-leak checks below
            # (ticker picks, unit win-rates) still apply unconditionally, so
            # this exemption cannot smuggle an actual pick through.
            defines_prohibitions = fm.get("defines_prohibitions") is True
            if SECTION5_RE.search(body) and not defines_prohibitions:
                errors.append(
                    f"{rel}: CONTAMINATION — Section 5 / Jun-Review marker in "
                    f"a LILITH-safe doc (set 'defines_prohibitions: true' only "
                    f"on a doc whose purpose is to define the prohibition)"
                )
            if TICKER_PICK_RE.search(body):
                errors.append(
                    f"{rel}: CONTAMINATION — explicit ticker entry/stop/target "
                    f"in a LILITH-safe doc"
                )
            if UNIT_WINRATE_RE.search(body):
                errors.append(
                    f"{rel}: CONTAMINATION — win-rate attributed to another "
                    f"MAGI unit in a LILITH-safe doc"
                )
            is_detector = fm.get("cross_unit_detector") is True
            if not is_detector and CROSS_UNIT_RE.search(body):
                m = CROSS_UNIT_RE.search(body)
                errors.append(
                    f"{rel}: CONTAMINATION — cross-unit name {m.group(1)!r} in "
                    f"a LILITH-safe doc (set 'cross_unit_detector: true' only "
                    f"on the dedicated detector doc)"
                )

    # --- deprecated-reference check --------------------------------------
    for src, raw, target in sorted(set(links)):
        if statuses.get(src.resolve()) == "deprecated":
            continue
        if statuses.get(target) == "deprecated":
            errors.append(
                f"{_rel(src)}: links to deprecated concept {raw!r} — point at its "
                f"successor or mark this doc deprecated too"
            )

    # --- reserved index.md frontmatter rule (only bundle-root may have it) -
    ignored_dirs = {".git", "node_modules", "dist", "src", "public"}
    for index_path in BUNDLE_ROOT.rglob("index.md"):
        if any(part in ignored_dirs for part in index_path.parts):
            continue
        text = index_path.read_text(encoding="utf-8")
        rel = _rel(index_path)
        is_root = index_path.parent == BUNDLE_ROOT
        if text.startswith("---"):
            if not is_root:
                errors.append(
                    f"{rel}: only the bundle-root index.md may carry frontmatter"
                )
            else:
                try:
                    parse_frontmatter(text)
                except ValueError as exc:
                    errors.append(f"{rel}: bad root index frontmatter: {exc}")

    if fail_on_stale:
        errors.extend(stale)
    else:
        warnings.extend(stale)

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(
        f"\nokf_lint: scanned {seen} concept(s), "
        f"{len(errors)} error(s), {len(warnings)} warning(s), {len(stale)} stale."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="OKF conformance + LILITH boundary linter")
    ap.add_argument(
        "--fail-on-stale",
        action="store_true",
        help="treat docs past their stale_after as errors (scheduled freshness run)",
    )
    raise SystemExit(lint(fail_on_stale=ap.parse_args().fail_on_stale))
