---
type: Service
title: AKA memory (TIALA → GCS / SSD / Drive)
description: AKA's long-term memory on TIALA, how it is written, and its daily backups to gs://screen-share-459802-memory, the external SSD and Google Drive.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-30T00:40:00Z }
verified: { by: human:jun, at: 2026-08-28T11:31:18Z }
stale_after: 2027-02-24T11:31:18Z
tags: [service, aka, tiala, memory, backup, gcs, ssd, drive]
repo: dogmaai/magi-moni
---

# Overview

**AKA** (あか) is the operator-facing agent Jun talks to on Telegram. It runs on
[TIALA](#host) through the OpenClaw Gateway (loopback port — see the
private record) and keeps a
**long-term memory** as Markdown on the host: a single `MEMORY.md` plus dated
notes under `memory/`. That memory is the agent's own accumulated context —
environment facts, standing instructions from Jun, and session notes — and it is
backed up once a day to GCS, to TIALA's external SSD and to Google Drive.

AKA on TIALA and **AKA-1** (the Cloud Run bot in
[magi-moni](magi-moni.md)) share the same persona toward Jun but are separate
runtimes: AKA-1 is stateless per request and reads
[ECHIDNA](/system/echidna-tables/), while AKA on TIALA is the one that holds
`MEMORY.md`.

# How memory gets written

| Path | Written by | Notes |
|---|---|---|
| `~/clawd/memory/YYYY-MM-DD.md` | cron `daily-memory-update` (22:00 JST, isolated session, announce → Telegram) | The agent reads that day's chat log and appends durable facts. This is the only scheduled writer. |
| `~/clawd/MEMORY.md` | interactive main sessions with Jun only | The daily cron is explicitly forbidden from touching it: on 2026-08-28 a cron turn rewrote it from 47,899 to 19,019 bytes (819 lines lost) because the bootstrap-injected copy it echoed back was truncated. |
| `~/clawd/memory/chat_logs/YYYY-MM-DD_chat.md` (+ same file on the SSD) | cron `save-daily-chat-log` (21:45 JST) → `~/scripts/save_chat_log_runner.py` → `~/scripts/format_and_save_chat_log.py` | The runner scans **all** session files for the requested JST day and skips sessions whose first user turn is machine traffic (`[cron`, `[system]`, non-interactive command runner). |

`agents.defaults.compaction.memoryFlush` and `agents.defaults.heartbeat` are
configured but do **not** fire in practice — no compaction event appears in any
session trajectory — so without the `daily-memory-update` job nothing writes
memory at all. That is why `MEMORY.md` was frozen at 2026-07-21 and `memory/*.md`
at 2026-07-29 while daily backups kept copying the stale files.

The runner must not resolve "the current session id" from `sessions.json`:
OpenClaw rotates sessions and the cron job itself creates a fresh one, which is
why the chat logs were 263–958 byte stubs containing only the cron's own turns.
Both scripts accept an optional `YYYY-MM-DD` argument for backfilling a past day.

`agents.defaults.bootstrapMaxChars` is `32768`; below that, `MEMORY.md` was
injected truncated (30,781 → 19,999 chars, 35% lost). `openclaw doctor` reports
that truncation, and the total bootstrap budget is 60,000 chars.

# Daily backup to GCS

| Property | Value |
|---|---|
| Scheduler | launchd user agent (label `com.openclaw.gcs-memory-sync`; plist path is host-local — private record) |
| Script | `sync-memory-to-gcs.sh` under the OpenClaw scripts dir on TIALA |
| Source | `~/clawd/MEMORY.md` + `~/clawd/memory/*.md` |
| Destination | `gs://screen-share-459802-memory/` |
| Schedule | `StartCalendarInterval`: Hour=21, Minute=0; daily at **21:00 JST (12:00 UTC)**; `RunAtLoad`: false |
| Command | sources the user's shell profile, then runs the sync script with stdout/stderr appended to a host-local log |
| Log | host-local log file (stdout/stderr; path in the private record) |
| Identity | `aka-agent@screen-share-459802.iam.gserviceaccount.com` |
| Versioning | Suspended — each run overwrites, so only the newest copy survives |

