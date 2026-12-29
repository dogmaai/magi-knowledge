---
type: BigQuery Table
title: trades
description: Primary trade log — entry/exit, PnL, and unit attribution for every order.
resource: https://console.cloud.google.com/bigquery?p=screen-share-459802&d=magi_core&t=trades&page=table
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-28T23:55:00Z }
verified: [{ by: human:jun, at: 2026-06-19T01:02:48Z }, { by: human:jun, at: 2026-10-06T05:36:00Z }, { by: human:jun, at: 2026-10-20T08:44:00Z }]
stale_after: 2027-04-18T08:44:00Z
tags: [echidna, bigquery, trades, core]
dataset: magi_core
table_type: BASE TABLE
---

> Revision note (2026-11-25, claude/cloud — **not human-verified**): the
> `qty` / `price_confirmed` rows and the *Partial fills* section below
> describe magi-core#731 (`133fd97`; read at `63888b2`): `price_confirmed`
> is true only on a **final** fill, and the evaluator replaces a partial
> quantity when it confirms. Still `draft` until Jun re-verifies; the
> retained `verified` entries cover earlier revisions.

`trades` is the system of record for executed orders. The
[`trades_active`](views.md) VIEW filters this table and is what most read paths
(ISABEL stats, LILITH training extracts) query.

# Schema

