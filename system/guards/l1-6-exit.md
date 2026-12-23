---
type: Guard Layer
title: L1.6.EXIT Exit Order Gating (proposal)
description: Proposed rules for MAGI's automatic exits — no exit order outside the US regular session (re-checked before the POST), release of MAGI's own stale exit SELL (off by default), a per-symbol exit lease, and the SIMULATE marketable-limit SELL.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-23T05:15:00Z }
stale_after: 2027-06-14T10:00:00Z
tags: [guard, l1.6, exit, market-hours, stop-loss, moomoo, position-guard]
layer: L1.6.EXIT
on_fail: defer the exit (position_guard_evals outcome DEFERRED)
---

# Status

Proposal only — not human-verified. Nothing here changes the stable
[L1.6](l1-6.md) or [position_guard_evals](../echidna-tables/position-guard-evals.md)
concepts until Jun verifies it. The −5 % stop-loss floor of
[POSITION MANAGEMENT](/system/constitution/position-management.md) is
unchanged; these rules only decide *when* and *how* the exit order is sent.

Implementations: magi-core#753 / #754 (market hours, stale exit locks,
exit lease; merged 2026-12-20), magi-moomoo#104 (cancel route),
magi-moomoo#105 (SIMULATE marketable SELL), and magi-core#770 (stale exit
cancel / re-send off by default, pre-POST market-hours re-check). The
follow-up magi-core#768 was not merged after three independent
REQUEST_CHANGES reviews (Jun, 2026-12-22: narrow the scope).

# Why

On 2026-12-04 and 12-07 the `magi-position-guard` job's 09:00 ET run
(30 minutes before the open) sent STOP_LOSS SELLs for AMAT and AMD
(broker orders 373784 / 373785, 374553 / 374554). The SIMULATE bridge
turned each MARKET order into a LIMIT at the snapshot `last_price`,
3–6 % above the evaluation price; none filled, each kept
`can_sell_qty=0`, and every later run only recorded `DEFERRED` /
`can_sell_qty_0` until the day orders were `CANCELLED_ALL`. The positions
were sold on 12-08 at about −8 % and −10 % instead of −5 %.

# Rules

1. **Regular session only.** `checkAndClosePositions` sends no exit
   order outside 09:30–16:00 ET, on weekends and NYSE holidays, or after
   the 13:00 ET early close. The evaluation row is still written with
   `outcome='DEFERRED'`, `skip_reason='market_closed'`; the next
   in-session run retries. The session is checked again immediately
   before the broker POST (normal exit and retry); a close in between
   defers the exit the same way and closes the new intent `REJECTED`
   without a POST.