The script uses `set -e`, activates `gcloud auth activate-service-account` with
a host-local service-account key file (path in the private record,
dogmaai/magi-core#662), then copies the source files with
`gsutil cp` (and `gsutil -m cp` for `memory/*.md`), using
`Cache-Control: no-cache`. This is copy/overwrite only, not `rsync`, so locally
deleted files are never removed from the bucket.

Bucket layout:

```
gs://screen-share-459802-memory/
├── MEMORY.md            # the long-term memory document
└── memory/*.md          # dated session notes (71 objects as of 2026-08-24)
```

The job is **host-local** launchd, not a
[Cloud Scheduler](/system/services/magi-core.md) entry, so it does not appear in
`gcloud scheduler jobs list`. TIALA's timezone is JST (`JST+0900`), and there is
no user crontab (`crontab: no crontab for jun`). The plist confirms the daily
21:00 JST / 12:00 UTC schedule, matching the observed object rewrite time; any
failure surfaces as a stale object timestamp in the bucket or in the local log.
`MEMORY.md` itself incorrectly states the schedule as "21:00 UTC (06:00 JST)" —
it states the local 21:00 as UTC. The correct schedule is 21:00 JST / 12:00
UTC.

# Daily backup to the external SSD and Google Drive

| Property | Value |
|---|---|
| Scheduler | launchd user agent (label `com.openclaw.memory-sync`; plist path is host-local — private record), daily **22:30 JST**, `RunAtLoad`: false |
| Script | `sync-memory-backup.sh` under the OpenClaw scripts dir on TIALA |
| Source | `~/clawd/MEMORY.md` + `~/clawd/memory/` |
| Destinations | the external SSD volume's `clawd-memory/` dir (`MEMORY.md`, `memory/`, dated `history/MEMORY-YYYYMMDD-HHMM.md`) and a Google Drive folder (ID in the private record) via the `gdrive:` rclone remote |
| Log | host-local log files under the OpenClaw logs dir |
| Verification | SHA-256 of the SSD copy and of every Drive `MEMORY.md` is compared against the source; the folder holds one `MEMORY.md` plus one dated keep-file `MEMORY-20260721-pre-truncation.md`, which the script ignores |
| Guards | Skips overwriting the SSD/Drive copies when the source shrank >20% vs. the last SSD copy; exits non-zero when the SSD volume is not mounted; warns when `MEMORY.md` has not changed for 7 days |

The Drive leg used to be an agent-driven cron job ("upload MEMORY.md to Drive"),
which broke on 2026-08-28: the primary model turn ended with
`non_deliverable_terminal_turn`, the `gemini-2.5-flash` fallback then answered
that it "cannot directly upload files to Google Drive" without trying `rclone`.
The upload is now this deterministic script; cron `546ad7e7` (23:00 JST) only
runs it and reports the log to Telegram, so a model failure costs the report,
not the backup.

The Drive folder had accumulated **two**
distinct `MEMORY.md` objects: one (49,796 B,
modified 2026-09-10, sha256 matching the current local `~/clawd/MEMORY.md` and
the SSD `history/MEMORY-20260908-2300.md` snapshot) and an older one
(47,899 B, modified 2026-07-21, sha256
matching the SSD `history/MEMORY-20260828-2027.md` snapshot — the
pre-truncation content; Drive file IDs in the private record). Because the script hashes *every*
`MEMORY.md` in the folder, the run logged `Drive MISMATCH 1/2 copies differ`
and exited status=1 on every run. On 2026-10-22 the older file was **renamed
in place** (Drive API `files.update`, same ID, not trashed) to
`MEMORY-20260721-pre-truncation.md`, preserving the pre-truncation content as a
dated keep-file. `MEMORY.md` itself has not changed since 2026-09-10 — the
script's >7-day WARN fires on every run.

**Known issue (2026-10-22)**: the 22:30 JST launchd run
(`com.openclaw.memory-sync`) fails its SSD leg — under the launchd context,
rsync to the SSD backup dir returns `Operation not
permitted` (macOS TCC: removable-volume access is not granted to launchd-run
scripts), ending `status=1`. The **same script** run by OpenClaw cron
`546ad7e7` at 23:00 JST succeeds on the SSD (88 files under `memory/`, sha256
match). The fix needs a GUI Full Disk Access grant — Jun's to make.

**SSD moved off TIALA (2026-12-30; recorded by claude/cloud, not
human-verified)**: the external SSD now sits on
[CHERUBIM](cherubim-host.md), so TIALA has no SSD mounted. By the guard
above, the SSD leg of both the 22:30 launchd run and the 23:00 cron run
should now stop with the "not mounted" exit (expected, not observed).
Both runs call the same script that also updates Drive, so whether the
Drive copy is still updated after the move is **unconfirmed**. Retiring the
22:30 launchd job alone would leave the 23:00 cron call in place. The
SSD's `clawd-memory/` copy went with the SSD; a copy was also kept in a
backup folder in the TIALA user's home (path host-local). The GCS leg
(21:00) does not use the SSD. Whether to drop the SSD leg, point it
somewhere else, or retire `com.openclaw.memory-sync` and change cron
`546ad7e7` is Jun's decision.

Snapshots under `history/` are append-only (a new file only when the content
changed) and are never pruned by the script — they are the recovery path for a
bad `MEMORY.md` rewrite.

# Host

TIALA — Mac mini M4 (16 GB), 24/7, reachable over the tailnet (address in
the private record, dogmaai/magi-core#662). **Since 2026-12-30 Ollama
no longer runs on TIALA** (all Ollama agents stopped; see
[tiala-host](tiala-host.md)); the rest of this paragraph describes the
setup before that. Ollama served raw on loopback; the `local.ollama-proxy`
Host-rewrite proxy fronts it for local clients, and the `ollama-auth-proxy`
enforces the Bearer token in front of the `magi-ollama` Named Tunnel (no
PLM consumer since [BOREAS](/system/plm-units/boreas.md) retired 2026-12-08;
[ADAM](/system/plm-units/adam.md) retired 2026-11-16,
[TIARA](/system/plm-units/tiara.md) is legacy). magi-moni's
[plm-lifecycle-watch](plm-lifecycle-watch.md) read Ollama through it until
magi-moni#66 (deployed 2026-12-23). On 2026-12-30 Jun decided to keep the
tunnel and DNS record — see [tiala-host](tiala-host.md). Also runs OpenD (the MooMoo gateway behind
[magi-moomoo](magi-moomoo.md)), the ttyd web terminal and Netdata.
Netdata's `apps.plugin` was disabled 2026-10-22 (it flooded `collector.log` to
~40 GB with macOS `Failed to get task info` errors) and a `newsyslog.d`
entry now rotates the four Netdata logs at 100 MB
× 3 generations (bzip2). The full launchd inventory, including the jobs
disabled in the 2026-10-22 cleanup, lives in
[tiala-host](tiala-host.md).

# Boundary

Memory content is operator context, not training data: this doc and the memory
it describes are `lilith_safe: false` and never flow into LILITH. The GCS bucket
is not an [ECHIDNA](/system/echidna-tables/) source — nothing reads it back into
BigQuery; it exists purely so AKA's memory survives a host loss.

## Discord migration pointer (unverified)

Navigation pointer added 2026-11-08 by devin/web. This concept is draft and this pointer is likewise **not human-verified**;
its inventory still requires live re-verification before retirement work.
**Status 2026-11-13 (recorded by claude/cloud, not human-verified):** MAGI's
own notifications and AKA-1 moved to Discord on 2026-11-12/13 and MAGI's
Telegram secrets are deleted; see the [migration plan's live status](discord-migration.md#live-status-2026-11-13).
OpenClaw's Telegram channel and the TIALA producers described here are gates 7–8 and are **still open**, so this concept's Telegram wording for OpenClaw remains the current state until those gates pass. This pointer authorizes no configuration change or deletion.

## Status 2026-11-13 (unverified)

Recorded by claude/cloud from a read-only TIALA check on 2026-11-13: the
`save-daily-chat-log`, `daily-memory-update` and `546ad7e7` crons have been
disabled since 2026-11-08 after failing daily from about 2026-10-27 (the
scheduled model is not allowed by the agent's model policy). The latest chat
log is from 2026-10-26, so the daily memory pipeline described above is
currently **not running**; restoring it is part of gate 7 in
[discord-migration](discord-migration.md). Later the same day (Jun-approved)
the model policy and cron bindings were fixed, the crons now report to Jun's
Discord DM, and the backup cron `546ad7e7` passed a manual run and was
re-enabled; the chat-log and memory-update crons are verified at their
scheduled times. **Chat-log pipeline broken by OpenClaw 2026.11.1**: since
the 2026-11-08 upgrade OpenClaw stores session transcripts in its agent
SQLite database instead of per-session JSONL files, so
`save_chat_log_runner.py` finds no sessions and writes empty stubs (a
backfill attempt for 2026-10-27 – 11-12 produced only stubs, which Jun had
deleted). `save-daily-chat-log` and `daily-memory-update` were disabled
again pending a runner change (the latter has no input without chat logs);
the backup cron stays enabled. For 2026-10-27 – 11-07 the archived session
files hold only three conversational messages (11-03, 11-04), so the gap
reflects little activity rather than lost transcripts. OpenClaw's Memory Dreaming job, which would rewrite
`MEMORY.md` from a scheduled turn, was disabled. Details:
[tiala-host](tiala-host.md#changes-2026-11-13-jun-approved-tiala-claude-cli).
