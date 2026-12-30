# Service map

Cross-repo dependency map for the MAGI microservices. Runtime URLs are resolved
dynamically via the
[service_endpoints](/system/echidna-tables/service-endpoints.md) table, so
callers don't hard-code endpoints.

# Services

| Service | Repo | Role |
|---|---|---|
| [magi-core](magi-core.md) | dogmaai/magi-core | Trading engine: trade loop, LLM orchestration, guard layers. |
| [Gemini AI Studio policy](gemini-ai-studio.md) | dogmaai/magi-core | AI Studio-only generation for Gemini research/analysis; no Vertex fallback. |
| [magi-moomoo](magi-moomoo.md) | dogmaai/magi-moomoo | MooMoo broker integration (account, positions, orders, snapshots). |
| [magi-price-tracker](magi-price-tracker.md) | dogmaai/magi-price-tracker | Realtime price/market-data tracking. |
| [magi-isabel](magi-isabel.md) | dogmaai/magi-core | ISABEL pattern framework (centroids, embeddings). |
| [magi-moni](magi-moni.md) | dogmaai/magi-moni | Monitoring / reporting / alerting. |
| [aka-memory](aka-memory.md) | dogmaai/magi-moni | AKA long-term memory on TIALA + daily GCS backup. |
| [magi-deep-research](magi-deep-research.md) | Devin Automation + `magi-core/scripts/upload-deep-research.mjs` (`dogmaai/magi-deep-research` repo deleted 2026-10-07) | Weekday daily Deep Research brief via Devin Automation. |
| [magi-model-health-check](magi-model-health-check.md) | `dogmaai/magi-core` (`magi-llm-health-monitor` Cloud Run job, `health-monitor.js` — no standalone repo) | Periodic provider/model health checks. |
| [magi-outcome-analyzer](magi-outcome-analyzer.md) (**proposed**) | `dogmaai/magi-core` (proposed Cloud Run job, **not implemented**) | PROPOSED: a single human-facing trade-outcome analyzer (generic WIN/LOSE patterns + causal analysis) to replace `magi-gemini-analyzer` at cutover. Model not selected. |
| [plm-lifecycle-watch](plm-lifecycle-watch.md) | `dogmaai/magi-moni` (`/monitor/plm-lifecycle` endpoint, `lib/plm-lifecycle.js`) | PLM API update/deprecation watch: model-list presence, served-model drift, docs notices, Ollama version. |
| [magi-watchdog](magi-watchdog.md) | `dogmaai/magi-core` (`magi-watchdog` Cloud Run job, `watchdog.js`) | Daily trade-activity monitor: system stop vs guard/HOLD outcome on NYSE trading days. |

# Retired

| Service | Repo | Note |
|---|---|---|
| central-dogma | dogmaai/central-dogma (archived 2026-07-14) | Former NL gateway hosting ARIEL; role absorbed by magi-moni (AKA-1) + OpenClaw Gateway. Doc retained as `status: deprecated`. |
| [lilith-training](lilith-training.md) | dogmaai/lilith-training (deleted 2026-10-07) | Former LILITH fine-tuning + anti-hallucination DPO pipeline; retired 2026-09 with the LILITH unit; its 18 `asia-southeast1` Cloud Run Jobs and the repo were deleted 2026-10-07. Doc retained as a historical record. |

# Infrastructure

| Service | Repo | Role |
|---|---|---|
| [cloudflare](cloudflare.md) | infra (Cloudflare) | AI Search + R2 Data Catalog mirrors of this spec, Named Tunnels for TIALA services, AI Gateway `default`. |
| [secrets-inventory](secrets-inventory.md) | infra (GCP Secret Manager, Grafana, Cloudflare, GitHub) | Ledger of the Grafana Cloud / Cloudflare / GitHub / GCP tokens: canonical name, scopes, source of truth, usage sites, rotation owner. |
| [hermes-observability](hermes-observability.md) | dogmaai/magi-core (`grafana/`) | Grafana Cloud dashboard `magi-hermes-intelligence` — HERMES health, freshness, output and per-run failure telemetry. |
| [tiala-host](tiala-host.md) | infra (TIALA Mac mini M4) | Launchd job inventory of the always-on TIALA host — bridge, OpenClaw, memory backups, observability, Devin worker; 2026-10-22 cleanup record; Ollama stopped and the external SSD moved to CHERUBIM on 2026-12-30. |
| [cherubim-host](cherubim-host.md) | infra (CHERUBIM MacBook Air) | Canonical logical naming for the MacBook Air connected to TIALA; development machine from 2026-12-29; holds the external SSD and a loopback-only Ollama from 2026-12-30; no MAGI runtime role. |
| magi-vpc private bridge path | infra (GCP VPC + GCE + WireGuard) | Direct VPC Egress → `bridge-gw` VM → WireGuard to TIALA — the preferred [magi-moomoo](magi-moomoo.md) bridge route since 2026-09 (Cloudflare tunnel retained as fallback; see magi-moomoo.md#bridge-routing). |

# Data backbone

All services read/write ECHIDNA (`magi_core` BigQuery). See
[echidna-tables](/system/echidna-tables/).

# Contamination note

The arrows into LILITH were deliberately narrow: the retired `lilith-training`
pipeline read **only** the [_lilith_safe/](/_lilith_safe/) tree of this bundle
(enforced by `lilith_safe_loader.py`), never the services or tables in this
`system/` tree. The boundary is retained as the historical specification of the
retired line.
