---
type: PLM Unit
title: QWEN
description: DashScope systematic independent reasoner using qwen4-max (qwen-plus until 2026-12-06).
lilith_safe: false
status: stable
generated: { by: claude/cloud, at: 2026-12-08T00:00:00Z }
verified: [{ by: human:jun, at: 2026-08-27T23:14:38Z }, { by: human:jun, at: 2026-12-19T07:18:35Z }]
stale_after: 2027-06-17T07:18:35Z
tags: [plm, active, qwen, dashscope, independent, turtle]
provider: qwen
model: qwen4-max
unit_status: active
budget_weight_normal: 0.5
cloud_run_job: magi-core-qwen
---

# Overview

`getUnitName('qwen')` returns `QWEN`, deliberately not LILITH, so this provider
does not collide with the Ollama-based [ADAM](adam.md) unit. QWEN uses the
DashScope `qwen4-max` model (`qwen-plus` until 2026-12-06; see
[Model history](#model-history)).

# Configuration

| Field | Value |
|---|---|
| Provider | `qwen` (DashScope) |
| Model | `qwen4-max` (`QWEN_MODEL` env overrides it; unset in `deploy.yml`) |
| Request | DashScope OpenAI-compatible endpoint, `enable_thinking: false`, `max_tokens: 4096` |
| Budget weight (NORMAL) | `0.5` base; `0.75` effective with `UNIT_WEIGHT_MULTIPLIERS['qwen_NORMAL'] = 1.5` |
| Cloud Run job | `magi-core-qwen` |

# Relationships

The `qwen` branch in `magi-core/src/session.js` uses
`buildSwingConstitution() + ADAM_IDENTITY + RICHARD_DENNIS_IDENTITY`.
`ADAM_IDENTITY` makes QWEN an independent reasoner: decide only from raw
market data, never other units' processed intelligence, and keep reasoning to
50-150 characters.

`RICHARD_DENNIS_IDENTITY` adds the systematic Turtle rules: 20-day breakout
entries, ATR-based sizing and stops, taking every valid breakout, and citing
the breakout level, ATR, entry, stop, and size. This QWEN provider path is
separate from [LILITH](lilith.md), the fine-tuned `lilith` provider.

# Model history

| Model | Change | First production day |
|---|---|---|
| `qwen-plus` | default until magi-core#750 | — (last row 2026-12-04) |
| `qwen4-max` | [magi-core#750](https://github.com/dogmaai/magi-core/pull/750), merged and auto-deployed 2026-12-06 | 2026-12-07 |

QWEN's statistics are **not** reset by this switch: the
[model-cohorting](/system/constitution/model-cohorting.md) rule is a draft
that is not in force (Jun 2026-11-07), so QWEN stays evaluated continuously
by `unit_name`. To attribute a row to a model, use `llm_metrics.model` (the
recorded request model), not the date: a rollback with `QWEN_MODEL=qwen-plus`
on the `magi-core-qwen` job (no code change needed) is then still attributed
correctly.

# Cost accounting

`src/llm.js` prices each call with `lib/qwen-rates.js` (USD per 1M tokens,
Model Studio International): `qwen4-max` $1.5 input, $4.5 output, $0.075 per
context-cache hit; `qwen-plus` $0.4 / $1.2. Cached tokens come from
`usage.prompt_tokens_details.cached_tokens` and are billed at the cache price
only for models whose cache price is confirmed; any other model is billed at
the full input rate. Before magi-core#750 the qwen branch used a hard-coded
$0.8 / $2.0, so `llm_metrics.cost_usd` for qwen rows before 2026-12-06 is
about 2× the real qwen-plus price. Each call also logs
`[QWEN USAGE] model= in= cached= out= cost_usd=`.

First qwen4-max trading day (2026-12-07, 13 sessions, 96 calls, 0 errors):
1.22M input tokens, of which 87.2% hit the context cache, plus 29.6k output
tokens (avg 308 per call), for $0.447 in total, about $0.0047 per call.
That is below the real qwen-plus cost per call ($0.0053 on 2026-12-04).

# Citations

* `magi-core/src/session.js` (QWEN provider dispatch).
* `magi-core/lib/constitution.js` (`ADAM_IDENTITY`,
  `RICHARD_DENNIS_IDENTITY`).
* `magi-core/lib/config.js` (`getUnitName`, `getLLMModel`, budget weights).
* `magi-core/lib/qwen-rates.js`, `magi-core/src/llm.js` (qwen request and cost).
* `magi_core.llm_metrics` and `magi-core-qwen` job logs, 2026-12-07.