| Column | Type | Description |
|---|---|---|
| session_id | STRING | FK → [sessions](sessions.md).session_id. |
| timestamp | TIMESTAMP | Order time (UTC). On close-event rows (`AUTO_CLOSE`/`CLOSE`/`ORPHAN_CLOSE`) this is the close-event time. |
| order_id | STRING | Broker order id. |
| symbol | STRING | Ticker. |
| side | STRING | `buy` / `sell`. |
| qty | FLOAT64 | Confirmed filled quantity. Unconfirmed rows (`price_confirmed=FALSE`) may carry `0` **or the filled-so-far quantity of a still-working partial fill** (no price); the submitted quantity lives in `requested_qty`. See [Partial fills](#partial-fills-and-price_confirmed). |
| requested_qty | FLOAT64 | Quantity requested at submission (written on manual/`AUTO_CLOSE` rows). |
| price | FLOAT64 | Fill price. NULL until the fill is confirmed. |
| reason | STRING | Short rationale string (`STOP_LOSS`, `TAKE_PROFIT`, …). |
| trade_mode | STRING | `NORMAL` / `VIX_ONLY` / `SHADOW` / `POSITION_GUARD`. `RECON_BASELINE` marks the synthetic seed rows (`unit_name='RECON_BASELINE'`, no `order_id`/`price`) inserted on 2026-10-03/05 by the since-removed `scripts/quarantine-ghost-ledger.mjs` to reset a recon MISMATCH to broker truth. |
| llm_provider | STRING | Provider key (see [plm-units](/system/plm-units/)). |
| unit_name | STRING | MAGI unit name (e.g. `MELCHIOR-1`). On `AUTO_CLOSE` rows this is the *executing* unit; FIFO-owner attribution is applied by the consumer (see [L1.7 daily-loss](/system/guards/l1-7.md)). |
| result | STRING | See [Result vocabulary](#result-vocabulary) below. |
| exit_price | FLOAT64 | Exit fill price. |
| exit_timestamp | TIMESTAMP | For `WIN`/`LOSE`/`FLAT` the actual last close-event time; for `AUTO_CLOSE`/`CLOSE`/`ORPHAN_CLOSE` the row's own timestamp; for `CANCELLED` the evaluation time. NULL while open/`HOLD`. |
| pnl_amount | FLOAT64 | Realized PnL ($) for `WIN`/`LOSE`/`FLAT`/`AUTO_CLOSE`/`CLOSE`; mark-to-market estimate while `HOLD`. On a deferred confirmed sell (`side='sell'`, `price_confirmed=TRUE`, `result IS NULL`) it is an order-time estimate from the broker `avg_cost`, or NULL when no cost was available, until the evaluator settles the row (magi-core#776, see [Close events](#close-events) rule 7). |
| pnl_percent | FLOAT64 | Realized PnL (%) for `WIN`/`LOSE`/`FLAT`/`AUTO_CLOSE`/`CLOSE`; mark-to-market while `HOLD`. |
| evaluation_date | DATE | Date result was evaluated. |
| prompt_version | STRING | Constitution / prompt version tag. |
| atr_at_execution | FLOAT64 | ATR-14 at entry. |
| market_snapshot | JSON | Market context blob at entry. |
| thought_id | STRING | FK → [thoughts](thoughts.md).thought_id. Also set on `AUTO_CLOSE` rows — the system close journals a `llm_provider='system'` thoughts row and links it here (added 2026-10-11, magi-core#609). |
| signal_price | FLOAT64 | Price when signal fired (pre-slippage). |
| slippage_bps | FLOAT64 | Slippage (basis points). |
| time_to_fill_ms | INT64 | Latency signal→fill. |
| order_attempts | INT64 | Order submission attempts. |
| broker | STRING | Executing broker (e.g. `alpaca`, `moomoo`). |
| price_confirmed | BOOL | `TRUE` = broker-confirmed **final** fill (no more shares can fill). `FALSE` = submitted but not final — unfilled, or a still-working partial fill — pending evaluator reconciliation (`price`/`pnl_*` may be null). `NULL` = legacy row predating the flag. |
| entry_price | FLOAT64 | Canonical entry price. On `AUTO_CLOSE` rows this is the broker position's average entry. |
| warn_only_layers | STRING | Comma-joined ids of opt-in warn-only guards that fired on this order (e.g. `L2`, `L3`, `L3,L2`). `NULL` = none fired / rows predating the column. Exact "would have been blocked" marker for #548 counterfactual measurement — the `WARN_ONLY` thoughts row carries no `thought_id`, so this column is the reliable per-trade link. |
| model_version | STRING | Decision-time served-model identifier for distill-corpus attribution (added 2026-10-10, magi-core#592). `NULL` = unattributable / rows predating the column. |

## Partial fills and `price_confirmed`

(magi-core#729 item 2, #731.) `place_order` sets `price_confirmed = TRUE`
only when the fill is **final** (`isFillFinal`, `magi-core/lib/fill-reconcile.js`):
`FILLED_ALL` / `FILLED`; a terminal no-more-fill status such as
`CANCELLED_PART` or `FAILED` (final at the quantity filled so far); filled
quantity ≥ the requested quantity; or no status reported at all. A
still-working partial fill (`FILLED_PART`, `SUBMITTED`, …) is journaled with
its filled-so-far `qty`, **no price** and `price_confirmed = FALSE`.

Because a confirmed row is never re-reconciled, the evaluator's `MERGE`
into `trades` (`trade-evaluator.mjs`) replaces the stale partial quantity
at the moment it confirms: a non-close row takes the evaluator's `qty` only
while its own is empty (`IFNULL(T.qty, 0) = 0`) or when the update confirms
it (`T.price_confirmed = FALSE AND S.price_confirmed = TRUE`); close rows
(`CLOSE` / `ORPHAN_CLOSE`) keep owning their own `qty`. Until then consumers
must treat an unconfirmed row's `qty` as a lower bound.

Counterfactual aggregation note (`warn_only_layers`, magi-core#548): the
exact measurement window is `timestamp >= TIMESTAMP '2026-10-03 10:40:42
UTC'` — column existence verified 10:35:42Z (Cloud Logging audit: writer
code deployed 10:01:02Z, Jun applied the DDL 10:35:13Z), plus one
`SCHEMA_CACHE_TTL_MS` (5 min, `lib/bigquery.js`). A schema cached just
before the DDL would keep reporting the column as absent and drop the field
until its TTL expired, so the verified instant alone is not a sufficient
cutover. Rows before the cutover are *unmeasured*, not "no hit" — exclude
them from both numerator and denominator instead of counting `NULL` as
no-hit.

Denominator (Jun, 2026-10-04): entry-path rows on units where the measured
layer was warn-only-enabled **at trade time** — i.e. the row's `timestamp`
falls inside that layer's enabled window for the row's `unit_name`.

* Entry path is identified by `thought_id IS NOT NULL AND result IS
  DISTINCT FROM 'AUTO_CLOSE' AND result IS DISTINCT FROM 'CLOSE'
  AND result IS DISTINCT FROM 'ORPHAN_CLOSE'` — the entry writer
  hard-blocks the insert when no `thought_id` is resolvable.
  Close-event rows are excluded by the `result` predicate
  alone: since magi-core#609 the positionMgmt
  writer *does* set `thought_id` (the system close journals its own
  `llm_provider='system'` thoughts row), so `thought_id IS NOT NULL`
  no longer distinguishes entry from close. Rows failing the predicate
  are *unidentifiable* (writer path cannot be determined): excluded
  from the main rate but counted in the reference aggregate, never
  silently dropped.
  A **deferred confirmed sell** (`side = 'sell' AND price_confirmed =
  TRUE AND result IS NULL`, [Close events](#close-events) rule 7) is an
  exit waiting for the evaluator, not an entry: it is excluded from the
  entry path and counted on its own in the reference aggregate
  (`deferred_sell_rows`), not as unidentifiable. Legacy rows with
  `price_confirmed` NULL are unaffected. This holds because the account
  is long-only by enforcement (rule 3); if a margin account is enabled, a
  short-opening sell would also match and a deferred short cover would
  not, so the predicate must be revisited with the short-symmetric FIFO
  (magi-core#760). (Jun's decision 2026-12-28; implemented in magi-core,
  see rule 7.)
* `result = 'CONTAMINATED'` rows are excluded from numerator and
  denominator via a NULL-safe predicate (`result IS DISTINCT FROM
  'CONTAMINATED'` — a bare `!=` comparison would silently drop
  still-open rows where `result IS NULL`); the exclusion count and their
  hit count are reported in a separate reference aggregate.
* Enablement is evaluated per layer at trade time. The current windows —
  L2 and L3 on `TYPHON`, `CASPER`, `PROMETHEUS`, `QWEN`, `BOREAS`
  (initially enabled on `ADAM` too by magi-core#565, deploy success
  2026-10-03T03:45:17Z; ADAM's flags ended with its job's retirement on
  2026-11-16) — are
  fixed in the canonical query and must be edited on any deploy-config
  change; they must not be extended to other units or periods without a
  matching `*_WARN_ONLY` flag change in `deploy.yml`. Per-layer rates use
  each layer's own enabled window as the denominator.

Canonical query: `sql/measure_warn_only_layers.sql` in magi-core. This
note is authoritative; the query file carries a header pointing back here,
and both sides must be updated in the same change — any divergence is a
drift to report, not to resolve silently.

Between warn-only enablement (magi-core#565, deployed 2026-10-03T03:45:17Z)
and the cutover, would-be blocks exist only as `WARN_ONLY` thoughts rows
carrying no `thought_id`; correlating them to trades is a fuzzy
`unit`/`symbol`/date match that mis-assigns on same-day same-symbol
retries, so keep that gap-band estimate a separate, degraded-confidence
aggregate — never merged into the exact counts. A pre-DDL schema-fetch
failure could also make `tableHasColumn()` return `true` and let the
insert's `ignoreUnknownValues` drop the value silently; post-cutover this
cannot occur (the column exists, so a kept field is written), and the only
window where it could is already inside the excluded zone. Optional
consistency check: flag `trades` rows whose session *and* symbol match a
`WARN_ONLY` thought row but `warn_only_layers IS NULL` (matching both keys
avoids false positives on other same-session trades) — detection only;
flagged rows are candidates for manual inspection, never counts or
learning labels (per the [thoughts](thoughts.md) attribution-integrity
contract).

# Result vocabulary

| result | Meaning |
|---|---|
| *(null)* | Open, not yet evaluated. |
| `HOLD` | Position still open (incl. partially closed). `pnl_*` is mark-to-market telemetry, not realized. |
| `WIN` / `LOSE` | Realized outcome — requires the full entry qty to be covered by FIFO-attributed close events after the entry, **and** a realized `pnl_percent` at or beyond the evaluator's ±2% band (`WIN ≥ +2%`, `LOSE ≤ −2%`). |
| `FLAT` | Terminal realized outcome — the entry was fully covered but `ABS(pnl_percent) < 2%`, too small to call a win or loss (magi-core#654; aggregation decision 2026-10-22, magi-knowledge#167). Win rate is `WIN / (WIN + LOSE)` — `FLAT` is excluded from that denominator — but expectancy (`AVG(pnl_percent)`) and realized P&L (`SUM(pnl_amount)`) aggregate over `result IN ('WIN','LOSE','FLAT')`. Terminal like `WIN`/`LOSE`: it never re-enters evaluation, and in FIFO replay it claims closes only up to its own `exit_timestamp`. |
| `AUTO_CLOSE` | A close *event* row (the exit leg written by positionMgmt for a guard-triggered close), not an entry. Its `pnl_amount`/`pnl_percent` are realized at the row's `timestamp`. |
| `CLOSE` | A close *event* row written for a unit-initiated discretionary sell — the unit chose to exit, distinct from a guard-triggered `AUTO_CLOSE`. Kept as a separate value so the guard-intervention rate stays measurable. `pnl_*` is realized at the row's `timestamp` (sum of the FIFO allocations it settles). See [Close events](#close-events). |
| `ORPHAN_CLOSE` | A confirmed `side='sell'` row with **no** open buy qty to settle (e.g. the position predates trade logging, or the entry rows are missing). Terminal, not mark-to-market; flags a lineage gap for manual review. |
| `CANCELLED` | Order terminally failed with no fill (broker no-fill status). |
| `CONTAMINATED` | Quarantined fabricated fill — broker history proved the order never filled. Original row preserved in `magi_core.trades_quarantine`. Consumers must exclude it; positive-match filters (`result IN ('WIN','LOSE')` etc.) do so automatically. |
| `BASELINE_SETTLED` | Terminal `RECON_BASELINE` seed row whose shares were sold by later broker-confirmed sells. The evaluator can never settle these rows (no `order_id`/`price`, so no FIFO basis and no MERGE key), so they are settled manually; `exit_timestamp` is the sell that completed the liquidation, `pnl_*` stays NULL (no basis — not P&L). Excluded from the evaluator queue and FIFO allocation. First applied 2026-10-27 (AMAT 35, WMT 167; Jun-approved ledger fix, backup in `magi_core.trades_recon_fix_backup_20261027`). |

## Close events

> *Verified by Jun 2026-10-20 — magi-knowledge#159 merged 2026-10-19.*

A **close event** is any row whose fill reduces an open long position. Two
kinds exist and both drive FIFO settlement:

* `AUTO_CLOSE` — written by positionMgmt when a guard (stop-loss,
  take-profit, daily-loss, …) forces an exit.
* `CLOSE` / `ORPHAN_CLOSE` — a confirmed unit-initiated `side='sell'` row.
  The unit decided to exit; the evaluator settles its qty against open
  entries exactly like a guard close.

Rules (added 2026-10-19, magi-core#625):

1. Only broker-verified sells act as close events. `price_confirmed =
   TRUE` is the normal proof; for **legacy rows where the column is NULL**
   (predates the flag), a sell still qualifies when its fill is
   broker-verifiable — `price`/`qty` present and matched against broker
   order history, the same proof bar as `order_fills` reconciliation.
   Legacy sells that cannot be broker-verified stay pending for manual
   review rather than being silently settled or kept forever. An
   unconfirmed sell must never settle entries on an assumed price/qty.
2. FIFO allocation is account-level per symbol — a sell may settle entries
   attributed to a different unit. Owner attribution for reporting is
   resolved by the consumer (same convention as `AUTO_CLOSE` / L1.7).
3. The sell row itself becomes terminal (`CLOSE`) once allocated — it is
   not an open position and must not be mark-to-market. The account is
   long-only *by enforcement* — two guards compose to guarantee it:
   [L0.5](/system/guards/l0-5.md) (`ACCOUNT_TYPE=cash`) blocks a SELL on a
   symbol with no held long, and [L1.6](/system/guards/l1-6.md) clamps an
   exit SELL's quantity to the broker's `can_sell_qty`, so a sell can
   neither open a short nor oversell into one (decision magi-core#629;
   a broker-confirmed sell with no coverage is `ORPHAN_CLOSE` — a
   terminal anomaly flag, per the vocabulary above — never a short).
4. Overhang: sell qty exceeding the symbol's total open buy qty settles
   what it can; the unallocated remainder is an anomaly. A sell with zero
   coverage becomes `ORPHAN_CLOSE`; a partially covered sell is `CLOSE`
   and the uncovered remainder is logged/queriable as an anomaly — never
   treated as a new short position.
5. Invariant: every filled sell reaches a terminal result. Perpetual
   mark-to-market of a broker position that no longer exists is a data
   bug, not a design choice (realized +$2,674.80 PLTR exit on 2026-10-13
   stayed `HOLD` under the old reading — that is the incident this rule
   fixes). The same invariant applies on the entry side: a fully covered
   entry inside the ±2% WIN/LOSE band resolves as `FLAT`, never
   perpetual `HOLD` (magi-core#654 — PLTR 45 @ −0.97% would otherwise
   mark-to-market forever on a closed position).
5a. Short round-trips (margin only — see [L0.5](/system/guards/l0-5.md)).
   The cash account never shorts, but the short path is retained for a
   future margin account. The covering **buy** of a short is that
   round-trip's close leg and is journaled `CLOSE` (buy side) with the
   short P&L; it must not be left `HOLD` as a long entry. Only instance to
   date: NKE 2026-10-07 (sell 332723 opened an 840-share short while the
   code default was `margin`; cover 332758 set to `CLOSE` with +$0.84 in
   the 2026-10-27 ledger fix). Sell 332723 still carries the `CLOSE`
   classification the evaluator gave it (it was the opening leg) — a
   known historical misclassification, left untouched because both legs
   are terminal and net to zero.
6. Downstream consumers that read realized P&L must source **close-event
   rows** (`AUTO_CLOSE` + `CLOSE`), not `AUTO_CLOSE` alone — otherwise
   discretionary exits escape daily-loss accounting ([L1.7](
   /system/guards/l1-7.md)). `ORPHAN_CLOSE` rows carry no attributable
   basis and are review items, not P&L. The same applies to the warn-only
   counterfactual query (`sql/measure_warn_only_layers.sql` in magi-core —
   the entry-path exclusion above must be applied there in the same
   implementation change; divergence is a drift to report).
7. Deferred confirmed sells (magi-core#759 + #776 — #776 merged
   2026-12-28 as `e60e4fb` and deployed; read at `0d77102`; not
   human-verified). A confirmed
   sell whose FIFO coverage is zero or cannot be looked up at order time
   stays `result IS NULL` for the evaluator instead of becoming `CLOSE` /
   `ORPHAN_CLOSE`. Under #776 the row carries an order-time estimate
   (`entry_price` = broker `avg_cost`, `exit_price`, `pnl_amount`,
   `pnl_percent`), or `pnl_amount = NULL` when no cost was available, and
   [L1.7](/system/guards/l1-7.md) counts it on its ET day (an unpriced one
   trips the owning unit by default). When the evaluator settles the row
   it overwrites these columns in place (`CLOSE` → FIFO realized P&L,
   `ORPHAN_CLOSE` → `pnl_amount` NULL), so the estimate is never added on
   top of the realized figure. Readers other than L1.7 that need realized
   P&L only (for example `sql/p0_scorecard.sql`) keep reading close-event
   rows and do not use the estimate.
   **Warn-only measurement (Jun's decision 2026-12-28 23:44 UTC; not
   human-verified):** `sql/measure_warn_only_layers.sql` used to identify
   the entry path by `result` alone, so a deferred confirmed sell counted
   as entry-path until the evaluator settled it (#776 reported this and
   left the SQL unchanged). The entry-path definition above now excludes
   it; the matching SQL change is
   [magi-core#780](https://github.com/dogmaai/magi-core/pull/780)
   (Draft).

# Related tables

* `magi_core.trades_quarantine` — full snapshot of every row marked `CONTAMINATED`, plus `quarantine_reason` / `quarantine_source` / `quarantined_at`.
* `magi_core.trades_recon_fix_backup_20261028` — pre-fix snapshot (plus `backed_up_at`) of the two unconfirmed rows back-filled on 2026-10-28 (AMAT 348816, CVX 348837; orphan CVX 348838 was inserted, so it has no backup row). One-off rollback source; no reader or writer in code.
* `magi_core.trades_recon_fix_backup_20261027` — pre-fix snapshot (plus `backed_up_at`) of the four rows changed by the 2026-10-27 L1.6.RECON ledger fix (AMAT/WMT `RECON_BASELINE` → `BASELINE_SETTLED`, WMT AUTO_CLOSE 334659 `exit_timestamp` stamped, NKE 332758 → `CLOSE`). One-off rollback source; no reader or writer in code.
* `magi_core.trades_price_corrections` — original values of rows whose `price`/`qty`/`pnl_*` were backfilled with the broker `dealt_avg_price`/`dealt_qty`, plus `corrected_price` / `corrected_qty` / `backed_up_at`.

# Joins

* `session_id` → [sessions](sessions.md).session_id
* `thought_id` → [thoughts](thoughts.md).thought_id — subject to the
  attribution-integrity contract in [thoughts](thoughts.md) (`symbol`,
  `llm_provider`, `session_id`, `trade_mode` must agree; inconsistent pairs
  are excluded and counted, not silently adopted).
* `llm_provider` / `unit_name` → [plm-units](/system/plm-units/)

# Examples

30-day win-rate per symbol/side for one unit (the shape ISABEL stats build on —
note this is cross-unit-capable and therefore **system-only**):

```sql
SELECT symbol, side,
       COUNTIF(result='WIN')  AS wins,
       COUNTIF(result='LOSE') AS loses,
       SAFE_DIVIDE(COUNTIF(result='WIN'), COUNTIF(result IN ('WIN','LOSE'))) * 100 AS win_rate_pct
FROM `screen-share-459802.magi_core.trades_active`
WHERE unit_name = @unit
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY symbol, side
HAVING COUNTIF(result IN ('WIN','LOSE')) > 0
ORDER BY win_rate_pct DESC;
```

# Citations

* Writer: `validateTradeRow()` / `safeInsert('trades', ...)` in `magi-core/lib/bigquery.js`.
* Consumer (LILITH training, retired): `trades_active` was read by `lilith-training/scripts/extract_hallucination_negatives.py` (pipeline retired 2026-09; repo and jobs deleted 2026-10-07).
