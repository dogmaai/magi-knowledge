---
type: Service
title: magi-moni
description: Monitoring + admin layer with the AKA-1 natural-language operator bot.
lilith_safe: false
status: stable
generated: { by: devin/cli, at: 2026-10-06T08:00:00Z }
verified: [{ by: human:jun, at: 2026-08-24T11:03:39Z }, { by: devin/local, at: 2026-09-17T00:29:00Z }, { by: human:jun, at: 2026-10-06T05:36:00Z }, { by: human:jun, at: 2026-10-06T08:31:20Z }]
stale_after: 2027-04-04T08:31:20Z
tags: [service, monitoring, reporting, alerts, aka-1]
repo: dogmaai/magi-moni
---

# Overview

The monitoring and administrative layer for MAGI: real-time visibility,
automated performance reporting, and a natural-language operator interface
(**AKA-1**, powered by Gemini `gemini-3.8-flash` with tool-calling into
BigQuery).

AKA-1's LLM is a single provider as of 2026-10-02: the Sakana AI (`fugu`)
caller was removed (the provider entered magi-core `DEPRECATED_PROVIDERS` on
2026-09-17) and the Ollama-on-TIALA fallback (`OLLAMA_BASE_URL` /
`OLLAMA_MODEL=qwen3.5:9b`) was removed — `qwen3.5:9b` is no longer deployed
on TIALA anyway (see log 2026-09-25). `GEMINI_MODEL` overrides the
`gemini-3.8-flash` default, mirroring `magi-core/lib/config.js`. TIALA's
Ollama service itself stays — it still serves the ADAM/BOREAS/TIARA PLM
units via the `magi-ollama` Named Tunnel. Earlier revisions described AKA-1
as "Claude/Gemini"; the implementation never used Claude.

# Key modules

| Module | Role |
|---|---|
| `server.js` | Main app + Telegram bot handler (AKA-1). |
| `index.js` | Pub/Sub ingestion + trade-results buffering (last 100 events). |
| `monitoring/` | System health-check config (SLA 99.9%, P99 latency). |
| `terraform/` | GCP infra-as-code. |
| `lib/tools.js` | AKA-1 tool-calling surface — the tools ported from the archived central-dogma (`unblock_l4`, `trigger_job`, `trigger_optuna`, `query_thoughts`). |
| `lib/policy-engine.js` | Risk-based gatekeeper for admin commands (`confirm_required` → human approval via Telegram), ported from central-dogma. |
| `lib/tiala.js`, `lib/openclaw.js` | TIALA host operations via OpenClaw Gateway tool invocations (replaces the former central-dogma REST client). |

magi-moni absorbed the role of the archived `central-dogma` service
(deprecated 2026-09-13): natural-language operator commands, the ported tool
set and policy engine above, and TIALA control via OpenClaw.

# Reads / surfaces

* [trades](/system/echidna-tables/trades.md), [sessions](/system/echidna-tables/sessions.md), [llm-metrics](/system/echidna-tables/llm-metrics.md).
* L4 warn-only signals — magi-core journals would-be blocks as
  `WARN_ONLY` guard rows in `thoughts` (the designed `l4_probation` state
  table never materialized). See [guard layers](/system/guards/).
* Periodic [gemini-pattern-analysis](/system/echidna-tables/gemini-pattern-analysis.md).

# Notes

* AKA-1 is governed by the MAGI Constitution (forbidden actions; slash commands
  bypass the LLM for direct status/reports).
* [AKA memory](aka-memory.md) is held on TIALA: unlike the stateless Cloud Run
  AKA-1, which reads ECHIDNA, it holds `MEMORY.md` and `memory/*.md`.
* Tech: Node.js, Express, Cloud Run, BigQuery, Pub/Sub, Gemini, Telegram,
  Terraform.

## Discord migration pointer (unverified)

Navigation pointer added 2026-11-08 by devin/web. This section is **outside this concept's existing `verified` records and
has not been verified by human:jun**. It does not modify the verified content
above, which remains the baseline until Jun verifies a replacement.
**Status 2026-11-13 (recorded by claude/cloud, not human-verified):** the
Discord implementation is deployed (magi-core `208e3c5`, magi-moni `4fc17bb`,
2026-11-12) and MAGI's Telegram routes, bindings and secrets are retired; see
the [migration plan's live status](discord-migration.md#live-status-2026-11-13) and
[log.md](../../log.md). AKA-1 runs on the separate MAGI Ops Discord application (signed `/webhook/discord`, guild slash commands, actor-bound confirmation buttons, single instance); the Telegram handler and webhook are removed. The daily/weekly report endpoints post to the Discord webhook but currently have no scheduler caller. **Update 2026-11-16 (Jun's decision 8 in the migration plan):** the `lib/tiala.js` / `lib/openclaw.js` TIALA operations listed above are removed by [magi-moni#60](https://github.com/dogmaai/magi-moni/pull/60) (pending merge and deploy); they had returned 403 since OpenClaw 2026.11.1. Until Jun re-verifies this concept, its Telegram
wording describes the pre-cutover baseline, not current behavior. This pointer
authorizes no schema, guard, trading-mode or LILITH boundary change.

## ADAM retirement pointer (unverified)

Pointer added 2026-11-16 by devin/cli. This section is **outside this
concept's existing `verified` records and has not been verified by
human:jun**. It does not modify the verified content above, which remains
the baseline until Jun verifies a replacement.

The TIALA Ollama service's PLM consumer is now BOREAS alone —
[ADAM](/system/plm-units/adam.md) retired 2026-11-16 (Jun's decision);
TIARA is legacy. The `magi-ollama` Named Tunnel path is unchanged. This
pointer authorizes no schema, guard, trading-mode or LILITH boundary
change.

## TIALA Ollama retirement pointer (unverified)

Pointer added 2026-12-08 by claude/cloud, **not verified by human:jun**; the
verified content above stays the baseline. TIALA's Ollama no longer has a
PLM consumer: [BOREAS](/system/plm-units/boreas.md) was retired on
2026-12-08 (Jun's decision to stop running local LLMs on TIALA). magi-moni
still reads Ollama through [plm-lifecycle-watch](plm-lifecycle-watch.md);
that read (including the Ollama version check, which reportedly runs
unconditionally) and both its `OLLAMA_BASE_URL` and `OLLAMA_AUTH_TOKEN`
bindings must be removed (workflow and deployed service) before the
`magi-ollama` tunnel and either secret are deleted. This pointer authorizes no
schema, guard, trading-mode or LILITH boundary change.

**Update 2026-12-23 (claude/cloud, not human-verified):** done in
[magi-moni#66](https://github.com/dogmaai/magi-moni/pull/66) (merged and
deployed 2026-12-23, `62f7fd1`, revision `magi-moni-00091-lb8`). magi-moni no
longer reads Ollama, and the deploy removed both `OLLAMA_*` bindings with
`--remove-secrets`. The tunnel and secret deletions are still Jun's.

**Update 2026-12-30 (claude/cloud, not human-verified):** Ollama no longer
runs on TIALA (all Ollama agents stopped; the external SSD moved to
[CHERUBIM](cherubim-host.md)), so the "Ollama service itself stays" line
above is out of date. Jun decided to keep the `magi-ollama` tunnel and DNS
record; the secret deletions are still Jun's. See
[tiala-host](tiala-host.md).
