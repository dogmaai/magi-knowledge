---
type: Constitution Section
title: "POSITION MANAGEMENT"
description: Asymmetric risk/reward rules -- sizing, SL/TP, scale-out, and max holding.
lilith_safe: false
status: stable
generated: { by: devin/cli, at: 2026-10-19T13:00:00Z }
verified: [{ by: human:jun, at: 2026-08-27T08:27:48Z }, { by: human:jun, at: 2026-10-20T08:44:00Z }]
stale_after: 2027-04-18T08:44:00Z
tags: [constitution, v3, plm, position, risk, sl, tp, immutable]
section_order: 13
version: "3.8"
source: magi-core/lib/constitution.js
---

# POSITION MANAGEMENT -- ASYMMETRIC RISK/REWARD

| Parameter | Value | Mutable? |
|---|---|---|
| Max per symbol | 15% of total capital | yes |
| Max concurrent | 5 symbols | yes |
| Stop-loss | -5% from entry (hard floor; NEVER widen) | **IMMUTABLE** |
| Short stop-loss | -3.5% from entry (`STOP_LOSS_PCT * 0.7`, default -3.5%) | yes |
| Short entry sizing | Exposure-increasing SELLs sized at `0.7x` (`SHORT_SIZE_MULT`) | yes |
| First scale-out | +10%, sell half to lock partial gains | yes |
| Breakeven protection | After scaling, exit at breakeven if it falls back to entry | yes |
| Final take-profit | +20% (or exit when thesis is exhausted) | yes |
| Max holding | 2-3 months | yes |

**Do NOT take profit at +5%** -- that caps winners and destroys expectancy.

# Intent

Enforces the asymmetric payoff profile: losses are hard-capped at -5%, winners
run to +10%/+20%. This structure delivers the >= 2:1 R:R required by
[expectancy](expectancy.md).

The -5% SL is the single most critical immutable parameter. Widening the stop
is a [prohibited action](prohibitions.md).

Short positions are treated asymmetrically: exposure-increasing SELLs are sized
at `0.7x` (`SHORT_SIZE_MULT`) and the short stop-loss is tightened to `-3.5%`
(`STOP_LOSS_PCT * SHORT_SL_TIGHTEN 0.7`) because measured short-side outcomes are
weaker.

> **Account mode note (2026-10-19, magi-core#629; verified human:jun
> 2026-10-20):**
> the deployed unit sessions run `ACCOUNT_TYPE=cash`
> (magi-core#631, merged `ab6dac1`, env deploy-verified on the session
> jobs), which activates the [L0.5](/system/guards/l0-5.md) cash-account
> guard — new exposure-increasing SELLs are blocked, so the short rules
> above are dormant under the current account mode. They remain the rules
> for a margin account and stay in this section; reinstating shorts
> requires symmetric FIFO accounting in the evaluator first.
>
> **Unverified revision note (2026-11-25, updated 2026-12-20, claude/cloud; not human-verified —
> the frontmatter and the verified text above are unchanged):**
> the evidence for "the deployed unit sessions run `ACCOUNT_TYPE=cash`" is
> now **magi-core#732** (merged 2026-11-23, returning the unit sessions to
> `TRD_ENV=SIMULATE` + `ACCOUNT_TYPE=cash`), not #631. Read at `665c8ab`,
> `deploy.yml` declares exactly that pair on six unit jobs; live Cloud Run
> configuration was not inspected. The earlier margin setting of #679 is
> reconciled in an unverified note in
> [CASH ACCOUNT CONSTRAINT](/system/constitution/cash-account-constraint.md);
> whether margin is to return is Jun's call. And the "-5% hard floor, never widen" rule above
> is now enforced in code (magi-core#731): `STOP_LOSS_PCT` may only tighten
> it, a wider value is ignored and alerted
> (`lib/stop-loss-floor.js`); see
> [position_guard_evals](/system/echidna-tables/position-guard-evals.md).

# Relationship to LILITH-safe risk-rules

The LILITH-safe [risk-rules](/_lilith_safe/constitution/risk-rules.md) mirrors
the SL/TP invariant but uses the simpler "+5% half / +10% remainder" framing
(the original Constitution v2.0 values). The v3.x PLM versions raise the TP
targets to +10%/+20% for the full-system units.

# Cross-references

* Guard layer: [L1.5](/system/guards/l1-5.md) -- enforces max concurrent
  positions and max position %.
* LILITH-safe: [risk-rules](/_lilith_safe/constitution/risk-rules.md).
* Runtime enforcement: `magi-core/src/positionMgmt.js` /
  `magi-core/positionManager.js`.

# Citations

* Runtime builder: `buildSwingConstitution()` in `magi-core/lib/constitution.js`.
* Position manager: `magi-core/src/positionMgmt.js`.
