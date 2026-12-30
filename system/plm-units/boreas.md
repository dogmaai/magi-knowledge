---
type: PLM Unit
title: BOREAS
description: RETIRED 2026-12-08 — local Mistral-family Ollama unit (last model ministral-3:8b-ctx32k) on TIALA.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-30T00:40:00Z }
verified: [{ by: human:jun, at: 2026-10-02T00:00:00Z }, { by: human:jun, at: 2026-10-27T05:15:00Z }, { by: human:jun, at: 2026-10-31T07:25:42Z }]
stale_after: 2027-04-30T07:25:42Z
tags: [plm, retired, ollama, self-hosted, mistral, ministral]
provider: ollama
model: ministral-3:8b-ctx32k
unit_status: retired
budget_weight_normal: excluded
cloud_run_job: retired — removal of magi-core-boreas + magi-scheduler-boreas from deploy.yml proposed in magi-core#751; GCP deletion pending Jun
---

# Overview

> **Retired (2026-12-08, Jun's decision).** BOREAS is retired, and Jun also
> decided to stop running local LLMs on TIALA. The TIALA-hosted Ollama path
> was unstable — weekly `CALL_FAILED` session rates reached 86–100% in some
> weeks (2026-10-12, 10-19, 11-16), almost all HTTP 502/524 through the
> `magi-ollama` Cloudflare tunnel — and BOREAS contributed 14 entries and
> −$218 of realized P&L from 2026-10-02 to 2026-12-08 (failure rates from
> `magi_core.thoughts` — share of BOREAS sessions per week with a
> `CALL_FAILED` row; entries and P&L from `magi_core.trades`; both read by
> claude/cloud on 2026-12-08; all 9 closed rows are broker-confirmed,
> `price_confirmed = TRUE`). Last model: `ministral-3:8b-ctx32k`. Historical
> `thoughts` / `trades` rows stay as recorded, with their `model_version`
> values; the draft [model-cohorting](/system/constitution/model-cohorting.md)
> rule is not applied (Jun, 2026-11-07). The
> companion magi-core change (dogmaai/magi-core#751 — **proposed, not merged
> or deployed as of 2026-12-08**) removes the job and scheduler from
> `deploy.yml`, adds `ollama` to `DEPRECATED_PROVIDERS`, removes
> `ollama_NORMAL` and drops the surge detector's second-opinion job; until it
> is deployed, the running job and scheduler still execute BOREAS. BOREAS's open positions stay under the account-wide exit
> management (position-guard, `AUTO_CLOSE`). The GCP job/scheduler/secret
> deletions, the `magi-ollama` tunnel and DNS removal and the TIALA launchd
> clean-up are pending Jun's execution (2026-12-30: Jun decided to keep the
> tunnel and DNS record; the TIALA Ollama agents were stopped). The 2026-11-25 plan to replace
> BOREAS's runtime with `llama-server` / Ternary Bonsai 2.5 27B on TIALA
> ([tiala-host](/system/services/tiala-host.md)) is superseded. Recorded by claude/cloud — **not human-verified**.

BOREAS is a self-hosted Ollama PLM unit running the Mistral-family
`ministral-3:8b-ctx32k` model locally on TIALA (Mac mini M4 16 GB). It
originally ran `ministral-3:14b`, which was selected because
`mistral-small3.x:24b` (~14 GB) did not fit comfortably in TIALA's
unified-memory GPU budget; however it still did not run within TIALA's
memory budget — every request thrashed pages from disk (~130 tok/s prompt
eval, HTTP 524 timeouts through the Cloudflare tunnel). The 14b model is
9.1 GB on disk (`ollama list` on TIALA, 2026-10-30); an earlier ~16.8 GB
figure recorded here as the weight-file size did not match that and has
been removed — whether it described the loaded footprint (weights plus KV
cache) is unverified. `ministral-3:14b` was deleted from TIALA on
2026-10-31 (Jun, `ollama rm`). Removing the local model does not change
history: pre-2026-10-02 BOREAS rows remain cohort
`(BOREAS, ministral-3:14b)` under the draft
[model-cohorting](/system/constitution/model-cohorting.md) rule.
On 2026-10-02 Jun approved replacing it with `ministral-3:8b` (6.0 GB),
rebuilt locally as `ministral-3:8b-ctx32k` with `PARAMETER num_ctx 32768`
(KV cache ~4.5 GB; ~3k tok/s prompt eval observed). The weights live on
TIALA's external SSD at `/Volumes/Extention_SSD/ollama-models/` (the
`~/.ollama/models` symlink target), shared with `qwen2.5:7b` (ADAM). The
plain `ministral-3:8b` tag stays installed as the Modelfile base of
`ministral-3:8b-ctx32k`; the two tags share the same weight blob.
On 2026-12-30 the SSD, with these weights, was moved to
[CHERUBIM](/system/services/cherubim-host.md) and Ollama was stopped on
TIALA ([tiala-host](/system/services/tiala-host.md); recorded by
claude/cloud, not human-verified). The weights were not deleted.

