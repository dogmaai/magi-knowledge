---
type: Service
title: plm-lifecycle-watch
description: PLM API update/deprecation watch — model-list presence, served-model drift, docs notice scan.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-30T01:00:00Z }
tags: [service, monitoring, plm, deprecation, lifecycle]
repo: dogmaai/magi-moni
---

# Overview

`POST /monitor/plm-lifecycle` on magi-moni (`lib/plm-lifecycle.js`), designed
for a daily Cloud Scheduler trigger. It watches every **active** PLM unit for
API lifecycle events and posts findings to the Discord notification webhook.
The full report (findings, checks, drift, docScans) is
returned in the response JSON; Discord is only notified when there is at
least one finding. Implemented in magi-moni#63.

This complements [magi-model-health-check](magi-model-health-check.md)
(`magi-llm-health-monitor`): the health monitor only sees a model that has
already started failing a synthetic probe, while this watch also catches
delistings and announced deprecations before the next trading session, plus
served-model drift that never fails a probe (e.g. the `deepseek-flash`
alias re-pointing, see [CASPER](/system/plm-units/casper.md#provider-model-lifecycle)).

# Checks

1. **Model list presence** — polls each hosted provider's models endpoint and
   verifies the configured model id is listed:
   `openai` `GET /v1/models`, `google` `GET /v1beta/models`,
   `deepseek` `GET /models`, `qwen` `GET /compatible-mode/v1/models`,
   `kimi` `GET /v1/models`. Paginated lists are followed before a model is declared missing
   (Google `nextPageToken`, capped at 10 pages).
2. **Served-model drift** — `thoughts.model_version` per `unit_name` over the
   last 7 days vs the configured model; any mismatch is an operational alert
   only. It does **not** split the evaluation cohort — units are evaluated
   continuously by `unit_name` (Jun 2026-11-07; the
   [model-cohorting](/system/constitution/model-cohorting.md) split rule is a
   draft proposal not in force, see [CASPER](/system/plm-units/casper.md#provider-model-lifecycle)).
3. **Docs watch** — fetches each provider's deprecations/changelog page
   (`DOC_WATCH` in `lib/plm-lifecycle.js`: platform.openai.com,
   ai.google.dev, api-docs.deepseek.com, alibabacloud model-studio,
   platform.kimi.ai `llms.txt`) and asks Gemini to extract notices that
   mention a watched model. Stateless — no BigQuery state table. A page fetch
   failure *or* an LLM response without a parseable JSON array degrades to a
   `docs watch failed` finding — never a silent pass.

The Ollama checks (`ollama` `GET /api/tags` with the model `digest`, and the
TIALA `GET /api/version` vs `ollama/ollama` release comparison) were removed
with BOREAS's retirement in
[magi-moni#66](https://github.com/dogmaai/magi-moni/pull/66) (merged
2026-12-23, `62f7fd1`).

# Coverage and limits

- Watchlist = the active roster in
  [plm-units](/system/plm-units/index.md) (`PLM_WATCHLIST`,
  `lib/plm-lifecycle.js`): PROMETHEUS/openai `gpt-5.6-luna`,
  MELCHIOR-1/google `gemini-3.8-flash`, CASPER/deepseek `deepseek-flash`,
  QWEN/qwen `qwen4-max`, TYPHON/kimi `kimi-k2.6` (magi-moni#66; QWEN was
  watched as `qwen-plus` until then, so the drift check flagged QWEN's
  `qwen4-max` rows). `DOC_WATCH` also lists HERMES's `gemini-3.5-flash-lite`
  on the Google deprecations page. `DEPRECATED_PROVIDERS` (together, groq,
  xai, sakana, lilith, mistral, and ollama since magi-core#751 was deployed
  on 2026-12-21) are excluded — no live consumer.
- BOREAS (retired 2026-12-08) is no longer watched. Its `magi-core-boreas`
  job and `magi-scheduler-boreas` were still running when magi-moni#66 was
  deployed (`thoughts` has BOREAS `CALL_FAILED` rows on 2026-12-21 and
  2026-12-22), so until Jun deletes them this watch reports nothing about
  BOREAS.
- magi-moni#66 also removed the `OLLAMA_BASE_URL` and `OLLAMA_AUTH_TOKEN`
  bindings from the workflow and, with `--remove-secrets`, from the deployed
  service (deploy run succeeded 2026-12-23, revision `magi-moni-00091-lb8`).
  The secrets themselves and the `magi-ollama` tunnel still exist; deleting
  the secrets is Jun's step (order in [tiala-host](tiala-host.md), *Local LLM retirement*).
  The tunnel and its DNS record are kept by Jun's decision of 2026-12-30
  (recorded by claude/cloud, not human-verified).
  Whether a later deploy, when the bindings are already absent, still
  succeeds with `--remove-secrets` is not yet observed.
- The docs watch is heuristic: pages without dated entries can be missed,
  and the Gemini extraction is advisory (its failures degrade to a `docs
  watch failed` finding, never a crash).
- Every external request is bounded by a ~30s timeout that stays armed
  through the response body read; unreachable endpoints degrade to error
  findings, so a stalled provider cannot hang the whole run.
- Secrets: `OPENAI_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`,
  `QWEN_API_KEY`, `KIMI_API_KEY`
  (all bound via `--update-secrets` in `magi-moni/.github/workflows/deploy.yml`).
- Not verified: whether DashScope's international `/compatible-mode/v1/models`
  lists `qwen4-max` (if not, the first run reports QWEN as missing).
- Scheduler: none in-repo — the Cloud Scheduler job is a manual GCP step
  (Jun), POST with OIDC like `/report/daily`.

# Reads / relates to

* [magi-model-health-check](magi-model-health-check.md) — synthetic probes +
  `llm_metrics` failure-streak alerts (reactive layer).
* [plm-units](/system/plm-units/) — the roster under watch.
* [thoughts](/system/echidna-tables/thoughts.md) — `model_version` source
  for the drift check.
