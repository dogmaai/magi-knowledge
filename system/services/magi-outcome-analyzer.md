---
type: Service
title: magi-outcome-analyzer
description: PROPOSED — single offline, human-facing trade-outcome analyzer that merges generic WIN/LOSE pattern analysis and time-ordered causal analysis and replaces magi-gemini-analyzer at cutover. Model not yet selected.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-19T05:29:16Z }
stale_after: 2027-06-19T05:29:16Z
tags: [service, offline-analysis, causal, patterns, proposed, draft]
repo: dogmaai/magi-core
---

# Overview

> **Draft proposal, not implemented.** No job, scheduler or table described
> here exists in GCP. Every name, schedule and schema below is provisional
> and **undefined in the OKF** until Jun approves it. Nothing in this document
> changes the current producers: until cutover,
> [gemini-pattern-analysis](/system/echidna-tables/gemini-pattern-analysis.md),
> [MELCHIOR-1](/system/plm-units/melchior-1.md),
> [DAPHNE](/system/echidna-tables/daphne-feedback.md) and the
> [causal analysis ownership](/system/plm-units/index.md#causal-analysis-ownership)
> table describe the current state.

This document carries forward the plan from magi-knowledge#220 (closed
unmerged on 2026-11-16) and updates it against the current `main` and the
magi-core code. **Jun's instruction (2026-12-19, given in a Claude session;
recorded by claude/cloud, not human-verified):** use the #220 plan as the base
and close magi-core#713.

The goal is unchanged from #220. MAGI's offline LLM trade-outcome analysis
becomes **one** job that takes over two roles:

1. **Generic WIN/LOSE pattern analysis.** Today this is
   `magi-gemini-analyzer`, which writes
   [gemini-pattern-analysis](/system/echidna-tables/gemini-pattern-analysis.md).
2. **Time-ordered causal analysis.** This role has had no owner since the
   SEKHMET analyzer retired on 2026-09-17.

Merging the two avoids two LLM reports over the same `trades × thoughts`
input with overlapping WIN/LOSE narratives. This consolidates a supporting
role only. It does not touch the trade-decision core covered by
[model-consolidation](/system/constitution/model-consolidation.md).

## What changed from #220

