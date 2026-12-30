---
type: Service
title: TIALA host (Mac mini) — launchd job inventory
description: The always-on TIALA Mac mini's launchd job inventory after the 2026-10-22 cleanup — active bridge/OpenClaw/observability agents, the Ollama agents stopped on 2026-12-30 when the external SSD moved to CHERUBIM, OpenClaw cron jobs, the jobs disabled that day, the netdata log fix, the 2026-11-08 OpenClaw Gateway outage, OpenClaw paired devices, the 2026-11-21 disk cleanup, and open security/maintenance items.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-30T00:40:00Z }
stale_after: 2027-01-22T09:30:00Z
tags: [service, infra, tiala, launchd, ollama, openclaw, netdata, tailscale, disk]
repo: infra (TIALA Mac mini M4)
---

# Overview

This doc exists separately from [aka-memory](aka-memory.md) because that is a
human-verified stable doc about AKA's memory pipeline, while the TIALA host
inventory is cross-cutting: the moomoo broker bridge, Ollama, OpenClaw,
observability and the Devin worker all live on the same box.

**TIALA** — Mac mini M4 (16 GB), desktop user session (launchd `gui`
domain), timezone JST, reachable over the tailnet, 24/7. Hostnames,
tailnet IPs and absolute paths are intentionally not recorded here —
they live in the private record (dogmaai/magi-core#662). There is **no
user crontab**; all scheduled work runs through user LaunchAgents
plus OpenClaw's own cron. All facts below were
verified on the host on 2026-10-22.

**gcloud on TIALA**: a local Google Cloud SDK (561.0.0) plus Homebrew
`gcloud`/`bq` shims exist, but `gcloud` is **not on the launchd PATH**,
so launchd-run scripts that call `gcloud` fail (this is what killed
`local.vix-collector`). `gcloud auth list`: active account
`aka-agent@screen-share-459802.iam.gserviceaccount.com` (service-account
key stored on TIALA; project roles `bigquery.dataViewer`,
`bigquery.jobUser`, `cloudscheduler.viewer`, `logging.viewer`,
`run.viewer`, `secretmanager.secretAccessor`), also configured
`aka-mac-mini@…` (`bigquery.dataViewer`/`jobUser`,
`cloudscheduler.jobRunner`, `run.invoker`, `secretAccessor`) and
`jun@dogma.jp`. See [secrets-inventory](secrets-inventory.md) for the
ledger entries.

**Role from 2026-12-29 (Jun's direction; recorded by claude/cloud, not
human-verified).** Jun, in Claude Duet on 2026-12-29 23:11 UTC: development
happens on [CHERUBIM](cherubim-host.md), not on TIALA, and TIALA should run
as little as possible ("TIALAはできる限り起動させたくない"); OpenD work stays
on TIALA ("OpenDのことはTIALA"). Do not add new work or resident agents to
TIALA. On 2026-12-30 Ollama was stopped on TIALA and the external SSD was
moved to CHERUBIM — see *SSD move and Ollama shutdown (2026-12-30)* below.

# Active launchd jobs

State after the 2026-10-22 cleanup (all user LaunchAgents under
`gui/501`, loaded and running unless noted). Plist file paths and
program paths are host-local and intentionally not recorded here.

| Label | Schedule | Role | OKF doc |
|---|---|---|---|
| `com.magi.bridge` | RunAtLoad + KeepAlive watchdog | Watchdog for the moomoo bridge + `magi-bridge` cloudflared tunnel (`bridge.khaos.company`); sources an injected `MOOMOO_BRIDGE_AUTH_TOKEN` env file | [magi-moomoo](magi-moomoo.md), [cloudflare](cloudflare.md) §3 |
| `com.magi.ollama.cloudflared` | RunAtLoad | **Stopped 2026-12-30** (Jun, on the host): booted out and the plist moved to the launchd disabled dir (host-local), not deleted. Named Tunnel `magi-ollama` → `ollama.khaos.company` — was to be removed (BOREAS retired 2026-12-08); on 2026-12-30 Jun decided to **keep** the tunnel and DNS record while they cost nothing, for future local use (see *Local LLM retirement* below) | [cloudflare](cloudflare.md) §3 |
| `com.magi.openclaw.cloudflared` | RunAtLoad | Named Tunnel `magi-openclaw` → `openclaw.khaos.company`. **Retired 2026-11-16** (Jun): LaunchAgent booted out and moved to `LaunchAgents.disabled`; DNS record and tunnel deleted in Cloudflare; the tunnel token secret disabled. Restoring requires a new tunnel | [cloudflare](cloudflare.md) §3 |
| `com.magi.ollama-auth-proxy` | RunAtLoad | **Stopped 2026-12-30** (Jun, on the host): booted out and the plist moved to the launchd disabled dir (host-local), not deleted. Was **to be removed** (BOREAS retired 2026-12-08; see *Local LLM retirement* below). Bearer-auth enforcement (`OLLAMA_AUTH_TOKEN` injected env file) in front of raw Ollama | [cloudflare](cloudflare.md), [secrets-inventory](secrets-inventory.md) |
| `local.ollama-proxy` | RunAtLoad | **Stopped 2026-12-30** (Jun, on the host): booted out and the plist moved to the launchd disabled dir (host-local), not deleted. The local Host-rewrite proxy in front of Ollama — **no auth**; never in the tunnel path | [cloudflare](cloudflare.md) |
| `local.ollama-env` | at login | **Stopped 2026-12-30** (Jun, on the host): booted out and the plist moved to the launchd disabled dir (host-local), not deleted. `launchctl setenv` for Ollama host env (`OLLAMA_CONTEXT_LENGTH`, `OLLAMA_KEEP_ALIVE=3h` since 2026-11-21) — host tuning | — |
| `local.ollama-warmup` | Mon–Fri 23:25 JST (14:25 UTC) | **Stopped 2026-12-30** (Jun, on the host): booted out and the plist moved to the launchd disabled dir (host-local), not deleted. Was **to be removed** (BOREAS retired 2026-12-08). Loopback warm-up ping to `ministral-3:8b-ctx32k` before the post-open (9:30 ET) surge-detector secondary launch, so the day's first call is warm — keep-alive can't span the overnight gap — added 2026-11-21 (devin/cli, Jun-approved; magi-core#724). Under US DST it fires 22:25 JST (see *Open items*) | [boreas](../plm-units/boreas.md) |
| `local.tailscale-funnel` | — | **Disabled 2026-10-23** (unauthenticated publication remediated — see [cloudflare](cloudflare.md); details in magi-core#659) | [cloudflare](cloudflare.md), [aka-memory](aka-memory.md) |
| `ai.openclaw.gateway` | RunAtLoad | OpenClaw Gateway (listener port/bind omitted under the public-repo writing rules; host-private details belong in magi-core#662), config `openclaw.json` in the OpenClaw state dir. **As of 2026-11-09** (observed on host): the OpenClaw CLI reports **v2026.11.1** (`4ffdd20`; `openclaw --version` returned v2026.6.1 `2e08f0f` on 2026-11-08 ~17:25 JST during the incident diagnosis) and the service command is Homebrew **`node`** (unversioned formula; the CLI resolved it to 26.12.1) with `--max-old-space-size=8192` — the explicit `node@22` path is gone (node@22 22.23.4 is still installed but unused by the Gateway). The version of the running Gateway process itself was not queried separately. History: `node@22` 22.23.4 from 2026-10-27 (was 22.22.0). `gateway.mode` must stay `local` — see *Incident 2026-11-08* below. Models (Jun 2026-10-27; not re-verified on 2026-11-09): primary `google/gemini-3.8-flash`, fallback `google/gemini-3.5-flash-lite` — replaced primary `sakana/fugu` (Sakana retired) and fallback `google/gemini-2.5-flash` (2.5 series being shut down); the `sakana` provider block is removed from `openclaw.json` and the agent `models.json` | [aka-memory](aka-memory.md), [cloudflare](cloudflare.md) |
| `com.openclaw.gcs-memory-sync` | daily 21:00 JST | AKA memory backup → `gs://screen-share-459802-memory`; last run 2026-10-21 21:00:11 JST ok (86 objects) | [aka-memory](aka-memory.md) |
| `com.openclaw.memory-sync` | daily 22:30 JST | AKA memory backup → SSD + Drive. **Known problem**: launchd rsync to the external SSD fails `Operation not permitted` (macOS TCC); ends `status=1` — see [aka-memory](aka-memory.md) | [aka-memory](aka-memory.md) |
| `local.ttyd` | RunAtLoad | The web terminal — **stopped 2026-11-16** (Jun-approved; booted out and moved to `LaunchAgents.disabled`, plist tightened to 600). Was loopback-only since 2026-10-23 and tailnet-only via `tailscale serve` | [aka-memory](aka-memory.md) |
| `ai.devin.worker` | RunAtLoad | Devin worker (`--outpost=my-outpost`); log on host | — |
| `homebrew.mxcl.netdata` | RunAtLoad | Host metrics — see Observability | — |
| `com.magi.alloy` | RunAtLoad + KeepAlive on crash | Grafana Alloy — `prometheus.exporter.unix` host metrics, remote-written to Hosted Metrics (stack `aka`); token + endpoint user live in a host-local env file, never in the repo. Templates in magi-moomoo `scripts/` (`alloy/config.alloy`, `start-alloy.sh`, `com.magi.alloy.plist`, `install-alloy-launchagent.sh`, `alloy/magi-alloy.newsyslog.conf`). Installed via `brew tap grafana/grafana` + `brew pin alloy`; running since 2026-10-26 — `job="tiala-host"` series confirmed live in `grafanacloud-aka-prom` | [secrets-inventory](secrets-inventory.md) |

Ollama's historical consumer on this box was TIARA, which is **legacy**;
the current consumer is **BOREAS only** — [ADAM](/system/plm-units/adam.md)
(Ollama `qwen2.5:7b`) was retired on 2026-11-16 (Jun's decision). Its
model was removed from the SSD on 2026-11-21 (`ollama rm qwen2.5:7b`,
Jun), and `OLLAMA_KEEP_ALIVE=3h` was applied on 2026-11-21 (devin/cli,
Jun-approved in magi-core#724) via the `local.ollama-env` LaunchAgent so
BOREAS's model stays resident through trading hours
(see *Open items*). Access stays via the authenticated
`magi-ollama` Named Tunnel (see [aka-memory](aka-memory.md)).
**Since 2026-12-30 Ollama does not run on TIALA** (the Ollama app and all
five Ollama agents above are stopped) and the external SSD that held the
weights is attached to [CHERUBIM](cherubim-host.md); see
*SSD move and Ollama shutdown (2026-12-30)*.

# OpenClaw cron jobs

Not launchd — `openclaw cron list` (all status ok on 2026-10-22, matching
[aka-memory](aka-memory.md); **2026-11-13: all three disabled with errors**, see
[status 2026-11-13](#status-2026-11-13-read-only-check)):

| Cron | Schedule (JST) | Role |
|---|---|---|
| `save-daily-chat-log` | 21:45 | Writes `memory/chat_logs/YYYY-MM-DD_chat.md` |
| `daily-memory-update` | 22:00 | Appends durable facts to `memory/YYYY-MM-DD.md` |
| `546ad7e7` | 23:00 (`0 14 * * *` UTC) | Runs `sync-memory-backup.sh` — before the 2026-12-30 SSD move, the SSD leg **succeeded** under this context (TCC-granted), unlike the 22:30 launchd run. 2026-11-13: the grant is tied to the Gateway's node binary path, so the 2026-11-09 switch to Homebrew `node` 26.12.1 needed a new removable-volume grant (Jun approved it 10:01 JST); a `brew upgrade node` would require it again |

# Disabled 2026-10-22

Method (approved by Jun in-session 2026-10-22 — "推奨行動でいいから対応してほしい" —
executed by Devin CLI): `launchctl bootout gui/501/<label>`, then the
plist archived under the launchd disabled dir (host-local).
Restore: re-add the plist + `launchctl bootstrap` — details in
magi-core#659.

| Label | Reason | Date | Approved by |
|---|---|---|---|
| `com.magi.opend-tunnel` | `RunAtLoad` job ran `start-opend-tunnel.sh`: `opend-proxy.py` plus an ngrok tunnel, and **INSERTed the ngrok URL into `magi_core.service_endpoints` as `service='opend-proxy'` on every login**, conflicting with the spec (opend-proxy = `bridge.khaos.company` via `register-tunnel.py`). magi-moomoo resolves the latest `updated_at` row, so a stale ngrok row could hijack the Cloudflare fallback leg. Latest row is now `https://bridge.khaos.company` (2026-10-17 23:37:08+00); fallback healthy (real `private->cloudflare fallback` 2026-10-21 13:31 UTC resolved correctly); **no DB change made**. | 2026-10-22 | Jun (in-session) |
| `local.vix-collector` | Every 900 s ran `magi-intel/vix-collector.mjs` → Yahoo ^VIX → POST `magi-query-api…/api/market-indicators`. Failed every run (`gcloud: command not found` — launchd PATH lacks the SDK) and the target Cloud Run service `magi-query-api` **no longer exists**. VIX aggregation is specified as deterministic inside `magi-isabel-cache` ([plm-units/index](/system/plm-units/index.md), [oracle](/system/plm-units/oracle.md)). | 2026-10-22 | Jun (in-session) |
| `com.magi.hermes` | Daily 14:00 `magi-intel/collect-intelligence.mjs`: Brave news → Ollama `ariel:latest` → POST to the same dead `magi-query-api` (last exit 78). `ariel:latest` is gone from Ollama. Canonical HERMES is Cloud Run `magi-hermes-refresh` ([magi-core](magi-core.md), [hermes-observability](hermes-observability.md)). The archived plist contains plaintext tokens — see open items and the private record. | 2026-10-22 | Jun (in-session) |
| `com.magi.telegram-bot` | `magi-telegram-bot/bot.js` (KeepAlive) referenced the deleted `magi-stg` Cloud Run URL and Ollama `qwen3.5:9b` (no longer deployed); `bot.log` full of request errors. AKA Telegram surface is OpenClaw / [magi-moni](magi-moni.md). | 2026-10-22 | Jun (in-session) |
| `com.magi.openclaw-funnel` | A second Tailscale Funnel publication for the OpenClaw gateway could never start — the host's HTTPS funnel listener was already owned by `local.tailscale-funnel`. OpenClaw public ingress is the `magi-openclaw` Named Tunnel. | 2026-10-22 | Jun (in-session) |
| `com.magi.moomoo-bridge` | Earlier bridge implementation, superseded by `com.magi.bridge`. Disabled **before** this session. | 2026-10-18 | Jun (pre-session) |

# Observability — netdata fix (2026-10-22)

`homebrew.mxcl.netdata` had died repeatedly (`LastExitStatus 6`):
`collector.log` had grown to **~40 GB** (root volume 52% used, 11 GiB free)
because `apps.plugin` — which cannot read other users' task info on macOS
without root — logged ~25 lines/s of `Failed to get task info for PID N`
(1,981 of the last 2,000 lines were `comm=apps.plugin`).

Fix applied 2026-10-22: `apps.plugin` disabled in the netdata config dir
(`netdata.conf` backed up first, `[plugins] apps = no` appended);
`collector.log` truncated in place; `launchctl kickstart -k
gui/501/homebrew.mxcl.netdata`. After: root volume 20% used / 49 GiB free,
netdata serving again (HTTP 200), `collector.log` ~22 KB and quiet.
Rotation added via `newsyslog.d` (passwordless sudo): the four netdata
logs at 102,400 KB × 3 generations, bzip2 (`J` flag);
`newsyslog -nv -f` parses clean.

# Observability — Grafana Alloy (2026-10-26, draft)

`prometheus.exporter.unix` (the Alloy-embedded node exporter) collects
host metrics — per magi-core#667, NOT a netdata scrape (netdata emits no
node_* series and is slated for removal in the same issue). Live check
2026-10-26: `node_filesystem_*`, `node_cpu_seconds_total`, `node_memory_*`,
`node_load*`, `node_network_*` and `node_disk_*` all reach
`grafanacloud-aka-prom` as `job="tiala-host"` — darwin collector
coverage is partial but sufficient (filesystem for the disk alert,
cpu/memory/load/network present). A `com.magi.alloy` LaunchAgent
remote-writes to Grafana Cloud Hosted Metrics (stack `aka`) — the
"Alloy" leg whose token (`GRAFANA_ALLOY_REMOTE_WRITE_TOKEN`,
`metrics:write` only) is registered in
[secrets-inventory](secrets-inventory.md). Layout (Jun-approved
2026-10-26): templates in magi-moomoo `scripts/` (`alloy/config.alloy`,
`com.magi.alloy.plist`, `install-alloy-launchagent.sh`, `start-alloy.sh`,
`alloy/magi-alloy.newsyslog.conf`); installed with the official tap
(`brew tap grafana/grafana` -> `brew install grafana/grafana/alloy` ->
`brew pin alloy`); the token and Hosted Metrics instance ID live only in
a host-local credential env file (mode 600; path in the private record),
pulled into the brew wrapper via a shim env file. The remote-write
basic_auth username is the Hosted Metrics instance ID, not the stack ID.
Logs go to the host's user log dir (path in the private record) and are
rotated by newsyslog: after rotation newsyslog SIGTERMs the agent and
KeepAlive restarts it so the new process reopens the fresh file — plain
rename rotation would leave the running process writing to the moved
inode (same gap as #93).

Provenance: the running agent was installed from the magi-moomoo#97
branch layout before that PR merged (2026-10-26); re-verify parity with
merged `main` (or re-run the installer) — pending Jun's timing.

Alerts for the agent itself (it exits 0 — no restart loop — on missing
config): `tiala-alloy-metrics-stale` (no `job="tiala-host"` samples for
15m) and `tiala-disk-usage-high` (root filesystem >=85%) are provisioned
in the Grafana `magi` folder by magi-core `grafana/provision-tiala-alerts.mjs`;
Telegram ALERT delivery for the same two conditions comes from the
`magi-tiala-host-monitor` Cloud Run job (15-min schedule, state in
[tiala_host_checks](/system/echidna-tables/tiala-host-checks.md)) — Grafana routing itself only has the
GCP-Alerts-email receiver today (magi-core#669).

# Incident 2026-11-08 — OpenClaw Gateway down (`openclaw.khaos.company` 502)

Observed on the host by Jun with Claude (2026-11-08 / 11-09); root cause
traced by a local CLI agent from the config audit log. Read-only
investigation except the one recovery write noted below.

| Time (JST) | Event |
|---|---|
| 17:20:25 | `gateway.mode` written `local` → `remote`. Config audit: `event=config.write`, `source=macos-openclaw-config-file`, writer = the OpenClaw macOS app (`/Applications/OpenClaw.app`), no device id (direct file write, not a WS/RPC client), `suspicious=[]`. |
| 17:20:26 | Gateway hot-reload detected the change (`meta.lastTouchedVersion, meta.lastTouchedAt, gateway.mode`) → SIGUSR1 → full process restart. |
| 17:20:29 → 17:29 | Every launchd restart (~10.6 s apart) exited **78** with `Gateway start blocked: set gateway.mode=local (current: remote) or pass --allow-unconfigured.` Gateway port not listening. `openclaw config validate` still reported the file valid (the value, not the schema, blocks start). |
| from 17:21:37 | `magi-openclaw` cloudflared stayed healthy and logged `dial tcp <origin>: connect: connection refused` (origin = the local Gateway) → Cloudflare 502 for `/` and `/health`. |
| 17:29:03 | Recovery (Jun-approved): `openclaw config set gateway.mode local` — the value in the `.bak` copy. No other config, channel, cron, model or LaunchAgent change. Gateway came back; local and public `/health` → `{"ok":true,"status":"live"}` HTTP 200. |

Notes:

* **Probable trigger (not proven)**: the macOS app's connection screen
  offers *Remote connection* (gateway token, SSH tunnel / Direct ws/wss);
  choosing Remote on TIALA — where the Gateway runs locally — writes
  `gateway.mode=remote`. Two Gateway SIGTERMs at 17:19:31 / 17:19:44 and
  the app's Sparkle updater were active just before; what made the app
  write the value is not recorded in the Gateway logs. Rule: on TIALA the
  app stays on the local Gateway; Remote is only for a different client
  machine.
* **No paired device was involved**: the three Devin Discord devices were
  approved 20–39 min after the write; a Devin connection at 17:15 had been
  rejected as not-paired. Devin's own operation log for 17:10–17:30 shows
  no config write.
* **Diagnostics gap**: the LaunchAgent sends stderr to `/dev/null`, so the
  start-blocked message never reached a log file; it was only visible by
  running the service command once in the foreground.

# OpenClaw paired devices (2026-11-09)

After the incident, `openclaw devices list` (Device IDs shortened here):
`Devin Discord migration` (`32fa40a9…`, operator — read/write/admin,
approved by Jun 2026-11-08 17:42 JST; this is the operator device of
[discord-migration](discord-migration.md) step 7), `JunのMac mini`
(`2c37b6ea…`, node), `cli` (`06d7b04c…`, operator incl. approvals /
pairing / talk.secrets, since 2026-07-30). Two further operator devices
named `Devin Discord config write` (approved by Jun 17:57 / 17:59 JST on
2026-11-08) were removed by Jun with `openclaw devices remove` on
2026-11-09. Never use `openclaw devices clear` (drops every pairing).

# Status 2026-11-13 (read-only check)

Recorded by claude/cloud from a read-only check run by the TIALA Claude CLI on
2026-11-13 (no configuration, restart or deletion). Not human-verified.

* **OpenClaw Gateway**: running continuously since 2026-11-08 18:21 JST;
  CLI v2026.11.1, `gateway.mode=local`. Its log now carries Gateway errors
  (the 4004 below), so the "stderr discarded" items here may be stale — the
  LaunchAgent's `StandardErrorPath` was not re-read; re-check before closing.
* **Telegram channel**: disabled by the TIALA CLI on Jun's decision at
  2026-11-13 09:28 JST (config hot reload; Gateway not restarted). OpenClaw
  therefore has no working chat channel until gate 7's Discord recovery; the
  authenticated browser interface remains the recovery path.
* **Discord channel** (`aka` application): stopped from 2026-11-12 17:08 JST
  on close code 4004 (invalid token) until Jun re-issued `aka`'s token; after
  a Jun-approved Gateway restart at 2026-11-13 09:36 JST it is connected and
  answered Jun's DM (`/help`, conversation). See
  [discord-migration](discord-migration.md) gates 7–8.
* **OpenClaw cron**: `save-daily-chat-log`, `daily-memory-update` and
  `546ad7e7` (memory backup report) failed daily from about 2026-10-27
  (scheduled model not allowed by the agent model policy) and have been
  disabled since 2026-11-08. Consequences: the chat-log/memory writers have
  not run since about 2026-10-26, and the cron-run SSD/Drive backup leg has
  not run since 2026-11-08 (the launchd GCS leg is separate). Model IDs are a
  gate-7 decision for Jun.
* **netdata**: `launchctl list` shows last exit status -6 again (possible
  recurrence of the 2026-10-22 issue; not investigated).
* **macOS OpenClaw app**: v2026.3.28 fails to connect every 30 s with a
  protocol mismatch against the v2026.11.1 Gateway (app update pending).
* **Ollama / tunnel**: BOREAS `502`s coincide with model cold loads and
  simultaneous drops of all `magi-ollama` tunnel connections — the
  2026-11-21 host check (magi-core#724) found the model loads fine but
  all edge connections die mid-request during cold-load stalls (swap
  nearly full on the 16 GB host; keep-alive was 5 min then, `3h` since
  2026-11-21). Also on 2026-11-21 (devin/cli, Jun-approved) the
  `magi-ollama` tunnel transport was switched QUIC → HTTP/2 and
  cloudflared updated to 2026.11.1 — mitigations for the mid-request
  UDP-path drops; ADAM `524`s are long prompts whose first
  byte exceeds the edge timeout. Hypotheses only; remedies are Jun's (host)
  and an independently reviewed magi-core change (inference path).

# Changes 2026-11-13 (Jun-approved, TIALA Claude CLI)

Recorded by claude/cloud; not human-verified. Each step was backed up first.

* **Model policy**: `agents.defaults.modelPolicy.allow` now lists
  `google/gemini-3.8-flash` and `google/gemini-3.5-flash-lite` (the primary
  and fallback, previously outside the allow list, which only gates scheduled
  runs and `/model` selection), `anthropic/claude-sonnet-5-5` (target of the
  `sonnet` alias), `anthropic/claude-haiku-4-5-20251001` and
  `google/gemini-3.1-pro-preview`. `google/gemini-2.5-flash` and
  `anthropic/claude-sonnet-5` were removed (no remaining use; the "2.5 series
  being shut down" note above was not re-verified).
* **OpenClaw cron**: `save-daily-chat-log`, `daily-memory-update` and
  `546ad7e7` are bound to `google/gemini-3.8-flash` with an explicit inference
  account (cron runs without a binding were rejected) and announce to Jun's
  Discord DM instead of Telegram; `save-daily-chat-log` runs in an isolated
  session. `546ad7e7` passed a manual run at 10:07 JST (SSD and Drive copies
  verified by checksum, `status=0`, report delivered) and was re-enabled;
  the other two are re-enabled only after Jun's go-ahead and are checked at
  their scheduled times. Update: `save-daily-chat-log` was disabled again
  the same morning because its runner cannot read OpenClaw 2026.11.1's SQLite
  transcript store (see [aka-memory](aka-memory.md)); `daily-memory-update`
  was disabled with it.
* **`aka` Discord actions minimized** (10:19 JST): `channels.discord.actions`
  enables only the `messages` and `reactions` groups (channel/category,
  thread, pin, search, role, moderation, event and upload-of-emoji/sticker
  actions disabled); Jun's DM still answered afterwards. `upload-file`,
  `read`, `broadcast` and `emoji-list` remain because they belong to those
  groups.
* **Memory Dreaming disabled**: the `memory-core` plugin's dreaming job
  (auto-created with OpenClaw 2026.11.1) rewrites `MEMORY.md` in its deep
  phase, which [aka-memory](aka-memory.md) forbids for scheduled turns. It
  had never succeeded (`MEMORY.md` untouched since 2026-09-10). Disabled with
  `plugins.entries.memory-core.config.dreaming.enabled=false`, which removed
  the managed job; it did not reappear after a plugin reload.

# Disk cleanup 2026-11-21

Recorded by claude/cloud from command output that Jun relayed from `aka`
(OpenClaw) and a Devin CLI session on TIALA. Not human-verified.

**Trigger**: root-volume free space had dropped to 34 GiB of 228 GiB
(about 85% by the `tiala-disk-usage-high` formula, `1 - avail/size`;
`df`'s `Capacity` column showed 32% because it measures only the sealed
system snapshot volume, so it is not a usable signal on this host).
After the 2026-10-22 netdata fix the volume had 49 GiB free.

| Time (JST / ET) | Actor | Action | Freed |
|---|---|---|---|
| 2026-11-21 ~10:50 / 2026-11-20 ~20:50 | `aka` (reported after execution, not pre-approved) | `npm cache clean --force`, `~/Library/Caches/pip`, `uv cache clean`, `brew cleanup` | ~5 GiB |
| 2026-11-21 11:11 / 2026-11-20 21:11 | Devin CLI | `brew install rsync` (3.5.2, plus deps `xxhash`, `popt`, `libidn2`, `libunistring`) — the stock `openrsync` lacked `--info=progress2`; not explicitly approved | — |
| 2026-11-21 11:16 / 2026-11-20 21:16 | Devin CLI, Jun-approved | HuggingFace cache (`~/.cache/huggingface`, ~28 GiB of local model weights) copied to the external SSD (HFS+), verified with an `rsync -n --delete` dry run (no diff) and a broken-symlink check, original replaced by a symlink to the SSD copy, original removed | ~28 GiB |
| 2026-11-21 ~11:20 / 2026-11-20 ~21:20 | Devin CLI, Jun-approved | OpenD log files older than 14 days deleted (`~/.com.moomoo.OpenD/Log` 5.6 GiB → 623 MiB); OpenD process stayed up (US market closed) | ~5 GiB |

**After**: 67 GiB free (~71% used). Checks at the time: Homebrew `node`
still 26.12.1 (formula revision `_1`; its keg was not touched by the
rsync install), `ai.openclaw.gateway` `state = running`. The `brew
cleanup` at ~10:52 JST only removed old kegs (xz, sqlite, readline, libuv
directories show that mtime). Not freed or left alone on purpose:
`~/Library/Application Support/Claude` (~11 GiB, Claude desktop app data
used by the device bridge) and `~/Library/Caches/ai.openclaw.mac`
(~2.8 GiB, Gateway impact unknown). Remaining large consumers: the rest of
`~/Library/Caches` (~10 GiB), `/opt/homebrew` (~6.7 GiB), `~/.openclaw`
(~5.3 GiB). The three local snapshots are `com.apple.os.update-*` (not
Time Machine) — leave them.

# Open items (NEEDS_JUN_DECISION)

* **ADAM retired 2026-11-16** (Jun's decision; [adam.md](/system/plm-units/adam.md)):
  host follow-ups **done 2026-11-21** — `ollama rm qwen2.5:7b` (Jun;
  `ministral-3:8b-ctx32k` and its `ministral-3:8b` base tag stay), and
  `OLLAMA_KEEP_ALIVE` raised to `3h` (devin/cli, Jun-approved in
  magi-core#724) so BOREAS's model stays resident through
  trading hours (was 5 min; cold loads caused the 502s noted in
  *Status 2026-11-13*).
* **`local.ollama-warmup` DST adjustment — no longer needed** (the agent
  was stopped on 2026-12-30; kept for history): when US
  daylight saving starts (market open becomes 13:30 UTC = 22:30 JST),
  move the weekday fire time from 23:25 JST to **22:25 JST**
  (13:25 UTC). Symmetric revert applies at DST end (2027-11-07).
* **OpenClaw Gateway stderr discarded**: `ai.openclaw.gateway` has
  `StandardErrorPath=/dev/null` — start-up failures (such as the
  2026-11-08 `gateway.mode` block) leave no log. Redirect to a file
  (LaunchAgent change — Jun's).
* **cloudflared outdated**: 2026-11-08 warning
  `version 2026.10.3 is outdated … 2026.10.7` (2026.11.0 current on
  2026-11-16); the `magi-openclaw` tunnel itself was retired on 2026-11-16.
* **Gateway on an unversioned Node formula**: since the 2026-11-09
  observation the service command uses Homebrew `node` (not a versioned
  formula), so a routine `brew upgrade` can change the Gateway's Node major
  version. Pinning back to `node@22` is not an option as-is: the OpenClaw
  v2026.11.1 CLI rejected `node@22` (`current Node failed runtime
  admission`) and retried on `node`. Whether to pin a newer versioned
  formula, and which, is Jun's decision.

* **HuggingFace cache depends on the external SSD** (2026-11-21):
  `~/.cache/huggingface` is a symlink to the SSD copy. With the SSD
  unmounted the link dangles; HuggingFace-based tools fail, or may replace
  the link with a real directory and re-download onto the root volume.
  Keep the SSD mounted; re-check the link after any SSD/volume change.
  **2026-12-30: the SSD was moved to CHERUBIM**, so on TIALA this link is
  expected to dangle now (not re-checked on the host). Whether to remove
  the link on TIALA, and whether anything on TIALA still needs the
  HuggingFace cache, is Jun's decision.
* **OpenD log growth** (corrected 2026-12-30 from TIALA measurement relayed by
  Jun; previously misstated as ~5 GiB per 14 days / ~10 GiB/month by confusing
  the ~5 GiB cumulative pre-14-day deletion on 2026-11-21 with the 14-day
  remainder): under `~/.com.moomoo.OpenD/Log`, with no automatic deletion. On
  2026-11-21 the remaining 14-day window was 623 MiB (~44.5 MiB/day); by
  2026-12-30 (39 days later) the directory totaled 1.25 GiB (`1.3G`, +~660 MiB
  net, ~17 MiB/day / ~0.5 GiB/month average). Individual `FutuOpenD_*.ftlog`
  files roll at 7.0 MB roughly every 3–4 h (~40–50 MB/day or ~1.2–1.5 GB/month
  on continuous trading days), alongside occasional `FTGatewayGui_*.log` (up to
  14–19 MB per launch) and `py_*.log` files. Whether to add a scheduled prune
  (for example a LaunchAgent deleting files older than N days, run outside US
  market hours) remains Jun's decision.
* **netdata stopped** (2026-11-21): `brew services list` shows
  `netdata` as `other` and no netdata process is running; every file in
  its log dir was last written 2026-10-22, so the -6 exit seen on
  2026-11-13 was likely never recovered. Host metrics and the disk alert
  come from Alloy (magi-core#667 already slated netdata for removal).
  Repair or retire — Jun's decision.
* **Host changes by agents without prior approval** (2026-11-21): `aka`
  ran the cache cleanup and reported afterwards; Devin installed `rsync`
  via Homebrew unasked. Both harmless this time, but a `brew install` can
  upgrade dependencies (see the unversioned-`node` item). Whether to
  require pre-approval for TIALA mutations by `aka`/Devin is Jun's
  decision.

* **Tailscale Funnel Ollama exposure — remediated 2026-10-23** by
  disabling the Tailscale Funnel publication (LaunchAgent archived); the
  authenticated Named Tunnel path is unaffected; operational details in
  dogmaai/magi-core#659. magi-core additionally hardens `OLLAMA_BASE_URL`
  fail-closed (see dogmaai/magi-core ollama-base-url fail-closed PR).
* **22:30 JST `com.openclaw.memory-sync` TCC failure** (*2026-11-16: the
  23:00 OpenClaw cron `546ad7e7` performs the same backup successfully and
  reports to Jun's Discord DM; retiring this launchd job is pending Jun.
  That success is from before the 2026-12-30 SSD move; since then neither
  run can reach the SSD, and whether the Drive leg still runs is
  unconfirmed — see [aka-memory](aka-memory.md)*): SSD leg fails
  `Operation not permitted` under launchd while the same script succeeds
  under OpenClaw cron at 23:00. Fix needs a GUI Full Disk Access grant —
  Jun-only.
* **TIALA infra split**: host-monitoring assets (Alloy, tunnels,
  launchd templates) keep accumulating in magi-moomoo — a repo whose
  scope is the broker bridge. Extracting a dedicated TIALA-infra
  repository is deferred but recorded as a Jun decision.
* **ttyd credential in plist** (*superseded 2026-11-16: ttyd stopped and
  its LaunchAgent disabled; rotate the credential only if ttyd is ever
  re-enabled*): `local.ttyd` carries a basic-auth
  `user:password` literal inside the LaunchAgent on TIALA; not in Secret
  Manager — a credential-location gap recorded in
  [secrets-inventory](secrets-inventory.md). Partially remediated
  2026-10-23 by Jun: the listener was narrowed to loopback and is
  published tailnet-only via `tailscale serve` (no longer reachable on
  the LAN). Remaining: rotate the credential and register it in Secret
  Manager — Jun's to do.
* **`com.magi.hermes` plaintext tokens**: the archived plist contained
  plaintext `BRAVE_SEARCH_API_KEY` / `TELEGRAM_BOT_TOKEN` /
  `TELEGRAM_CHAT_ID` — **scrubbed 2026-10-23** (values replaced with
  dummy strings; the file stays in the disabled archive). The live
  tokens themselves were not rotated — Jun to decide whether rotation
  is still warranted. Private record: magi-core#659.

# SSD move and Ollama shutdown (2026-12-30, draft)

Recorded by claude/cloud from the terminal output Jun relayed in Claude Duet
on 2026-12-30 — **not human-verified**. Jun's request: "cherubimに移したい
SSDごと" (2026-12-29 23:46 UTC).

* **External SSD moved to [CHERUBIM](cherubim-host.md).** The SSD
  (238 GB, about 45 GB used) held the Ollama model store (about 16 GB:
  `ministral-3:8b-ctx32k`, `ministral-3:8b`, `dolphin3:8b`), the
  HuggingFace cache (about 28 GB), the `lilith` and `clawd-memory`
  directories and other files. TIALA's Ollama model directory had pointed
  at the SSD since 2026-05-04. No files were deleted from the SSD.
* **Copy kept on TIALA**: before the move the SSD's `clawd-memory`
  directory was copied to a backup folder in the TIALA user's home
  (exact path host-local).
* **Ollama stopped on TIALA**: `local.ollama-warmup`, `local.ollama-env`,
  `local.ollama-proxy`, `com.magi.ollama.cloudflared` and
  `com.magi.ollama-auth-proxy` were booted out and their plists moved to
  the launchd disabled dir (not deleted, so they can be restored), and the
  Ollama app was quit. Whether Ollama starts again at login depends on the
  macOS login items, which were not changed.
* **Still running on TIALA**: OpenD, the moomoo bridge and its `magi-bridge`
  tunnel (`com.magi.bridge`) — not part of this change.
* **Effects to expect (not observed)**: anything on TIALA that reads the
  SSD fails or finds a dangling link — the HuggingFace cache link (see
  *Open items*) and the SSD leg of the AKA memory backup
  ([aka-memory](aka-memory.md)). The retired BOREAS job, if it were run,
  could no longer reach Ollama.

# Local inference replacement preparation — PrismML `llama-server` / Ternary Bonsai 2.5 27B (2026-11-25, draft)

> **Superseded 2026-12-08** by Jun's decision to stop running local LLMs on
> TIALA (see *Local LLM retirement* below). Kept for history only; no cutover
> will happen. The `com.magi.llama-server` templates from magi-moomoo#103 and
> the optional `OLLAMA_*` parameters from magi-core#738 have no live user.

Recorded by devin/web — **not human-verified**; no production cutover has
occurred on TIALA yet. TIALA continues to run Ollama (`ministral-3:8b-ctx32k`)
for [BOREAS](/system/plm-units/boreas.md) until live hardware benchmarking
completes.

* **Approved architecture (Option A, Jun 2026-11-25)**: store both the rollback
  model (`ministral-3:8b-ctx32k`) and the candidate **Ternary Bonsai 2.5 27B**
  GGUF on the external SSD, but keep **only one local model resident** in the
  16 GB unified-memory / Metal budget (replacing BOREAS's Ollama runtime with
  PrismML's `llama-server`, because Ollama does not support Bonsai 2.5's
  Hadamard-rotated ternary weights).
* **Merged prep — `dogmaai/magi-core#738`**: added optional `OLLAMA_*` env
  vars in `lib/ollama-params.js` wired into `src/llm.js`
  (`OLLAMA_TEMPERATURE`, `OLLAMA_MAX_TOKENS`, `OLLAMA_TOP_P`, `OLLAMA_TOP_K`,
  `OLLAMA_MIN_P`, `OLLAMA_PRESENCE_PENALTY`, `OLLAMA_THINKING_BUDGET_TOKENS`,
  `OLLAMA_ENABLE_THINKING`, `OLLAMA_REASONING_EFFORT`). All are omitted when
  unset so existing Ollama defaults (`temperature=0.7`, `max_tokens=4096`) stay
  identical; `top_k`, `min_p`, `thinking_budget_tokens`, and
  `chat_template_kwargs` target `llama-server` rather than standard Ollama.
* **Merged prep — `dogmaai/magi-moomoo#103`**:
  * Added `com.magi.llama-server` LaunchAgent templates under
    `scripts/llama-server/` (`com.magi.llama-server.plist`,
    `start-llama-server.sh`, `install-llama-server-launchagent.sh`,
    `magi-llama-server.newsyslog.conf`). Host-specific binary path, external
    SSD model path, and loopback port stay in a host-local mode-600 env file;
    missing config or an unmounted SSD exits `0` (no restart loop under
    `KeepAlive{SuccessfulExit=false}`), while `SIGTERM` from newsyslog exits
    `143` after graceful child shutdown so launchd restarts the server onto the
    fresh log file.
  * Updated `scripts/ollama-auth-proxy.py` to allow unauthenticated
    `GET /health` (including query-string probes) alongside `GET /`, derive
    upstream `Host`/`Origin` dynamically from `OLLAMA_TARGET`, and forward
    streamed chunks with `read1()` (fallback `read()`).
* **Pending (Jun host operations)**: manual TIALA benchmark of `PTQ1_0`
  (memory/swap, tok/s, tool calling, Thinking vs Non-thinking), `SHADOW`
  observation, `deploy.yml` cutover, and a follow-up update to
  [boreas](/system/plm-units/boreas.md) once live.

# Boundary

Host ops inventory — no trading path, no LILITH relevance;
`lilith_safe: false` and never flows into `_lilith_safe/`.

## Discord migration pointer (unverified)

Navigation pointer added 2026-11-08 by devin/web. This concept is draft and this pointer is likewise **not human-verified**;
its inventory still requires live re-verification before retirement work.
**Status 2026-11-13 (recorded by claude/cloud, not human-verified):** MAGI's
own notifications and AKA-1 moved to Discord on 2026-11-12/13 and MAGI's
Telegram secrets are deleted; see the [migration plan's live status](discord-migration.md#live-status-2026-11-13).
OpenClaw's Telegram channel and the TIALA producers described here are gates 7–8 and are **still open**. Host down/disk alerts from `magi-tiala-host-monitor` now go to Discord. This pointer authorizes no configuration change or deletion.

# Local LLM retirement (2026-12-08, draft)

Recorded by claude/cloud — **not human-verified**. Jun decided on 2026-12-08
to stop running local LLMs on TIALA and retired [BOREAS](/system/plm-units/boreas.md),
the last PLM consumer of TIALA's Ollama. The magi-core change removes the
`magi-core-boreas` job and scheduler from `deploy.yml` and deprecates the
`ollama` provider. Host and edge clean-up, all pending Jun as of 2026-12-08 (progress in *Status 2026-12-30* below):

1. GCP: pause `magi-scheduler-boreas` (stops BOREAS immediately).
2. Merge and deploy the magi-core change (magi-core#751). This removes the
   job from `deploy.yml` but does **not** delete the existing job.
3. GCP: delete `magi-scheduler-boreas` and the `magi-core-boreas` job. The job
   still binds `OLLAMA_BASE_URL` / `OLLAMA_AUTH_TOKEN` until it is deleted.
4. magi-moni ([plm-lifecycle-watch](plm-lifecycle-watch.md)): drop
   BOREAS/ollama from `PLM_WATCHLIST`; remove or guard the Ollama version
   check so the remaining providers keep being watched (per review on
   magi-knowledge#256, the check runs unconditionally in magi-moni
   `921b4e5` — not re-read here); and explicitly remove **both**
   `OLLAMA_BASE_URL` and `OLLAMA_AUTH_TOKEN` bindings from the workflow and
   from the deployed service (omitting them from the next deploy does not
   remove an existing binding) (magi-moni#63). **Done 2026-12-23** in
   magi-moni#66 (`62f7fd1`, deployed with `--remove-secrets`; recorded by
   claude/cloud, not human-verified).
5. Secrets: only after steps 3 and 4, delete `OLLAMA_BASE_URL` and
   `OLLAMA_AUTH_TOKEN` and every copy recorded in
   [secrets-inventory](secrets-inventory.md) (locations stay out of this
   document).
6. Cloudflare: delete the `magi-ollama` Named Tunnel and the
   `ollama.khaos.company` DNS record ([cloudflare](cloudflare.md) §3).
   **Superseded 2026-12-30**: Jun decided to keep both while they cost
   nothing (see *Status 2026-12-30* below).
7. TIALA launchd: boot out and remove `com.magi.ollama.cloudflared`,
   `com.magi.ollama-auth-proxy` and `local.ollama-warmup`. Whether to stop
   Ollama itself, `local.ollama-proxy` and `local.ollama-env`, and to delete
   the `ministral-3:8b*` weights from the external SSD, waits until no local
   client is confirmed on the host.

**Status 2026-12-30** (recorded by claude/cloud, not human-verified):
step 1 — Devin reported pausing `magi-scheduler-boreas` on 2026-12-24 (its current state was not re-checked here); step 4 —
done 2026-12-23; step 7 — the three agents were booted out on 2026-12-30,
together with Ollama itself, `local.ollama-proxy` and `local.ollama-env`
(plists moved to the disabled dir, **not removed**); the `ministral-3:8b*`
weights were not deleted — they moved to [CHERUBIM](cherubim-host.md) with
the SSD. Steps 2 and 3 were not re-checked here. Step 6 — not done, by decision: Jun decided on 2026-12-30 (Claude Duet, 00:50 UTC) to **keep** the tunnel and its DNS record as long as they cost nothing, because Jun plans to run LLMs locally again in the future ("コストがかかってなければ構成は残そう、将来的にはローカルでやる"). The Cloudflare API showed `magi-ollama` as `down` and `magi-bridge` as `healthy` that day; billing was not checked (no permission), though Named Tunnels themselves are free.
Still pending Jun: step 5
(delete `OLLAMA_BASE_URL` / `OLLAMA_AUTH_TOKEN`) and whether to delete the archived
plists.

The moomoo bridge, OpenD and the `magi-bridge` tunnel are **not** part of
this retirement. Removing `magi-bridge` is a separate, staged decision
because it is still magi-moomoo's live fallback route
([magi-moomoo](magi-moomoo.md), `BRIDGE_ROUTE_MODE=auto`).
