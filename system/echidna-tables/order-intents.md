---
type: BigQuery Table
title: order_intents
description: Append-only order-intent journal; magi-core orders are journaled before the broker POST (fail-closed for exposure-increasing orders; a risk-reducing order whose write fails still POSTs and is recovered via the remark key) and reconciled against broker order_history via the intent id embedded in the broker remark.
resource: https://console.cloud.google.com/bigquery?p=screen-share-459802&d=magi_core&t=order_intents&page=table
lilith_safe: false
status: stable
generated: { by: claude/cloud, at: 2026-11-25T03:37:03Z }
verified: [{ by: devin/local, at: 2026-09-13T00:00:00Z }, { by: human:jun, at: 2026-10-06T07:23:42Z }, { by: human:jun, at: 2026-10-20T08:44:00Z }, { by: human:jun, at: 2026-12-21T07:44:00Z }]
stale_after: 2027-06-19T07:44:00Z
tags: [echidna, bigquery, orders, reliability, reconciliation]
dataset: magi_core
table_type: BASE TABLE
---

`order_intents` is the durable order-intent journal introduced by R10 phase 1
(magi-core `lib/order-intents.js`). Orders sent through `executeMoomooOrder()`
are journaled as a `PENDING` event **before** the broker POST, and the
`intent_id` (`i_` + 12 hex chars) rides in the broker remark as
`<unit_name>:<intent_id>` — that remark is the reconciliation key and stays
durable at the broker even when BigQuery is down.

