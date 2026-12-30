---
type: Service
title: CHERUBIM host (MacBook Air) — naming and development role
description: Canonical logical naming for the MacBook Air connected to TIALA, its role as the development machine from 2026-12-29, and the external SSD and loopback-only Ollama it has held since 2026-12-30. No MAGI runtime role.
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-30T00:40:00Z }
stale_after: 2027-03-08T12:21:51Z
tags: [service, infra, cherubim, tiala, host, naming, development, ollama, ssd]
repo: infra (CHERUBIM MacBook Air)
---

# Overview

**CHERUBIM** is the logical name Jun assigned on 2026-12-06 to the MacBook
Air connected to [TIALA](tiala-host.md). The assignment is recorded here as a
draft pending Jun's document review; no `verified` entry is claimed.

This concept records only the public logical naming. The actual macOS
hostname, tailnet hostname or IP, LAN details, local paths, device IDs and
other host-private identifiers are intentionally not recorded here under the
public-repository writing rules in [COLLABORATION.md](../../COLLABORATION.md).

# Canonical naming

| Context | Canonical form |
|---|---|
| OKF prose and human-readable infrastructure references | `CHERUBIM` |
| Lowercase machine-local or DNS-safe identifier, when one is required | `cherubim` |
| Infrastructure, observability or service labels | `cherubim-host` |
| This concept document slug | `cherubim-host` |

This entry does not establish a general hardware-host naming convention. It
establishes the naming for CHERUBIM only; do not generalize it to other hosts
without a separate reviewed decision.

# Development role (from 2026-12-29, draft)

Recorded by claude/cloud — **not human-verified**. Jun, in Claude Duet on
2026-12-29 23:11 UTC: development happens on CHERUBIM, not on TIALA
("開発はTIALAじゃなくてcherubim"), and TIALA should run as little as possible.
CHERUBIM is where Jun runs Claude Code (started from the Claude desktop app).
OpenD work stays on [TIALA](tiala-host.md).

# External SSD and local Ollama (2026-12-30, draft)

Recorded by claude/cloud from the terminal output Jun relayed in Claude Duet
on 2026-12-30 — **not human-verified**.

* The external SSD that used to be attached to TIALA is attached to
  CHERUBIM (moved on 2026-12-30). It holds the Ollama model store, the
  HuggingFace cache, the `lilith` and `clawd-memory` directories and other
  files; see [tiala-host](tiala-host.md#ssd-move-and-ollama-shutdown-2026-12-30-draft).
* The Ollama app is installed on CHERUBIM, with its model location on the
  SSD and network exposure turned off, so it listens on loopback only.
  `ministral-3:8b-ctx32k`, `ministral-3:8b` and `dolphin3:8b` are listed.
  Local paths and the port stay out of this document under the
  public-repository writing rules.
* This local Ollama is for development on this machine. No PLM unit, MAGI
  job, tunnel or GCP secret points at it, and none should without a new
  reviewed OKF decision (the `ollama` provider was retired with
  [BOREAS](/system/plm-units/boreas.md) in magi-core#751; its deploy
  status was not re-checked here).

# Operational boundary

CHERUBIM is a MacBook Air connected to TIALA. It is not a replacement for
TIALA, and no MAGI runtime role, launchd job, OpenClaw pairing, tunnel,
observability label or production data path is assigned to it. The
development role and the loopback-only Ollama above are not MAGI runtime
roles. Do not infer further operational responsibilities from this entry;
add them only after host verification and a corresponding OKF update.
