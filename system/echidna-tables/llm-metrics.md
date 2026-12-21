---
type: BigQuery Table
title: llm_metrics
description: Per-call telemetry — tokens, latency, cost, status for every LLM request.
resource: https://console.cloud.google.com/bigquery?p=screen-share-459802&d=magi_core&t=llm_metrics&page=table
lilith_safe: false
status: stable
generated: { by: devin/cli, at: 2026-10-23T11:57:51Z }
verified: [{ by: human:jun, at: 2026-06-19T01:02:48Z }, { by: human:jun, at: 2026-12-21T07:44:00Z }]
stale_after: 2027-06-19T07:44:00Z
tags: [echidna, bigquery, metrics, cost, telemetry]
dataset: magi_core
table_type: BASE TABLE
---

One row per LLM API call. Backs cost dashboards and the model health check.

# Schema

| Column | Type | Description |
|---|---|---|
| timestamp | TIMESTAMP | Call time. |
| session_id | STRING | FK → [sessions](sessions.md).session_id. |
| provider | STRING | Provider key. |
| model | STRING | Model id. |
| input_tokens | INT64 | Prompt tokens. |
| output_tokens | INT64 | Completion tokens. |
| response_time_ms | INT64 | Latency. |
| cost_usd | FLOAT64 | Computed cost. For `provider='qwen'`, cache-aware per-model rates since 2026-12-06 (see [QWEN](/system/plm-units/qwen.md#cost-accounting)); earlier qwen rows used a hard-coded $0.8 / $2.0 and overstate the real cost by about 2×. |
| status | STRING | `success` / `failed` — written by `magi-core/src/llm.js`; any non-`success` value is a failed or incomplete call. Historical values: `truncated` (9 rows, 2026-08-03→09-15, provider `sakana` — written by the FUGU analyzer when `finish_reason='length'`; the Sakana/SEKHMET stack was removed in magi-core#477) and NULLs. (Corrected 2026-10-23: previously documented as `ok` / error class, a spec–implementation drift.) |
| error_message | STRING | Error detail when failed. |

# Joins

* `provider` → [plm-units](/system/plm-units/) and [llm-config](llm-config.md)
* `session_id` → [sessions](sessions.md).session_id

# Citations

* Writer: unified LLM interface in `magi-core/src/llm.js`.
* Consumer: `magi-model-health-check`.