| Topic | #220 (2026-11-09) | This revision |
|---|---|---|
| Model | Kimi `kimi-k3.1-pro` fixed | **Not selected.** Chosen by the comparison in [Model selection](#model-selection) |
| API key / budget | The Kimi key already used by TYPHON | **Separate** from every live PLM unit (key or spend cap; Jun decides which) |
| Consumers | magi-moni assumed to be the only consumer | A named reader and the decision the report informs are required before cutover |
| Implementation facts | Unverified (magi-core was unreadable) | Checked against magi-core `0cc6ef7a1545f7f6d8c42403aedb29f6c50e3007` (see [Current baseline](#current-baseline)) |
| History | — | magi-core#713 and magi-knowledge#222 were closed unmerged; see [History](#history) |

# Role boundary: observer, not intervener

MAGI's supporting roles fall into two groups:

* **Interveners** change what the PLM units see. HERMES supplies prompt
  material. DAPHNE and TOF inject prompt hints and are measured by the
  INJECT / HOLDOUT A/B split described in magi-core `docs/feedback-loops.md`.
* **Observers** produce reports for humans. They never reach a PLM prompt.

This analyzer is an **observer**. That keeps three things intact:

* **Attribution.** Any change in unit behaviour can still be traced to a
  model change ([model-cohorting](/system/constitution/model-cohorting.md))
  or a hint change measured by the holdout split. A new prompt input would
  add an unmeasured third factor.
* **Independence of the voters.** Under the ENSEMBLE edge in
  [edge](/system/constitution/edge.md), conviction rises when independent
  reasoning converges. One model's interpretation, injected into every unit's
  prompt, would make the units less independent. This is a design rationale,
  not a measured effect.
* **DAPHNE stays as it is.** DAPHNE remains the only hint path. Its why-lost
  narrative and hint rewrites are out of scope for this analyzer, unlike the
  closed magi-core#713.

| Stays with | Role | Changed by this proposal? |
|---|---|---|
| **This analyzer** | Generic WIN/LOSE patterns and time-ordered causal chains (thought → decision → regime transition → outcome), for human readers | New |
| [DAPHNE](/system/echidna-tables/daphne-feedback.md) (`magi-daphne-analyzer`) | Rule-based LP classification, `IS_CAUSAL` map, prompt hints, hint rewrites | **No** |
| [TYPHON](/system/plm-units/typhon.md) (`magi-core-kimi`) | Live PLM voter | **No.** Not its model or budget weight, and not its API budget (see [Guardrails](#guardrails)) |
| [MELCHIOR-1](/system/plm-units/melchior-1.md) (`magi-core-gemini`) | SHADOW voter and HERMES collection | Only its batch-analyzer role moves here at cutover |

# Current baseline

Facts below were checked against magi-core
`0cc6ef7a1545f7f6d8c42403aedb29f6c50e3007` (`jobs/gemini-analyzer/index.js`,
`.github/workflows/deploy.yml`, `docs/feedback-loops.md`, `sql/`). They
describe the code and deploy definition, not a check of the running job.

* **Schedule.** Cloud Run job `magi-gemini-analyzer`, Scheduler
  `magi-gemini-analyzer-daily` at `0 14 * * 1-5` UTC, model `gemini-3.8-flash`
  through AI Studio.
* **Input.** Joins live `trades` (`result IN ('WIN','LOSE')`, last 90 days)
  with `thoughts`. It sends up to 30 WIN and 30 LOSE reasoning excerpts of
  300 characters each, tagged by provider. The excerpts are aggregated, not
  ordered by time, so the current job cannot do sequential causal reading.
* **Output.** One row in `gemini_pattern_analysis` (`pipeline_version='v2'`)
  plus a notification in the `ANALYSIS` category. There is no prompt injection
  ("なし" in `docs/feedback-loops.md`).
* **Failure behaviour.** When rate-limit retries are exhausted, or the model
  returns empty text, the job logs, sends a notification and **exits 0
  without writing a row**. Other errors exit 1. This is the same kind of
  silent skip that hid SEKHMET's 16 days of zero output. The
  [Guardrails](#guardrails) below are meant to close that gap.
* **Undefined in the OKF:** the view `vw_lilith_gemini_pattern_analysis`
  (`sql/create_vw_lilith_gemini_pattern_analysis.sql`) exposes v2 rows of
  this table under a LILITH name, while the table concept is
  `lilith_safe: false` and the LILITH training line is retired
  ([lilith-training](lilith-training.md)). This proposal neither resolves nor
  extends that view. Any LILITH or training exposure of the new table needs
  a separate Jun decision and independent review.

# Proposed configuration (undefined in the OKF until approved)

| Field | Proposed value | Notes |
|---|---|---|
| Cloud Run job | `magi-outcome-analyzer` | A provider-neutral name. The retired `magi-fugu-analyzer`, the current `magi-gemini-analyzer` and the closed `magi-kimi-analyzer` proposal all tie the job name to a provider |
| Provider / model | **Not selected** | See [Model selection](#model-selection) |
| Schedule | Weekdays; time not decided | The current `magi-gemini-analyzer-daily` slot is `0 14 * * 1-5` UTC: 09:00 ET under EST (before the 09:30 open) and 10:00 ET under EDT (30 minutes after the open). It therefore covers trades resolved up to the previous close, plus, under EDT, any resolved in the first half hour. Keeping that slot or moving after the same-day close is Jun's decision |
| Input | Last 90 days of live `trades` × `thoughts`, strictly ordered by timestamp | Same window as SEKHMET and the current job. SHADOW rows are excluded; confirm the filter at implementation |
| API credential | A credential or spend cap **separate** from every live PLM unit | See [Guardrails](#guardrails). Record the secret name in [secrets-inventory](secrets-inventory.md) when it is chosen |
| Output table | `outcome_analysis` (new, `magi_core`) | Creating a table is Jun's operation |
| Notification | `ANALYSIS` category via the Discord route | Per [discord-migration](discord-migration.md) |

## Proposed output schema

This merges [gemini-pattern-analysis](/system/echidna-tables/gemini-pattern-analysis.md)
and the deprecated `fugu_sequential_patterns` structure.

| Column | Type | Description |
|---|---|---|
| analysis_id | STRING | PK (UUID per run). |
| analyzed_at | TIMESTAMP | Run time. |
| run_status | STRING | `OK`, `FAILED` or `SKIPPED_NO_DATA`. Every run writes a row, failures included. |
| error_message | STRING | Set when `run_status != 'OK'`. |
| window_start | TIMESTAMP | Start of the analyzed trade window. |
| window_end | TIMESTAMP | End of the analyzed trade window. |
| trade_count_win | INT64 | WIN trades analyzed. |
| trade_count_lose | INT64 | LOSE trades analyzed. |
| full_analysis | STRING | Human-readable report. |
| structured_analysis | JSON | `win_patterns`, `lose_patterns`, `causal_chains`, `regime_transitions`, `unit_summary` (keyed by `unit_name`, with `n` per unit). |
| summary_japanese | STRING | Short summary for the notification. |
| model_provider | STRING | Provider key. |
| model_version | STRING | Served model reported by the API (for cohort attribution). |
| reasoning_setting | STRING | Effort or thinking setting used, if any. |
| prompt_tokens | INT64 | Prompt tokens, as reported by the API. |
| cached_tokens | INT64 | Cached prompt tokens, as reported by the API (0 if the API reports none). |
| output_tokens | INT64 | Output tokens, as reported by the API. |
| reasoning_tokens | INT64 | Reasoning tokens, as reported by the API (0 if the API reports none). |
| attempts | INT64 | API attempts in this run, retries included. |
| estimated_cost_usd | FLOAT64 | Cost of the run from published rates at run time, retries included. |
| evaluation_run | BOOL | `true` for rows written during the [model selection](#model-selection) window. |

Why a new table instead of reusing `gemini_pattern_analysis`:

* The table name is tied to a provider.
* The stable concept defines it as *not* causal analysis.
* It has no fields for causal results, run status or cost.
* Its rows are Gemini history that should stay attributable as they are.

# Guardrails

These come from SEKHMET's failure and the current baseline.

* **Fail loud.** An API, parse or quota failure writes a
  `run_status='FAILED'` row **and** exits non-zero. An error never ends in an
  exit-0 skip.
* **Freshness monitoring.** An alert fires when no `run_status='OK'` row has
  appeared for more than 2 scheduled runs.
* **No prompt path.** Output goes to humans only. Injecting findings into PLM
  prompts is a separate policy decision that needs its own holdout design and
  independent review. DAPHNE stays the only hint path.
* **No LILITH or training path.** The table is `lilith_safe: false`. No view
  or export to training data without a Jun decision.
* **Separate budget from live voters.** When the analyzer exhausts its quota
  or balance, no live PLM unit may lose API access. Use a separate credential,
  or a provider-side spend cap that keeps the live units' headroom. Jun
  decides which.
* **Report the sample size.** Per-unit findings carry `n`. Small samples are
  reported as pending, never as a verdict (the selection rule in
  [model-consolidation](/system/constitution/model-consolidation.md)).
* **Health checks.** Once selected, the model is added to
  [magi-model-health-check](magi-model-health-check.md) coverage and
  [plm-lifecycle-watch](plm-lifecycle-watch.md).
* **Request timeouts.** Each API request has a timeout. A request that timed
  out is not retried blindly, because a reasoning request may already be
  billed.

# Model selection

The model is chosen by comparison, not assumed. **The deciding issue is API
cost** (Jun, 2026-12-19, Claude session; not human-verified). The selection is tracked as its own task in
magi-core#756.

**Candidates.** None is approved, and model IDs, prices and availability are
unverified until checked against the provider's own documentation at
implementation time:

* Kimi `kimi-k3.1-pro` (the original #220 / #713 choice);
* the non-overlapping cloud API candidates in the 2026-12-08 study comment on
  magi-core#713;
* the current `gemini-3.8-flash` output, kept as the baseline reference.

**Method.**

1. **Same input.** For each evaluation run, freeze one input snapshot (same
   window, same rows, same prompt version) and send it to every candidate. A
   comparison against older Gemini rows from a different window is not a
   same-condition comparison.
2. **Operational measures:**
   * share of scheduled runs ending `OK`;
   * validity of `structured_analysis` against the schema;
   * latency;
   * **total cost per completed run**, including reasoning and cached tokens,
     retries and failed attempts, projected to a monthly figure from actual
     usage.
3. **Usefulness.** This analyzer has no ground truth, so usefulness is
   Jun's rating of the reports against the decision they are meant to inform
   (see [Consumers](#consumers)). Public benchmarks and vendor claims are not
   evidence of usefulness for MAGI.
4. **No trading-performance claims.** The analyzer does not trade. Its
   evaluation makes no claim about win rate or P&L.

Free tiers, time-limited promotions and subscription coding plans are not
treated as the normal pay-as-you-go price.

# Consumers

To be confirmed before cutover:

* **Jun**, through the `ANALYSIS` notification.
* **magi-moni periodic report.** [magi-moni](magi-moni.md) lists "periodic
  gemini-pattern-analysis" as a consumer. This is not yet checked against
  magi-moni code.
* **The decision the report informs** must be written down, for example
  which unit or prompt to review next. SEKHMET went 16 days with no output
  unnoticed partly because nobody depended on reading it. If no reader or
  decision can be named, not running the job is a valid outcome.

# Cutover plan

1. **Jun decisions.** The items in [Open decisions](#open-decisions-for-jun)
   that block implementation: naming, table, consumers, budget separation,
   candidate list.
2. **Implementation.** A draft magi-core PR adds the job, the table DDL (to be
   applied by Jun) and tests. It may reuse the provider-client parts of the
   closed magi-core#713 branch `devin/1794219285-kimi-analyzer`
   (`lib/kimi-analysis.js`: quota error without retry, per-request timeout,
   one retry with a doubled budget on truncation). The magi-core change set
   includes `.github/workflows/deploy.yml`, so it needs independent review.
3. **Parallel run.** Run the candidates beside `magi-gemini-analyzer` for the
   evaluation window, with `evaluation_run=true`. Acceptance gate: every
   scheduled run in the window writes a row, and the chosen model's runs are
   all `OK`.
4. **Select the model** (Jun), and record the choice, its evidence and the
   magi-core revision here and in [log.md](/log.md).
5. **Switch consumers.** Point the consumers found in [Consumers](#consumers)
   from `gemini_pattern_analysis` to `outcome_analysis`.
6. **Retire the old job.** Retire `magi-gemini-analyzer` and
   `magi-gemini-analyzer-daily`, with a teardown checklist and tracking Issue
   per [COLLABORATION](/COLLABORATION.md#retired-resource-teardown). Jun runs
   the GCP deletions. Mark
   [gemini-pattern-analysis](/system/echidna-tables/gemini-pattern-analysis.md)
   `deprecated`; the table stays read-only unless Jun says to drop it.
7. **Update the OKF.** Update the
   [causal analysis ownership](/system/plm-units/index.md#causal-analysis-ownership)
   table (an independent-review path), [MELCHIOR-1](/system/plm-units/melchior-1.md),
   the [magi-core](magi-core.md) scheduler table, the
   [gemini-ai-studio](gemini-ai-studio.md) consumer list, and `log.md`.

# Open decisions for Jun

* Job, table and unit naming (provisional names above), and whether the
  analyzer gets a unit codename like SEKHMET had.
* **Budget separation:** a separate credential, or a spend cap, and the
  monthly cost ceiling.
* The candidate list and the length of the evaluation window. Or a direct
  switch with no parallel period, accepting that there is then no
  same-condition comparison.
* Whether `gemini_pattern_analysis` is dropped or kept read-only after
  cutover.
* The named reader and the decision the report informs.
* Whether any finding may ever reach PLM prompts. This proposal's default is
  no.

# History

| Date | Item | Outcome |
|---|---|---|
| 2026-11-09 | magi-knowledge#220: proposal with a new job and table, DAPHNE unchanged, parallel run | Closed unmerged 2026-11-16 |
| 2026-11-09 | magi-core#713 and magi-knowledge#222: `magi-kimi-analyzer` reusing `gemini_pattern_analysis`, moving DAPHNE's Gemini narrative and hint rewrites (prompt-injected) to Kimi, retiring both old jobs at once | Closed unmerged (#222 on 2026-12-08; #713 on 2026-12-19 after a reopen on 2026-12-08) |
| 2026-12-08 | Study comment on magi-core#713: non-overlapping cloud API candidates | Candidates only; no selection |
| 2026-12-19 | Jun's instruction (Claude session; recorded by claude/cloud, not human-verified): use #220 as the base; close #713 | This document |

The two 2026-11-09 records state Jun's decision differently: #220 kept
DAPHNE unchanged, while #222 and #713 moved it. This revision follows #220
because of the 2026-12-19 instruction above. That instruction is not yet
human-verified, so this choice is **provisional** until Jun verifies this
document. The 2026-11-09 Kimi model choice is not
carried forward as a decision.

# Unverified at time of writing

* Model IDs, prices and API compatibility of every candidate.
* magi-moni's actual reads of `gemini_pattern_analysis`.
* The running configuration of `magi-gemini-analyzer`. Only the deploy
  definition was read.
* Whether a provider-side spend cap can protect the live units' headroom, for
  each candidate provider.

# Citations

* magi-core `0cc6ef7a1545f7f6d8c42403aedb29f6c50e3007`:
  * `jobs/gemini-analyzer/index.js`
  * `.github/workflows/deploy.yml` (`magi-gemini-analyzer`, `magi-core-kimi`)
  * `docs/feedback-loops.md`
  * `sql/create_vw_lilith_gemini_pattern_analysis.sql`
* SEKHMET retirement (2026-09-17) and its 16 days without output:
  the deprecated-units table and causal-analysis ownership in
  [plm-units/index](/system/plm-units/index.md).
* Closures: magi-core#713 closed unmerged 2026-12-19 (GitHub PR state),
  magi-knowledge#220 closed unmerged 2026-11-16, magi-knowledge#222 closed
  unmerged 2026-12-08. Model-selection task: magi-core#756 (opened 2026-12-19).
* Plan base: magi-knowledge#220 head `add40b26b5968851c975bda9d919ae8d556eedcd`.
* Spec base: magi-knowledge main `4ab259105836273b4681a70663e3bff03f4f851f`.
* Closed implementation: magi-core#713 head `4309420c1379250def36d8794070cb8a804c6eef`.
