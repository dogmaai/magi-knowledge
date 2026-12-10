---
type: BigQuery Table
title: position_guard_evals
description: Per-position evaluation ledger — one row per broker-listed position per checkAndClosePositions run, so a position missing from the broker list provably leaves no trace.
resource: https://console.cloud.google.com/bigquery?p=screen-share-459802&d=magi_core&t=position_guard_evals&page=table
lilith_safe: false
status: draft
generated: { by: devin/cloud, at: 2026-12-10T10:00:00Z }
verified: [{ by: human:jun, at: 2026-10-06T07:23:42Z }]
stale_after: 2027-04-04T07:23:42Z
tags: [echidna, bigquery, position-guard, observability, audit]
dataset: magi_core
table_type: BASE TABLE
---

`position_guard_evals` records every position the exit-enforcement path
evaluated — including positions where no threshold was hit (`outcome='NONE'`)
and deferred closes (`outcome='DEFERRED'`). Written by
`checkAndClosePositions()` in `magi-core/src/positionMgmt.js`, which runs both
inside the `magi-position-guard` Cloud Run job (15-minute cadence,
`trade_mode='POSITION_GUARD'`) and inside PLM sessions (`trade_mode='NORMAL'`).

Introduced by dogmaai/magi-knowledge#99 (R1). The table is created
out-of-band via `magi-core/sql/create_position_guard_evals.sql` and exists
in `magi_core` (schema verified via `bq show` 2026-10-06); if the table is
ever missing the writer degrades to Cloud-Logging-only (no insert
attempted).

# Purpose

Before this ledger, only close decisions and deferrals were logged — a
position absent from `position_list_query` was completely invisible, which is
the failure mode suspected behind the 2026-09 short-position losses that blew
past the short stop (default -3.5% of entry — see
[position-management](../constitution/position-management.md), mutable;
see magi-knowledge#99, P-1). Diffing this table
against open entries in [trades](trades.md) exposes positions the guard never
evaluated.

# Schema

| Column | Type | Description |
|---|---|---|
| id | STRING | Row UUID (`NOT NULL`). |
| timestamp | TIMESTAMP | Evaluation time (UTC). |
| session_id | STRING | Guard/session UUID for this run. |
| symbol | STRING | Broker-listed position symbol. |
| side | STRING | `long` / `short` (from signed qty). |
| qty | FLOAT64 | Position size. |
| can_sell_qty | FLOAT64 | Currently sellable qty (0 = locked by pending order). |
| avg_cost | FLOAT64 | Broker average cost basis. |
| current_price | FLOAT64 | Broker-reported current price at evaluation. |
| effective_pnl_pct | FLOAT64 | Side-adjusted P&L % used for the decision. |
| applied_stop_pct | FLOAT64 | Stop threshold actually applied at evaluation time. Configurable, not fixed: long = `STOP_LOSS_PCT` env (default -5%); short = `STOP_LOSS_PCT * SHORT_SL_TIGHTEN` env (default 0.7 → -3.5%) via `getShortStopLossThreshold()` in `magi-core/lib/short-sl-guard.js`. Values outside these defaults may appear when env overrides are set. Verified against magi-core `b890c73` (`src/positionMgmt.js`). |
| prior_tp_taken | BOOL | Whether a first TAKE_PROFIT scale-out already fired for this entry. |
| close_reason | STRING | `STOP_LOSS` / `TAKE_PROFIT` / `TAKE_PROFIT_HIGH` / `BREAKEVEN_STOP` / NULL. |
| outcome | STRING | `NONE` / `DEFERRED` / `ORDER_FILLED` / `ORDER_PENDING_FILL` / `ORDER_FAILED` / `ERROR`. |
| skip_reason | STRING | e.g. `can_sell_qty_0`, `close_qty_lt_1`, or an error message (truncated). Proposed with magi-core PR (see *Exit gating* below): `market_closed`, `stale_exit_cancel_unconfirmed`, `locking_order_filled` (all with `outcome='DEFERRED'`), and `replaced_stale_exit:<order ids>` on a row whose order outcome is set normally. |
| order_id | STRING | Close order id when submitted. |
| fill_confirmed | BOOL | Whether the close fill was broker-confirmed in the same run. |
| trade_mode | STRING | `POSITION_GUARD` / `NORMAL` / etc. — which caller evaluated. |
| unit_name | STRING | MAGI unit running the session (NULL-ish for the standalone guard). |
| llm_provider | STRING | Provider key of the caller. |
| broker | STRING | `moomoo`. |

# Exit gating and stale exit locks (proposed — not human-verified)

Proposed by the magi-core change that fixes the 2026-12-04 / 12-07
pre-market stop-loss orders (AMAT 373784 / AMD 373785, AMAT 374553 /
AMD 374554, all sent by the `magi-position-guard` job's 09:00 ET run and
left unfilled until `CANCELLED_ALL`):

* `market_closed` — a threshold was hit outside the US regular session
  (pre-market, after-hours, weekend, NYSE holiday, or after the 13:00 ET
  early close). The row is written, no order is sent; the next
  in-session run retries.
* `stale_exit_cancel_unconfirmed` — the standalone guard asked the broker
  to cancel its own exit SELL that locked every share
  (`can_sell_qty=0`), but could not confirm a terminal status; nothing
  was re-sent.
* `locking_order_filled` — the locking exit order filled before the
  cancel took effect; the position is gone and nothing was re-sent.
* `replaced_stale_exit:<ids>` — the locking order(s) were confirmed
  terminal, sellable shares were re-read, and the exit was re-sent; the
  row's `outcome` / `order_id` describe the replacement order.

See [L1.6](../guards/l1-6.md) for the release rule.

# Intended consumers

* R2 reconciliation (magi-core#527): open-entry symbols in
  [trades](trades.md) vs positions appearing here → alert on missing.
* SL-execution latency analysis: `effective_pnl_pct` crossing below
  `applied_stop_pct` vs first `outcome` transition.

# Citations

* Writer: `persistPositionEvals()` in `magi-core/src/positionMgmt.js`.
* DDL: `magi-core/sql/create_position_guard_evals.sql`.
* Origin analysis: magi-knowledge issue #99 (P-1: stop-loss execution gap).
