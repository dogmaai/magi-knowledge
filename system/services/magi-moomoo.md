---
type: Service
title: magi-moomoo
description: MooMoo broker integration — account, positions, orders, market snapshots, history bars (/bars), and what PLM units see from it.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-29T12:10:00Z }
verified: [{ by: human:jun, at: 2026-06-19T01:02:48Z }, { by: devin/cli, at: 2026-09-16T07:25:00Z }, { by: human:jun, at: 2026-10-06T05:36:00Z }]
stale_after: 2027-04-04T05:36:00Z
tags: [service, moomoo, broker, market-data, bars]
repo: dogmaai/magi-moomoo
---

# Overview

Wraps the MooMoo broker so magi-core can fetch account equity, positions, and
batch market snapshots, and execute/close orders. Consumed in magi-core via
`lib/moomoo.js` (`getMoomooPositions`, `executeMoomooOrder`, `getMoomooSnapshot`,
`getMoomooMarketData`).

# Order gate (`POST /trade/place_order`)

magi-moomoo is not a thin proxy: every order from every caller passes a
server-side gate (`lib/order-gate.mjs`) before being forwarded to the bridge.

1. **Parameter validation** — `side` ∈ {`buy`,`sell`}, `qty` positive integer ≤ 1000.
2. **L0 kill switch (3 states)** — confirmed `HALTED` rejects **all**
   orders, including reducing ones (the halt check runs before reduction
   detection); `RUNNING` is the normal path; a read failure degrades to
   `UNKNOWN` (reduce-only). A confirmed `HALTED` is latched across
   subsequent read failures so a halted state cannot silently clear.
3. **Reduction detection** — an order counts as risk-reducing only if it
   is counter-direction to the current position (selling a long or buying
   to cover a short) *and* moves it toward zero without crossing it
   (`qty ≤ |position|`). Reducing orders pass the gate in `RUNNING` and
   `UNKNOWN` states — but not in `HALTED`. A positions-lookup failure
   treats the order as non-reducing (fail-closed).
4. **Non-reducing orders require authorization** — either a verified
   trusted-caller identity or a single-use token from
   `magi_core.order_approvals` (60s TTL, bound to symbol/side/qty; `ISSUED` /
   `USED` rows are append-only). In `UNKNOWN` state even a valid token is
   rejected.

   Trusted-caller verification is OIDC subject verification, not a body
   label. The caller's Google-signed ID token arrives via
   `Authorization` (direct calls) or `X-Serverless-Authorization`
   (forwarded by Cloud Run's IAM proxy). **Cloud Run strips the token
   signature before forwarding**, so a platform-forwarded token cannot be
   re-verified in-app; for that path the gate validates the claims —
   `iss` is `accounts.google.com`, `aud` equals this service's URL (from
   `service_endpoints` or `GATE_OIDC_AUDIENCE`), `exp` is unexpired, and
   `email_verified` is true — relying on Cloud Run IAM having already
   authenticated the signature (clients cannot inject this header).
   `Authorization`-header tokens still carry a signature and are fully
   re-verified in-app (`OAuth2Client.verifyIdToken`) plus the same claim
   checks. In both paths the `email` claim must match
   `GATE_TRUSTED_CALLER_EMAILS` — the dedicated service account the
   order-placing magi-core jobs run as.

   The request-body `source` field is observational only and cannot
   confer trust once the allowlist is set. The legacy
   `source='magi-core'` label is disabled by default: it is honoured only
   when `GATE_TRUSTED_CALLER_EMAILS` is unset AND the explicit opt-in
   `GATE_ALLOW_LEGACY_SOURCE=true` is set — **spoofable: any caller with
   invoke access can bypass the approval requirement**, so this is a
   transition mode only, not a safe steady state. The deploy workflow
   refuses to deploy when the allowlist is unset and legacy mode is not
   explicitly enabled, so a REAL-capable deployment cannot silently fall
   back to body-label trust. A warning is logged on startup and once per
   process on first legacy use.

   Token consumption is atomic: inside one BigQuery multi-statement
   transaction the gate runs a conditional `UPDATE` that stamps a unique
   per-request `claim:<uuid>` onto the token's `ISSUED` row (`order_id`
   column, only while `NULL` and no `USED` row exists), then appends the
   `USED` audit event. BigQuery serializes concurrent transactions that
   modify the same row, so only one claimant commits; the loser aborts,
   retries, sees the row already claimed, and its claim read-back fails —
   a token cannot be spent twice. Note: pure append-only consumption is
   NOT safe under BigQuery snapshot isolation (concurrent appends do not
   conflict), which is why the claim rides on an `UPDATE` — the `ISSUED`
   row is mutated exactly once at consumption; `USED` rows remain
   append-only.
