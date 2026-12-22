---
type: Guard Layer
title: JEV Decision Validator
description: Deterministic typed validator on the place_order path — cross-checks the order against the session's linked log_analysis before the shadow/broker path. Not an LLM.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-22T03:19:00Z }
stale_after: 2027-04-18T10:11:00Z
tags: [guard, jev, validation, decision-integrity]
layer: JEV
on_fail: warn (JEV_MODE=shadow) / block (JEV_MODE=enforce)
---

> Implemented in `magi-core` (#480, #485; JEV 2.0.0 by #766). `JEV_MODE=shadow`
> (default) records verdicts without stopping orders; enforcement requires a
> separate change, Jun approval, and independent review.

> **JEV 2.0.0 — merged and running in shadow, not human-verified
> (updated 2026-12-22 by claude/cloud).** GPT/Codex wrote the 2.0.0 revision
> for [magi-core#766](https://github.com/dogmaai/magi-core/pull/766)
> (implementation `aacff681cba2fa21a3af595d4423a438e5483fb4`, base
> `9206041e1bf6c7310adac816b53ac93f15b7eba9`, against OKF
> `c69e1ff81e456adb7536fb9dfd7b9d8bc4cefce4`). #766 was merged at
> 2026-12-20T09:26:32Z (merge commit `111346e`) and the magi-core
> "Deploy to Cloud Run" run for `111346e` succeeded at 2026-12-20T09:27Z.
> `deploy.yml` sets no `JEV_MODE`, so production runs the code default
> `shadow` (checked in magi-core `c89a591`; the live Cloud Run environment was
> not read). The human:jun verifications of 2026-09-22T01:09:00Z and
> 2026-10-20T10:11:00Z cover the 1.x baseline only. The open policy choices
> were decided on 2026-12-22 ([below](#jev-200-decisions-2026-12-22)). This document stays
> `draft` until the retrospective review and the
> [stabilization check](#before-returning-to-stable) are done and Jun
> verifies it. The `stale_after`
> deadline is the 1.x one, retained.

# JEV 2.0.0 decisions (2026-12-22)

Jun asked the PM to decide ("PMとして判断して", 2026-12-22 08:55 UTC, Claude
Duet). The items below are the PM's (claude/cloud) decisions; Jun's merge of
the change that adds this section confirms them. They match the running code,
so no magi-core change is needed.

1. **Analysis-age setting ceiling:** 24 h. An over-limit or invalid
   `JEV_MAX_ANALYSIS_AGE_MS` falls back to the 30 min default, as the code
   does now (the clip-to-24 h alternative from gemini-code-assist on
   magi-knowledge#267 is not adopted). Reason: JEV runs in shadow, so the
   choice stops no order, and keeping the code as it is keeps code and OKF in
   step without a deploy.
2. **Future-timestamp tolerance:** 5 s (`CLOCK_DRIFT_TOLERANCE_MS`).
3. **Shadow ERROR journal budget:** one thoughts-journal attempt per 5 min per
   (session, unit) per process.
4. **Independent review of magi-core#766:** the review recorded on the PR (a
   second GPT/Codex agent started by the implementing GPT/Codex agent, posted
   from the `dogmaai` account) does **not** count under the
   [independence rule](/COLLABORATION.md#changes-requiring-independent-review).
   The Codex connector review failed on its usage limit.
5. **Retrospective review of magi-core#766:** required. Because GPT/Codex
   implemented #766, Devin reviews `9206041..111346e` (`lib/jev.js`,
   `lib/jev-journal.js`, the JEV block of `src/llm.js` and the tests) and
   records the result on [magi-core#757](https://github.com/dogmaai/magi-core/issues/757)
   or #766. **Not done yet.**
6. **Source of the 2026-12-20 log entries:** the two ChatGPT-request lines in
   `log.md` stay marked as unconfirmed transcriptions until Jun checks his
   ChatGPT history (not urgent).

`status` stays `draft`: returning to `stable` still needs the
[stabilization check](#before-returning-to-stable), item 5 and Jun's
`verified` entry.

# Purpose

JEV is a **deterministic typed validator**, not a reasoning model. LLM units
own market reasoning; JEV only checks that the resulting order is
structurally consistent with the `log_analysis` it claims to follow —
catching decisions that have drifted "off the rails" before they can reach
the shadow/broker path. It performs no LLM calls and no I/O.

# Pipeline position

Runs inside `place_order` in `magi-core/src/llm.js`, **after the L0
emergency kill switch, the [trading policy](trading-policy.md) and
[L0.5](l0-5.md) checks and L1.6.RECON, and before the shadow-mode short
circuit**, so every unit (live and `TRADE_MODE=SHADOW`) receives a verdict.
Orders blocked by L1.6.RECON (ledger↔broker divergence) return before
reaching JEV, so they receive no JEV verdict and do not consume the linked
analysis — a retry once reconciliation succeeds is validated against the
same analysis.

# Verdicts

`PASS | BLOCK | ESCALATE`. `CLAMP` is intentionally absent — sizing clamps
belong to L1.6/L2.6/L2.7.

| Code | Check | Severity |
|---|---|---|
| `JEV_SCHEMA_SYMBOL` | symbol format | block |
| `JEV_SCHEMA_SIDE` | side ∈ {buy, sell} | block |
| `JEV_SCHEMA_QTY` | qty finite and > 0; number or non-empty numeric string, never boolean/container | block |
| `JEV_SCHEMA_REASON` | reason present and non-trivial | block |
| `JEV_CONFIDENCE_INVALID` | confidence finite within [0,1]; reject missing/null/blank/boolean/container values before numeric conversion | block |
| `JEV_THOUGHT_MISSING` | no linked log_analysis for the symbol | block |
| `JEV_THOUGHT_SYMBOL_MISMATCH` | analysis symbol missing or ≠ order symbol | block |
| `JEV_THOUGHT_HOLD` | analysis action HOLD but an order was placed | block |
| `JEV_THOUGHT_ACTION_UNSUPPORTED` | analysis action missing/blank or outside {BUY, SELL, HOLD} | block |
| `JEV_THOUGHT_ACTION_MISMATCH` | BUY↔sell / SELL↔buy | block |
| `JEV_REASONING_THIN` | analysis reasoning below minimum length | block |
| `JEV_ANALYSIS_BAD_TIMESTAMP` | epoch timestamp `ts` missing/invalid, `ts < 0`, or `ts > evaluation_time + 5000 ms` | block |
| `JEV_CONFIDENCE_EXTREME` | confidence ≥ 0.99 (uncalibrated certainty) | escalate |
| `JEV_THOUGHT_ID_MISMATCH` | echoed thought_id ≠ session registry | escalate |
| `JEV_ANALYSIS_STALE` | analysis older than `JEV_MAX_ANALYSIS_AGE_MS` | escalate |

Verdict precedence: `BLOCK` > `ESCALATE` > `PASS`.

# Modes and fail policy

* `JEV_MODE=shadow` (default): non-PASS verdicts are recorded via
  `logGuardBlock('JEV', …)` as `WARN_ONLY` rows with `skipNotify`; orders are
  never stopped.
* `JEV_MODE=enforce`: `BLOCK`/`ESCALATE` reject the order (`blocked_by:
  'jev'`) and notify the operator. **Exception (Jun decision
  2026-09-21):** a non-PASS verdict on a *risk-reducing* order (an exit
  or a pure short cover, measured via `isIncreasingExposure` against
  live positions) never blocks — it is journaled as `WARN_ONLY`
  instead. Positions must always be unwindable, same principle as the
  validator-error policy below, L0 degraded mode, and L1.7.
  Position-lookup failure treats the order as risk-increasing
  (fail-closed).
* `JEV_MODE=off`: validator skipped.

Tunables: `JEV_MIN_REASONING_LEN` (20), `JEV_MIN_REASON_LEN` (4),
`JEV_MAX_ANALYSIS_AGE_MS` (30 min). An unset or blank setting uses the
default; a negative or non-numeric `JEV_MIN_*` value also uses its default,
and an unrecognized `JEV_MODE` value runs as `shadow` (unchanged by 2.0.0;
`readJevConfig` in magi-core `c89a591`).

**Bounds (2.0.0, running; decided 2026-12-22):** `JEV_MAX_ANALYSIS_AGE_MS` accepts values from zero
through 86,400,000 ms (24 h). Values above that ceiling fall back to the
unchanged 30-minute default, as do invalid values (not clipped; see the
[2026-12-22 decisions](#jev-200-decisions-2026-12-22)). Exact
cutoff age remains valid; an older analysis escalates. Timestamp comparison
uses the same captured evaluation instant as the audit event. A fixed 5 s
future-time tolerance accommodates small wall-clock corrections: up to
and including 5 s ahead is valid; anything further ahead is invalid (decided
2026-12-22). Numeric strings
remain accepted; missing, blank, boolean and container timestamps do not.
An explicitly invalid or over-limit age setting is visible in each audit
event as `analysis_age_config_fallback=true`, together with the effective
`max_analysis_age_ms`. An unset/blank setting selects the ordinary default
and has fallback=false. The limit is not silently clipped to 24 h.

If the validator itself throws, the policy follows the L0 degraded
principle: risk-reducing orders pass, risk-increasing orders are blocked in
enforce mode.

# Input contract

`validateDecision({ params, analysis, config, now })` where `analysis` is the
normalized `log_analysis` record kept per symbol in `src/globals.js`
(`analysesBySymbol`: thoughtId, symbol, action, confidence, reasoning, ts).
The registry is populated in the `log_analysis` handler and consumed when the
order **reaches the broker** (or is shadow-recorded) — a validation alone does
not consume it, so an order blocked by a later guard can be retried against the
same analysis. Consumption happens even when the fill is unconfirmed
(conservative: the order may be live at the broker, and a retained analysis
could justify a duplicate). A retry therefore requires a fresh `log_analysis`.

`analysis.confidence` deliberately preserves the **raw** LLM-reported value,
captured before the `safeFloat(...) ?? 0` normalization the handler applies
for sizing. Missing or non-numeric confidence must reach JEV un-normalized —
normalizing first would make `JEV_CONFIDENCE_INVALID` unreachable and hide
miscalibrated units. Downstream consumers keep using the normalized value.

# Recording

All evaluations reaching JEV emit the structured console event below.
Normal non-PASS verdicts are journaled through the existing guard-block path
(`logGuardBlock` → [`thoughts`](/system/echidna-tables/thoughts.md) row with
`action=WARN_ONLY` or `BLOCKED`, `concerns='JEV'`). PASS verdicts log to
console only so the table is not flooded with uninformative rows. Shadow-mode
evaluation uses these rows to measure false-positive rates before
enforcement. Internal ERROR journaling follows the cost limit below; use
the complete structured event stream for total error counts.

## Structured audit (2.0.0)

Every invocation that reaches JEV with mode other than `off` emits exactly
one JSON console event with `event=jev_verdict`, including PASS. This replaces
the old plain-text PASS line. The pure `buildJevAuditRecord()` helper performs
no I/O; the caller in `src/llm.js` writes the event. Cloud Run may ingest it
as structured Cloud Logging data; actual ingestion and retention have not
been verified yet (see the stabilization check below).

Fields are `validator_version` (`2.0.0`), `evaluated_at` (UTC ISO timestamp),
`session_id`, `unit_name`, `decision_id`, `thought_id`, `symbol`, `side`,
`mode`, `verdict`, `violation_codes`, `analysis_age_ms`,
`max_analysis_age_ms`, `analysis_age_config_fallback`, `guard_journal`,
`reduces_risk`, and `blocked`, plus Cloud Logging
`severity` and a short `message`. Missing lineage identifiers and unknown
risk reduction are null. `analysis_age_ms` is null for an unparseable
timestamp and equals `evaluation_time - analysis.ts`; this elapsed age,
unlike the epoch timestamp itself, can be negative for a future timestamp. Values down to
-5,000 ms are accepted; a timestamp further ahead is rejected.
No full reasoning, order reason, raw confidence or exception text is put
in this JSON event. `blocked` describes JEV's decision, not the outcome of
later guards or the broker; a shadow BLOCK verdict has `blocked=false`.

The three normal verdicts remain PASS/BLOCK/ESCALATE. An internal exception
uses audit verdict `ERROR`, severity ERROR and
`violation_codes=[JEV_VALIDATOR_ERROR]`; it is not a fourth trading verdict.
It also attempts the existing thoughts journal path: WARN_ONLY in shadow,
BLOCKED for an enforce risk increase, WARN_ONLY for an enforce risk reduction.
Shadow still skips operator notification. A journal exception is logged and
does not change those allow/block decisions or prevent an exit. JEV performs
the broker risk-reduction lookup only when enforce needs an allow/block
decision; shadow ERROR events leave `reduces_risk=null` and add no diagnostic
broker lookup.

### Shadow ERROR journal cost limit

The additional ERROR thoughts journal is limited to **one attempt per
5 minutes per (session, unit) in each process**, only in shadow mode
(decided 2026-12-22).
The first attempt reserves the budget even if the write fails, preventing
an audit outage from generating an error-write loop. A monotonic process
clock controls the interval; an attempt is permitted exactly at 300,000 ms.
All error messages share the same bucket instead of creating unbounded keys.
The in-memory cache holds at most 256 keys; process restart or key eviction
resets that key's budget. This is not an account-wide or billing hard cap.
Enforce ERROR and ordinary BLOCK/ESCALATE journals are not rate limited.

Every ERROR still emits its complete JSON event. `guard_journal` is
`attempt` when the caller attempts the existing guard journal, `suppressed`
when this shadow ERROR budget skips it, and `not_applicable` for PASS.
An attempt does not prove that BigQuery accepted the row. Count ERROR events
for total errors and filter `guard_journal="suppressed"` to count skipped
journal attempts; absence of a thoughts row does not mean no error occurred.

PASS does not add a thoughts row. There is no new BigQuery table, LLM call,
polling job, scheduler or metric deployment. Non-PASS adds one structured
console event alongside the existing guard journal; rare shadow validator
errors now attempt a thoughts row within the above budget. In a local mocked
burst of 100 shadow ERROR evaluations in one window, there are 100 JSON
events and only 1 JEV guard-journal attempt (99 suppressed, a 99% reduction
in these additional attempts compared with the first proposal). This is
not a measurement of total BQ writes or currency savings. Log volume/storage
can still increase even though LLM API usage does not. Actual ingestion,
quotas and billing have not been measured.

For read-only operational verification, filter Cloud Logging on
`jsonPayload.event="jev_verdict"`, then group by mode, unit, verdict and
violation code. Retries are separate evaluations and do not represent unique
orders. Neither missing WARN_ONLY rows (PASS is not in thoughts) nor absent
JEV events (an earlier guard may have rejected the request, or mode may be
off) alone proves that JEV is stopped. Check executions/configuration and
earlier guard logs as well. These queries are follow-up verification; no
live log read or false-positive-rate measurement was performed here.

# Before returning to stable

None of these read-only checks have been run yet. Use the period from
2026-12-20T09:27Z (first 2.0.0 deploy).

1. Cloud Logging, `jsonPayload.event="jev_verdict"`: count by unit, mode,
   verdict and violation code. Every event should show
   `validator_version="2.0.0"` and `mode="shadow"`.
2. `verdict="ERROR"`: count, and how many have `guard_journal="suppressed"`.
3. Codes that the typed checks can newly raise (`JEV_CONFIDENCE_INVALID`,
   `JEV_SCHEMA_QTY`, `JEV_THOUGHT_ACTION_UNSUPPORTED`,
   `JEV_THOUGHT_SYMBOL_MISMATCH`, `JEV_ANALYSIS_BAD_TIMESTAMP`): classify each
   hit as a true detection or a false positive against its unit's
   `log_analysis`.
4. `analysis_age_config_fallback=true`: expected 0, since `deploy.yml` sets no
   `JEV_MAX_ANALYSIS_AGE_MS`.
5. [`thoughts`](/system/echidna-tables/thoughts.md) rows with
   `concerns='JEV'` in the same period: their count should equal non-PASS
   events with `guard_journal="attempt"` (an attempt is not proof of a write).

Then, with the [retrospective review](#jev-200-decisions-2026-12-22) done, Jun adds a
`verified: human:jun` entry, sets `status: stable` and a new `stale_after`.

# Constitution basis

* [CONFIDENCE CALIBRATION](/system/constitution/confidence-calibration.md) —
  LLM-reported confidence is not a calibrated probability;
  `JEV_CONFIDENCE_EXTREME` treats ≥0.99 self-certainty as an anomaly rather
  than a signal (see the measured 0.80–0.89 overconfidence bucket).
* [L1 Data Validation](l1.md) — JEV extends payload validation into
  thought↔order consistency, which L1 cannot see.

# Boundaries

* JEV never calls an LLM, never reads `_lilith_safe/`, and never modifies
  orders — it only accepts, rejects (enforce), or annotates (shadow).
* JEV runs on the LLM `place_order` tool path only. PositionManager
  `AUTO_CLOSE` exits call `executeMoomooOrder` directly and never reach JEV —
  out of scope by design, but it matters for enforce planning (JEV cannot
  block or annotate risk-reducing auto-closes).
* Enabling `JEV_MODE=enforce`, changing the check set, or moving JEV inside
  the order path's blocking sequence requires Jun approval and independent
  review.

# Open items (2026-09-19 shadow-phase review)

Observed while verifying the merged implementation (`magi-core` PR #480,
deployed 2026-09-18 in `JEV_MODE=shadow`; first verdicts expected with the
2026-09-21 session batch). These are known gaps or candidates, not
spec-code violations:

* **Addressed by 2.0.0 (merged 2026-12-20, running in shadow; values decided
  2026-12-22), pending the retrospective review and human verification** —
  shadow validator-error journaling, a 24 h analysis-age setting ceiling,
  future/invalid timestamp rejection, strict confidence/quantity inputs and
  required analysis action/symbol. Existing numeric-string compatibility is
  retained. These are source/test results, not proof of production operation.
* **Resolved 2026-09-21** — First shadow data (45 evaluations across the
  Monday session batch): 36 PASS, 9 non-PASS `WARN_ONLY` rows, 0 validator
  errors, 0 enforce leaks. All 9 violations were exit orders: 4×
  `JEV_THOUGHT_HOLD` (HOLD analysis followed by a SELL — true drift
  detections) and 5× `JEV_THOUGHT_MISSING` (exits with no same-session
  analysis, plus re-orders after a consumed analysis — correct
  anti-reuse). Jun decision: exits are never JEV-blocked → carve-out
  implemented in `magi-core#485`.
* **High** — Integration coverage before 2.0.0: partially addressed —
  `llm-place-order.test.js` now covers the enforce reject, the exit
  carve-out journaling, and lookup fail-closed (`magi-core#485`);
  2.0.0 adds default-shadow nonblocking checks, PASS and SHADOW audit wiring,
  off/earlier-guard exclusion, validator exceptions and journal-failure policy
  tests. Actual runtime logs, false positives and remaining failure paths
  still need evaluation before any `JEV_MODE=enforce` proposal (Phase 2 gate).
* **Partially addressed in 2.0.0** — `analysis_age_ms`,
  `validator_version` and `evaluated_at` are now in the JSON audit event.
  A per-check `checks` map and a position-consistency check remain candidate
  additions awaiting Jun decision. (The risk-reducing input was resolved
  2026-09-21 — handled in the enforce path via live-position
  `isIncreasingExposure`, not as a validator input.)

# Citations

* `magi-core/lib/jev.js` (`validateDecision`, `readJevConfig`).
* `magi-core/lib/jev-journal.js` (bounded shadow ERROR journal attempts).
* `magi-core/src/llm.js` (JEV block in `place_order`; analysis capture in
  `log_analysis`).
* `magi-core/src/globals.js` (`analysesBySymbol` registry).
* `magi-core/lib/__tests__/jev.test.js`.
* `dogmaai/magi-core` Issue #479 (design record).