2. **Stale exit lock release — off by default** (standalone guard,
   `trade_mode='POSITION_GUARD'`, regular session only). It runs only
   when `STALE_EXIT_CANCEL_ENABLED=true` **and** the symbol's exit lease
   (rule 3) is `acquired`; otherwise a locked exit stays `DEFERRED` /
   `can_sell_qty_0` as before. Independent reviews of the enabled path
   (magi-core#753 / #768) left open: concurrent processes can both send a
   SELL after one cancel (no reservation of the remaining quantity), the
   cancel `UNKNOWN` can be appended once per attempt, and a session close
   during cancel confirmation. These must be fixed and re-reviewed before
   it is enabled. When enabled and every
   share is locked (`can_sell_qty=0`) by working SELLs that all carry a
   MAGI intent remark (`<unit>:<intent_id>`) and have each been working
   for at least `STALE_EXIT_ORDER_MIN` (default **10**) minutes of
   regular-session time:
   - an `UNKNOWN` event is appended to the order's
     [order_intents](../echidna-tables/order-intents.md) row before the
     cancel request, so the [L1.6.RECON](l1-6-recon.md) intent
     reconciliation keeps owning it;
   - the exit is re-sent only when the broker reports each cancelled
     order terminal with nothing filled and a fresh position read shows
     sellable shares;
   - a lost or ambiguous cancel response, an unreadable status, a
     still-working order (including `CANCELLING_*`), or a full or partial
     fill (`FILLED_ALL`, `CANCELLED_PART`) never leads to a re-send in
     that run;
   - no cancel while the L0 kill switch is engaged or its state cannot
     be read;
   - PLM sessions (`trade_mode='NORMAL'`) never cancel;
   - magi-moomoo accepts `POST /trade/cancel_order` only from the
     trusted pipeline service account.
3. **Per-symbol exit lease.** One MAGI exit per symbol and broker
   account at a time across processes: the guard holds the lease from
   the decision through cancel → confirm → re-send, and a PLM SELL holds
   it around its dispatch. Firestore transaction on
   `exit-leases/moomoo-<bridge trd_env>-<bridge acc_id>__<SYMBOL>`
   (the default key is built from the bridge's `account_info`, because
   caller-side `TRD_ENV` is configuration, not broker identity;
   `EXIT_LEASE_ACCOUNT_KEY` is an explicit override), 2-minute TTL (a crashed
   holder's lease expires), released by token so a stale holder never
   frees a newer one. Enabled only with `EXIT_LEASE_BACKEND=firestore`.
   - held by another process → guard: `DEFERRED` /
     `exit_lease_held`; PLM SELL: not sent (`blocked_by=exit_lease`);
   - store unreachable → the exit still goes out (the stop floor must not
     depend on Firestore) but no stale cancel / re-send. In this degraded
    mode there is no cross-process exclusion: the remaining protection is
    the broker's `can_sell_qty` accounting plus the L1.6 clamp, so racing
    exits can still both be sent. That fail-open choice is deliberate —
    Firestore must never be able to block the stop floor — but it is not
    mutual exclusion;
   - lease not acquired (disabled, unreachable or held) → no stale
     cancel / re-send on any account, SIMULATE included.
4. **SIMULATE marketable SELL.** In `TRD_ENV=SIMULATE` the bridge sends a
   MARKET SELL as a LIMIT at the bid less `SIM_SELL_LIMIT_BUFFER_PCT`
   (default 0.5 %, clamped to 0–5 %), rounded down to the cent; falls
   back to `last_price`, then the caller's price. BUY still limits at
   `last_price`; REAL MARKET orders are unchanged.

# position_guard_evals values (proposed)

| skip_reason | outcome | Meaning |
|---|---|---|
| `market_closed` | `DEFERRED` | Threshold hit outside the regular session; no order |
| `stale_exit_cancel_unconfirmed` | `DEFERRED` | Cancel sent, terminal status not confirmed; nothing re-sent |
| `locking_order_filled` | `DEFERRED` | The locking order filled fully or partly; nothing re-sent this run |
| `exit_lease_held` | `DEFERRED` | Another process holds the symbol's exit lease |
| `replaced_stale_exit:<ids>` | set by the re-sent order | Locking order(s) confirmed terminal; exit re-sent |

# Open items for Jun

* Verify or reject each rule above (all are OKF-undefined policy choices).
* Production override: `STALE_EXIT_ORDER_MIN=100000` was set by hand on
  the `magi-position-guard` job on 2026-12-21 (Jun) as a stopgap. The
  2026-12-23 deploy of magi-core#770 dropped it, because `deploy.yml` sets
  the job's env with `--set-env-vars`; with #770 it is no longer needed.
  The live Cloud Run setting was not read.
* Provisioning: the lease needs `EXIT_LEASE_BACKEND=firestore` on the
  guard job and PLM jobs; the default database is `arc-sig-experiment`
  in `screen-share-459802` (the L1.5 reservation store's). Not deployed.
* The low-level OpenD reason for the 2026-12 `CANCELLED_ALL` was not
  retrieved; day-order expiry is inferred from the 20:01 ET timestamps.
* Not tested against a live OpenD / paper account; unit tests mock the
  broker.