5. `approval_token` and `source` are consumed by the gate and never forwarded
   to the bridge.
6. `POST /trade/place_order` is never retried — a failed non-idempotent order
   must not be submitted twice.

Manual AKA-1 orders (magi-moni, `source='magi-moni'`; Discord confirmation button since 2026-11-12, formerly Telegram) obtain tokens by
writing an `ISSUED` row after a confirmed user approval; the model cannot
self-authorize.

**Trust model of `source`**: it is a request-body label, *not*
cryptographically verified. It confers authorization only under the
explicit `GATE_ALLOW_LEGACY_SOURCE=true` opt-in described above; with the
allowlist configured it is observational metadata. Any caller able to
reach the endpoint and craft the body could otherwise spoof `magi-core`
and bypass the token requirement — the stronger boundary is the OIDC
trusted-caller check in step 4.

# Used by

* [L1.5](/system/guards/l1-5.md) position-sizing (live equity/positions).
* [positionMgmt](/system/services/magi-core.md) order execution and exits.
* [Surge detector](/system/services/magi-core.md#surge-detector) batch snapshots of the cash-equity universe.
* HERMES `getMoomooMarketData` real-time block.

# Market data seen by PLM units

Recorded by claude/cloud from magi-core `4605ae4` and magi-moomoo `52269c8`
(merge of magi-moomoo#102); checked against BigQuery on 2026-11-21. Not
human-verified.

Every PLM session (shared `magi-core/src/session.js`) receives MooMoo data in
two ways:

| Path | Source | What the unit gets |
|---|---|---|
| `[HERMES:MOOMOO]` block in the system prompt (`src/hermes.js` `getMoomooMarketData()`, inside `[HERMES INTELLIGENCE]`, prompt section priority 3) | `getMoomooSnapshot()` → `/trade/snapshot` | Per symbol of the HERMES collection universe (manual + daily focus symbols; `SPY`/`QQQ` filtered out): last price, % change vs previous close, relative strength vs the cash-equity average ("vs市場", 強/並/弱 at ±0.5 pp), position in the day's range (高値圏 ≥ 80%, 安値圏 ≤ 20%), volume, spread (`⚠️薄板` at spread ≥ 0.1% of price). Omitted silently when the bridge is unreachable. Rows are also written to [moomoo_snapshots](/system/echidna-tables/moomoo-snapshots.md). |
| Tools (`src/llm.js`, `lib/toolHandlers.js`) | `get_price` → `/trade/quote` (returns only `ask ‖ last ‖ bid`); `get_price_history` → `/trade/bars` (20 daily bars → SMA5/20, RSI14, ATR14, 1d/5d/20d change); `get_account` / `get_positions` | Return `BROKER_OFFLINE` when MooMoo is unavailable. |

Notes:

* Symbols outside the HERMES universe have no snapshot in the prompt; for
  those the unit only has `get_price` (price only) and `get_price_history`.
* The Ollama unit ([BOREAS](/system/plm-units/boreas.md)) runs with a 60,000-char
  prompt budget; `[HERMES INTELLIGENCE]` is optional and is dropped/truncated
  only after the lower-priority briefing, findings, symbol-VIX and ISABEL
  sections.
* Live check 2026-11-21 (BigQuery MCP, read-only; see *Evidence queries*):
  all 189 non-SHADOW sessions of the previous 7 days (QWEN 99, BOREAS 56,
  TYPHON 17, PROMETHEUS 11, CASPER 4, ADAM 2) had a `moomoo_snapshots` batch
  within 15 minutes before their first thought. Units quote the block in
  `thoughts.reasoning` (e.g. QWEN/XOM 2026-11-16 "8% position (lowest of
  day), -1.19% vs market"; QWEN/WMT 2026-11-18 "thin spread"). A keyword
  match over the same 7 days found such cues in 66 of 253 QWEN `HOLD` rows
  and 2 of 54 PROMETHEUS `HOLD` rows — a heuristic, not a measure of use.
  The snapshot-before-thought check shows the data was fetched; that it
  reached the prompt is inferred from the code path (the batch is written
  only after the prompt block is built).

# History bars (`GET /bars`, proxied as `/trade/bars`)

Returns the **newest** `limit` K-lines (default 21, max 1000; `timeframe`
`1Day` default, `1Min`/`5Min`/`15Min`/`60Min`), oldest → newest, so the last
bar is the latest one. Implementation (`bridge/moomoo_bridge.py`):

* OpenD `request_history_kline` pages **oldest-first** from `start`; the
  bridge walks every page (1,000 rows per page, at most 50 pages) and keeps the
  tail.
* Lookback: `_bars_window_days()` — at least 60 calendar days for daily bars
  (5 for intraday), growing with `limit` at 7/5 calendar days per trading day
  plus a margin. If the window yields fewer than `limit` bars (holidays), the
  lookback is doubled and re-fetched, up to 3 windows; a symbol with less
  history returns what exists. `limit ≤ 0` returns no bars.

**Fixed defect (magi-moomoo#102, merged 2026-11-21).** Before the fix the
bridge passed `max_count=limit` over a fixed 60-day window, so it returned the
**oldest** `limit` bars of the window — roughly one month stale for the
20/21-bar callers and about two months stale for `limit=2`. Every
`getMomooBars()` consumer (sic — that is the function's actual name in
`magi-core/lib/moomoo.js`) was affected until the fixed bridge is deployed on
TIALA: `get_price_history` indicators in PLM prompts, sVIX (`src/isabel.js`,
also injected as the symbol-VIX prompt section), `trades.market_snapshot`
(`lib/feedback.js`), `trades.atr_at_execution` (`lib/atr.js`, recorded after
the order — not a guard input) and `magi-simulator.js`. Historical rows written
before the deployment keep the stale values. Evidence: LLY snapshot 1,402–1,432
on 2026-11-17 while QWEN received `latest_close $1250.09`; on 2026-11-20 QWEN
received `SMA5=1223, SMA20=1181` with the price near 1,350 (2026-11-20
snapshot range 1,345.71–1,366.79). The QWEN figures are quoted from
`thoughts.reasoning` (QWEN `HOLD` LLY, 2026-11-17 14:58Z and 2026-11-20
17:56Z), not from a stored bars table — the bridge does not persist bars.

## Production deployment and the affected period (2026-12-29)

**Recorded by claude/cloud — not human-verified.** The fix above was not in
production until **2026-12-29 11:46:44 UTC** (20:46:44 JST). Until then
TIALA's checkout was magi-moomoo `12389a7`, which does not contain
`52269c8`; Devin also matched the running process's log line numbers
(Grafana Loki `{service_name="moomoo-bridge"}`, `code_lineno`) to the
pre-fix file. Jun ran `git pull --ff-only` to `e2a7bfc` and restarted the
launch agent; the new process logs `Starting moomoo-bridge` at line 1614.
Checked the same day: `/bars?symbol=XOM&limit=21` (with the bridge bearer
token) returns 2026-12-28 as the last bar, close 161.40, matching the
exchange close.

The same update brought three other bridge changes into production for the
first time: magi-moomoo#99 (`434c796`, REAL cash-only / SIMULATE margin and
shorts), #104 (`68b2de9`, `/cancel_order`) and #105 (`9ac3b0c`, SIMULATE
MARKET SELL sent as a marketable LIMIT below the bid).

**Affected period (proposal, Jun's decision).** The pre-fix `/bars` code
dates from the endpoint's introduction (`9caf3d2`, 2026-05-07). In
`trades`, the median gap between `market_snapshot.symbol_price` and the
fill `price` is about 1–2% in 2026-02 to 2026-04 and about 9–13% each
month from 2026-06 (27.6% in 2026-12); daily values cross into that range
from about 2026-05-19. Proposal: treat rows from **2026-05-07 00:00 UTC up
to 2026-12-29 11:46:44 UTC** as written from stale bars and exclude that
window by timestamp in analyses, with no table or column change. Affected
data, per the consumer list above:

* `trades.market_snapshot` — `symbol_price` (`getMomooBars(symbol, 2)`,
  about two months stale) and `spy_price` / `spy_sma_20` (`SPY`, 21 bars);
* `trades.atr_at_execution`;
* sVIX and the symbol-VIX prompt section (`src/isabel.js`), and the ISABEL
  pattern statistics built from those rows;
* `get_price_history` indicators quoted in `thoughts.reasoning`;
* `magi-simulator.js` runs;
* the [L6 trend lane](/system/guards/l6.md) uptrend check (21 daily bars
  via `getMomooBars`). Devin found no BUY that passed the lane between
  2026-11-28 and 2026-12-28.

Rows before 2026-05-07 (Alpaca era) and from 2026-12-29 11:46:44 UTC on are
outside the window. Data read from the broker directly (positions, fills,
`moomoo_snapshots.last_price`) is not affected.

## Evidence queries (2026-11-21)

```sql
-- snapshot batch within 15 min before each session's first thought
WITH s AS (SELECT session_id, ANY_VALUE(unit_name) unit_name, MIN(timestamp) t0
  FROM magi_core.thoughts
  WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
    AND trade_mode != 'SHADOW' AND session_id IS NOT NULL GROUP BY 1),
snap AS (SELECT snapshot_id, MIN(snapshot_ts) ts FROM magi_core.moomoo_snapshots
  WHERE snapshot_ts > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 8 DAY) GROUP BY 1)
SELECT unit_name, COUNT(*) sessions,
  COUNTIF(EXISTS(SELECT 1 FROM snap WHERE snap.ts BETWEEN
    TIMESTAMP_SUB(s.t0, INTERVAL 15 MINUTE) AND s.t0)) with_snapshot
FROM s GROUP BY 1;

-- LLY broker price per day
SELECT DATE(snapshot_ts) d, MIN(last_price), MAX(last_price)
FROM magi_core.moomoo_snapshots
WHERE symbol = 'LLY' AND snapshot_ts > TIMESTAMP('2026-11-10') GROUP BY 1;
```

# Availability

magi-core tracks reachability via `isMoomooAvailable()` / `setMoomooAvailable()`;
[L-1](/system/guards/l-1.md) blocks trades when the broker is down.

# Bridge routing (dual-route)

Since 2026-09 (magi-moomoo#66, PRs #76–#78) the path to the on-prem bridge is
dual-route, selected per request by `BRIDGE_ROUTE_MODE`:

| Mode | Behaviour |
|---|---|
| `auto` (current) | Prefer the private route; fall back to the Cloudflare tunnel when the private route is down (network errors, failed `/health` probes, or gateway-class 502/503/504 responses count as route failures; other HTTP responses count as reachable). |
| `private` | Private route only — no fallback. Planned steady state once the private path is proven stable. |
| `legacy` | Cloudflare tunnel only; `BRIDGE_PRIVATE_URL` ignored. Clean rollback path. |

**Private route** (`BRIDGE_PRIVATE_URL=http://<gateway>:<port>` —
concrete addresses/ports are in the private record, dogmaai/magi-core#662):

```
Cloud Run (Direct VPC Egress, --vpc-egress=private-ranges-only)
  → magi-vpc / magi-subnet-tokyo (asia-northeast1)
  → a dedicated gateway VM (e2-micro, asia-northeast1-a, can-ip-forward)
  → nftables DNAT → WireGuard peer → TIALA
  → moomoo-bridge (loopback) → OpenD (loopback)
```

WireGuard: the gateway VM is the hub (a static public IP is reserved for
its endpoint); TIALA is the peer. VPC firewall: a rule allowing the
bridge TCP port from the VPC subnet, and a WireGuard UDP ingress rule
scoped by the gateway's network tag. Setup scripts live in
`scripts/setup-wireguard-*.sh`. Because egress is `private-ranges-only`,
BigQuery (order gate, `opend-proxy` lookup) and the Cloudflare fallback keep
using the default egress — no Cloud NAT is required.

**Cloudflare route** — resolved from `service_endpoints` with
`service='opend-proxy'` (cached; refreshed on stale-connection failures),
then through the `magi-bridge` Named Tunnel to the same on-prem bridge.
Required by `legacy` and by `auto` as the fallback leg; unused in `private`.

`/route_status` reports `active_route`, per-route request/error counters with
p50/p95 latency, `private_up`, and `fallback_events`. `POST
/trade/place_order` is never retried on either route — the no-retry rule in
the order gate section applies to routing too.

**Bridge authentication** — the on-prem bridge (`bridge/moomoo_bridge.py`)
is itself authenticated, so a caller that reaches the bridge directly cannot
skip the Cloud Run gate. With `BRIDGE_AUTH_TOKEN` set, every endpoint except
`GET /health` requires `Authorization: Bearer <token>` (the proxy sends the
secret `MOOMOO_BRIDGE_AUTH_TOKEN`). When the token is unset, read-only and
SIMULATE endpoints keep legacy behaviour during rollout, but a REAL
`/place_order` fails closed with HTTP 403 — an unauthenticated bridge can
never place a real-money order. `/health` reports `auth_required` so
monitors can detect an unprotected deployment.

# Cash-only guard (bridge)

Account policy (Jun, 2026-10-28, clarified): **SIMULATE retains margin
buying and short selling; REAL trades cash-only (現物のみ) for now**.
SIMULATE does not require `MOOMOO_ALLOW_MARGIN=true`. Its existing account
and ledger are retained; this policy does not reattribute any fills.

The on-prem bridge (`bridge/moomoo_bridge.py`, `_cash_only_violation`)
enforces the REAL rule at the last hop before OpenD, independently of the
caller, LLM prompt or magi-core `ACCOUNT_TYPE`.

* Active only in REAL unless `MOOMOO_ALLOW_MARGIN.strip().lower()` equals
  `"true"`: `true`, `True`, `TRUE` and `" TRUE "` disable it; unset, empty,
  `yes`, `1` or a typo keep it on. This documents existing parsing and
  does not relax the guard. `/health` reports
  the effective `cash_only`: false in SIMULATE, true in REAL unless overridden.
* Runs after the independent `MOOMOO_ALLOW_REAL_ORDERS` check. Each check
  fails closed on a lookup failure or exception:
  1. The pinned REAL `MOOMOO_ACC_ID` must be a broker-confirmed
     `acc_type=CASH` sub-account (`get_acc_list`). The selected row must
     match `acc_id == MOOMOO_ACC_ID` and `trd_env=REAL`. A missing match,
     missing/non-CASH type or failed query blocks the order.
  2. **SELL** qty ≤ the long position's `can_sell_qty` (long `qty` if
     absent) — no new shorts.
  3. **BUY** qty × reference price ≤ account cash (`us_cash`, else `cash`);
     a positive LIMIT price is used directly. Otherwise the bridge queries
     a snapshot and uses `max(last_price, positive caller price hint) * 1.02`.
     A failed/empty quote or no usable reference price blocks the order.
     The 2% buffer is an implementation allowance, not a proven slippage
     bound or a guarantee of the final execution price.
* Blocked orders return HTTP 403 with `blocked_by: cash_only_guard` and
  a reason, before `place_order` reaches OpenD. The bridge logs
  `[ORDER] Blocked by cash-only guard`; exceptions log
  `[ORDER] cash-only guard error`, reset the trade context and also block.
  In magi-core `lib/moomoo.js`, an HTTP 403 is journaled as `REJECTED`
  with `orderDisposition='rejected'` / `refusedBy='proxy'`. It is not a
  broker business refusal eligible for SELL self-heal. Diagnose the
  account pin, holdings/cash or connectivity, restore valid evidence,
  then reassess the order; do not bypass the guard to recover.
* SIMULATE skips all three cash-only checks; broker eligibility, order
  validation and other existing risk guards still apply.
* Relation to [L0.5](/system/guards/l0-5.md): magi-core permits margin only
  when both `TRD_ENV=SIMULATE` and `ACCOUNT_TYPE=margin` are explicit.
  `TRD_ENV=REAL`, or an unset, empty or unrecognised `TRD_ENV`, resolves to
  cash even with `ACCOUNT_TYPE=margin`. Missing or invalid `ACCOUNT_TYPE`
  also resolves to cash. The unit deploy configuration declares the simulator
  pair; deployment is a separate Jun operation. `TRD_ENV` is caller
  configuration, not broker proof: the REAL bridge remains the final guard
  if caller configuration and the actual bridge environment disagree.
* This clarification supersedes the earlier “SIMULATE mirrors REAL” draft
  wording in #190 and the unconditional cash default proposed in #189 for
  explicitly configured simulator sessions. Fixed-universe enforcement
  remains unchanged in both environments.

Implementation checked for these semantics: magi-moomoo
`434c796410b7d23f8a44edc695be321fba55c2f8`, `bridge/moomoo_bridge.py`;
magi-core `d9f39d7ebb091f2e7baddb475b92e747fd34cfad`, `lib/moomoo.js`.
Live configuration and broker connectivity are not established by this check.

# Discovery

* Callers resolve magi-moomoo's URL from
  [service_endpoints](/system/echidna-tables/service-endpoints.md) with
  `service='magi-moomoo'`.
* magi-moomoo resolves the Cloudflare tunnel URL for the bridge from the
  same table with `service='opend-proxy'` — the `legacy` route and the
  `auto` fallback leg (see Bridge routing). The private route needs no
  lookup: it is the static `BRIDGE_PRIVATE_URL` env var.