The before-POST guarantee holds for **successful writes and for
exposure-increasing orders**, which fail closed on a journal error. The one
exception: a risk-reducing order whose `PENDING` write fails still POSTs
unjournaled — the intent id is in the broker remark and the failed row sits on
the session retry queue, so it is recovered after dispatch rather than recorded
before it (see [Fail policy](#fail-policy-on-journal-write)). Readers auditing
"every order was pre-journaled" must account for that gap.

The table is **append-only / event-sourced** (same pattern as
[order-approvals](order-approvals.md)): lifecycle transitions are appended as
event rows and the latest event per `intent_id` is the current state. No
UPDATE/DELETE — so inserts never hit the streaming-buffer restriction.

# Events

| event | Meaning |
|---|---|
| `PENDING` | Intent journaled before the broker POST (or retried after it, for risk-reducing orders whose first write failed). If a `CONFIRMED`/`REJECTED`/`UNKNOWN` event never follows, the process died mid-flight. |
| `CONFIRMED` | Broker accepted the order; `broker_order_id` (+ fill fields when present) recorded. A CONFIRMED event with no fill fields is still subject to reconciliation (2026-10-17 follow-up to broker order 335505), and since magi-core#634 a partially-filled CONFIRMED intent stays in the open set until the recorded fill covers `qty`. |
| `REJECTED` | The order was refused and never dispatched. Three writers in `magi-core/lib/moomoo.js` (magi-core `296ef9d`): the broker refused it (HTTP 4xx or `success=false`; `detail` = the broker error); a pre-dispatch check threw (`detail` starts `pre-dispatch check failed: `); or the [L1.5](/system/guards/l1-5.md) in-flight reservation refused it (`detail` starts `L1.5 reservation: `, magi-core#731). The last is a guard outcome, not a broker fault. As of 2026-11-25 every `REJECTED` row in production is a broker refusal (full-table read: 80 rows, the first on 2026-09-14; 0 with either prefix). |
| `UNKNOWN` | Fill state currently unverifiable: the broker response was lost (fetch threw / HTTP 5xx / proxy crash), or a reconcile sweep matched a still-working order, or an accepted order (`broker_order_id` set) was absent from the history window — appended once per transition, not per sweep. The broker may hold the order; resolved by reconciliation, **never** by blind resubmission. |
| `RECONCILED` | Matched against broker `order_history` by remark containment of `intent_id` **or** by `broker_order_id`; fill fields populated. Written only once the broker **order** reaches a terminal status — a still-working partial fill does not close the intent (magi-core#634). |
| `LOST` | No broker order found within 24h for an intent **without** `broker_order_id` — the order never reached the broker. Alerts through the notification module (`lib/telegram.js`, which keeps its Telegram-era name but delivers to Discord only since 2026-11-08 — see [discord-migration](/system/services/discord-migration.md)). |

# Schema

| Column | Type | Description |
|---|---|---|
| intent_id | STRING | Journal key (`i_` + 12 hex); embedded in the broker remark. |
| decision_id | STRING | Corpus identifier (`d_` + 12 hex) minted at decision time — for **every** attempt including `CALL_FAILED`, HOLD and guard-blocked decisions that never become intents; independent of `thought_id`. Anchors the lineage `decision_id → intent_id → broker_order_id → fill_id`. |
| event | STRING | Lifecycle event (see table above). |
| session_id | STRING | Trading session that issued the intent. |
| unit_name | STRING | PLM unit (e.g. `MELCHIOR-1`); also the remark prefix. |
| symbol | STRING | Ticker, MAGI form (e.g. `AAPL`). |
| side | STRING | `BUY` / `SELL`. |
| qty | FLOAT64 | Requested quantity. |
| price_hint | FLOAT64 | Caller-supplied price hint (PENDING event only). |
| broker_order_id | STRING | MooMoo order id (CONFIRMED / RECONCILED). |
| filled_price | FLOAT64 | Broker dealt price when known. |
| filled_qty | FLOAT64 | Broker dealt quantity when known. |
| detail | STRING | Error text / match detail / status notes. |
| created_at | TIMESTAMP | Event write time. |

# decision_id rollout

The `decision_id` column was added by migration
`sql/alter_order_intents_add_decision_id.sql` (magi-core PR #602) and applied
to production `screen-share-459802.magi_core` by Jun on 2026-10-10. Producers
probe the table schema and would omit the field had the column been absent,
so the code path was safe on both sides of the apply; every lifecycle event
now writes `decision_id`. Rows written before the migration landed carry
NULL — expected, not a lineage break.

# Reconciliation contract

* The daily evaluator (`magi-evaluator`) calls `reconcileOpenIntents()` before
  trade evaluation: intents whose latest event is `PENDING`/`UNKNOWN`, or
  `CONFIRMED` whose recorded fill does not yet cover the requested quantity
  (`filled_qty` 0/NULL **or** `filled_qty < qty`, `broker_order_id` set —
  broker accepted but the order is unfilled or only partially filled), and
  are ≥10 min old are matched against `/trade/order_history` by remark
  containment of `intent_id` or by `broker_order_id`. The lookback per
  symbol group is sized to the oldest open intent's age (+2 days, floor 7,
  cap 90 — the bridge limit).
* An intent closes `RECONCILED` only when the broker **order** is terminal —
  `FILLED_ALL`/`FILLED` (normalized) or a no-fill terminal status
  (`CANCELLED_ALL`, `CANCELLED_PART`, `REJECTED`, `EXPIRED`, `FAILED`,
  `DISABLED`, `DELETED`, `INACTIVE`). A still-working order (`SUBMITTED`,
  `PART_FILLED_*`) keeps the intent open; each sweep journals the
  incremental fill delta into
  [order_fills](order-fills.md) so the residual fill continues to be
  tracked (magi-core#634, fixes magi-core#626).
* An open intent that carries `broker_order_id` (CONFIRMED, or an UNKNOWN
  appended by an earlier sweep) and is absent from the order_history window
  gets **one** `UNKNOWN` transition event and is then only counted/logged on
  later sweeps — it is **never** marked `LOST`, since an accepted order the
  broker can no longer report on is unverifiable, not absent (Jun decision
  2026-10-17).
* Intent age — for the lookback sizing and the 24h `LOST` rule — is measured
  from the intent's **first** journaled event (`MIN(created_at)` per
  `intent_id`), not the latest event: every sweep write bumps the latest
  `created_at` and would otherwise push the clock forward.
* A matched broker order that is **filled but has no `trades` row** is an
  ORPHAN FILL — paged via Telegram ALERT for manual journaling. The check
  runs before the terminal/non-terminal branch, so a still-working partial
  fill with no `trades` row alerts immediately; the alert fires **once** —
  the sweep tags `detail` with `[orphan-notified]` so later sweeps and the
  final terminal transition do not re-alert (magi-core#634). A synthetic
  `trades` row is never written automatically: it would lack real
  `thought_id` lineage and would poison evaluation inputs.
* Unmatched intents older than 24h become `LOST` + alert (intents without
  `broker_order_id`).
* A failed `order_history` fetch leaves intents open for the next run — no
  terminal event is written on unverifiable data.

# Fail policy on journal write

* If the `PENDING` write fails, **exposure-increasing orders fail closed**
  (`INTENT_JOURNAL_FAILED`): an unrecordable new exposure must not fire.
* Risk-reducing orders still proceed — the failed row is already on the
  session retry queue, the intent id rides in the broker remark anyway, and
  blocking an exit during a BQ outage is the greater hazard. This mirrors the
  reduce-only degraded mode enforced independently by the
  [magi-moomoo](/system/services/magi-moomoo.md) order gate and by
  magi-core's L0/L1.5/L1.7 layers.

# Notes

* Phase 1 stores intents in BigQuery itself; the remark key is what provides
  durability when BQ is unavailable. A later R10 phase adds a write-side
  outbox on non-BQ storage (GCS/Firestore) so the journal itself does not
  depend on the same datastore as the rest of the pipeline.
* `session_id` is still not consumed by the bridge for idempotency; the
  `intent_id` in the remark serves the dedup/reconciliation role.

## Discord migration pointer (unverified)

Added 2026-11-13 by claude/cloud. This section is **outside this concept's
existing `verified` records and has not been verified by human:jun**; the
verified content above remains the baseline until Jun verifies a replacement.
`LOST` and `ORPHAN FILL` alerts described above as Telegram are delivered to Discord since the 2026-11-12 cutover. See the [migration plan's live status](../services/discord-migration.md#live-status-2026-11-13).