Like [ADAM](adam.md), BOREAS uses the `ollama` provider path with an explicit
`UNIT_NAME=BOREAS` override, so the session prompt resolves to the shared
`[BOREAS IDENTITY - COLLABORATIVE ANALYST]` block in
`magi-core/src/session.js`. Jun decided on 2026-09-22 to onboard it directly
in `TRADE_MODE=NORMAL` (live order submission via `BROKER=moomoo`), skipping
the SHADOW onboarding convention used by [CASPER](casper.md) and
[MELCHIOR-1](melchior-1.md). Because the `ollama` provider is shared, BOREAS
and ADAM each draw the full `ollama_NORMAL` budget weight per session — the
combined ollama-provider capital allocation is therefore 2× the single-unit
share until Optuna re-optimizes the weights.

Note the naming: the `mistral` *provider* is [SOPHIA-5](sophia-5.md) (the
Mistral API). BOREAS is a Mistral-*family open weight* served by the `ollama`
provider, not the Mistral API.

# Configuration

| Field | Value |
|---|---|
| Provider | `ollama` |
| Unit name | `BOREAS` (`UNIT_NAME=BOREAS`) |
| Model | `ministral-3:8b-ctx32k` (`OLLAMA_MODEL=ministral-3:8b-ctx32k`) |
| Context | `num_ctx 32768` (baked into the model via Modelfile) |
| Trade mode | `TRADE_MODE=NORMAL` — retired 2026-12-08; the deployed job keeps running in NORMAL until `magi-scheduler-boreas` is paused or the job is deleted (Jun) |
| Budget weight (NORMAL) | `1.0` → excluded at retirement (`ollama_NORMAL` removal and `ollama` in `DEPRECATED_PROVIDERS` proposed in magi-core#751) |
| Cloud Run job | `magi-core-boreas` — retired 2026-12-08 (removal from `deploy.yml` proposed in magi-core#751; GCP deletion pending Jun) |
| Cloud Scheduler | `magi-scheduler-boreas`, `45 14,16,18,20 * * 1-5` UTC — retired 2026-12-08 (pause/delete pending Jun) |
| Memory / timeout / retries | `512Mi` / `15m` / `0` |

The `:45` minute keeps the standard 14/16/18/20 UTC weekday cadence without
colliding with the other PLM minute slots (`:15` ADAM, `:30` SOPHIA-5, `:40`
TYPHON, `:50` PROMETHEUS, `:54` CASPER, `:55` QWEN) and leaves a 30-minute
gap after ADAM's `:15` runs — relevant because ADAM and BOREAS share TIALA's
single GPU: `qwen2.5:7b` (~4.7 GB) + `ministral-3:8b` (6.0 GB) weights alone
already total ~10.7 GB against the ~10.7 GB Metal budget, and BOREAS's
~4.5 GB KV cache at `num_ctx 32768` pushes the combined footprint to ~15 GB.
The two models cannot stay resident together, so simultaneous runs still pay
a model-reload penalty.

# Relationships

* The Ollama provider path is shared with [ADAM](adam.md) and legacy
  [TIARA](tiara.md); BOREAS does not displace either — it is an additional
  unit on the same provider/budget slot.
* BOREAS succeeds [SOPHIA-5](sophia-5.md): the hosted-Mistral unit was
  retired on 2026-09-22 because the Mistral-family slot moved to this
  self-hosted model. BOREAS also takes over as surge-detector
  `SECONDARY_JOB` (`magi-core-boreas`).
* Inference reaches TIALA through the same `OLLAMA_BASE_URL` path as ADAM
  (Cloudflare `magi-ollama` Named Tunnel; see
  [cloudflare](/system/services/cloudflare.md)). Sessions stream via SSE
  (`stream: true`) since magi-core#536 to stay under the tunnel's ~100 s
  idle limit, and the ollama provider caps the assembled system prompt at
  60,000 chars (`PROMPT_BUDGET_CHARS`, `lib/promptBudget.js`), dropping
  briefing → findings → symbol-vix → ISABEL-insights before HERMES.
* Do not confuse with the `mistral` provider ([SOPHIA-5](sophia-5.md)),
  which calls the hosted Mistral API, not local Ollama.

# Trading history & performance

Live unit: query `trades` / `thoughts` where `unit_name='BOREAS'`. All
sessions before 2026-10-02 failed inside the LLM call path (Ollama 0.33.1
tool-call 500s on 14b, then 524 proxy timeouts), so `sessions` rows exist
without matching `thoughts`/`trades` for that window.

**Outage (2026-10-05 → 2026-10-23, resolved)**: from 2026-10-05 to
2026-10-23 every Ollama call through the authenticated ingress path
failed client-side — a response-termination defect on that path left
streamed responses unterminated, so the connection was killed ~two
minutes after the model finished generating (server-side inference
completed normally throughout). BOREAS and [ADAM](adam.md) (same provider
path) produced no LLM decisions in the window; failed calls are journaled
as `CALL_FAILED` thoughts. The ingress-path fix was deployed on
2026-10-23 and verified against production traffic on the same day:
seven of eight real Ollama calls completed end-to-end and normal
`WARN_ONLY`/`HOLD` decisions resumed; the single failure was traced to a
short-lived tunnel transport flap, unrelated to the defect. Detail is in
the private record (dogmaai/magi-core#665). Post-fix evidence
(2026-10-27 BigQuery check): BOREAS produced normal BUY/HOLD/WARN_ONLY
decisions 2026-10-23→26; its three `CALL_FAILED` rows in that window are
transient Ollama-endpoint HTTP 502/524 errors, not the ingress defect.

# Citations

* `magi-core/lib/config.js` (`UNIT_NAME` override in `getUnitName`,
  `OLLAMA_MODEL` in `getLLMModel`, `ollama_NORMAL` budget weight).
* `magi-core/src/session.js` (Ollama collaborative analyst prompt,
  parameterized by resolved unit name).
* `magi-core/src/llm.js` (`readOllamaStream` SSE reader, magi-core#536).
* `magi-core/.github/workflows/deploy.yml` (`magi-core-boreas`,
  `magi-scheduler-boreas`).

## ADAM retirement pointer (unverified)

Pointer added 2026-11-16 by devin/cli. This section is **outside this
concept's existing `verified` records and has not been verified by
human:jun**. It does not modify the verified content above, which remains
the baseline until Jun verifies a replacement.

[ADAM](adam.md) was retired on 2026-11-16 (Jun's decision; see
[log.md](../../log.md)): BOREAS is now the sole active unit on the shared
`ollama` provider path and the only consumer of `ollama_NORMAL` — the 2×
combined allocation described above has ended. The `:45` slot's original
rationale — a 30-minute gap after ADAM's `:15` runs because `qwen2.5:7b`
and `ministral-3:8b` could not stay resident together on TIALA's GPU — is
now historical; the slot itself is kept. Jun approved extending
`OLLAMA_KEEP_ALIVE` to `3h` so the model stays resident across the
2-hour gaps between `:45` runs. This pointer authorizes no schema,
guard, trading-mode or LILITH boundary change.

Status as of 2026-11-21 (claude/cloud, from dogmaai/magi-core#724; not
human-verified):

* `OLLAMA_KEEP_ALIVE=3h` was **applied on TIALA 2026-11-21** (devin/cli,
  Jun-approved in #724) via the same `launchctl setenv` LaunchAgent used
  for the other Ollama host env var; Ollama was restarted during the
  weekend gap and `ollama ps` showed the model held for ~3h. It was the
  last open item of #724.
* A `local.ollama-warmup` LaunchAgent was added on TIALA on 2026-11-21
  (devin/cli, Jun-approved): a loopback ping before the post-open
  (9:30 ET) surge-detector secondary launch — 23:25 JST under winter
  time, 22:25 JST under US DST — since `3h` cannot span the overnight
  gap (see [tiala-host](/system/services/tiala-host.md)).
* `qwen2.5:7b` was removed from TIALA on 2026-11-21 (Jun, `ollama rm`).
* `magi-scheduler-adam` kept firing after the 2026-11-16 retirement
  decision (the last `magi-core-adam` execution was 2026-11-19 20:15 UTC)
  until it was paused on 2026-11-20 and then deleted. `llm_metrics` records
  `qwen2.5:7b` calls on the shared GPU on 2026-11-16, 2026-11-17 and
  2026-11-18 (last at 2026-11-18 18:19 UTC). None are recorded for the
  2026-11-19 execution, so whether ADAM loaded the model that day is
  unknown.

**BOREAS `CALL_FAILED` streak (under investigation)**: the failure rate
rose from ~20% (2026-11-02 → 2026-11-06) to 40–60% from 2026-11-09. In
the 7 days to 2026-11-21 (sessions on the five trading days
2026-11-16 → 2026-11-20), 48 of BOREAS's 56 sessions ended all-`CALL_FAILED`
(47 × HTTP 502, 1 × 524). The session count is above the scheduled
4 runs per weekday because surge-detector also starts `magi-core-boreas`
as its `SECONDARY_JOB` (see Relationships). Across the whole streak
(not only that window), every session failed on 2026-11-13 (5 sessions), 2026-11-16 (13), 2026-11-18 (8) and
2026-11-19 (11). The 502 is the Cloudflare edge
`Bad gateway` page (not an Ollama JSON error) and arrives ~12–13 s after
the request. The `qwen2.5:7b` calls on the same tunnel succeeded on
2026-11-16 and 2026-11-17, failures concentrate on cold-model calls, and host swap (Grafana
`job="tiala-host"` node metrics) rose to ~8.5–9.7 GB from 2026-11-15 to 2026-11-16 onward. The initial working
hypothesis was a
failed `ministral-3:8b-ctx32k` load under memory pressure, but the
host-side check on 2026-11-21 (devin/cli, not human-verified) found the
model loaded successfully in every sampled window and the origin
returned 200: the proximate cause is all `magi-ollama` tunnel
connections dying mid-request during cold-load system stalls, which the
Cloudflare edge reports as 502 ~12–13 s into the call. Detail
and the next-step criteria are in dogmaai/magi-core#724.
