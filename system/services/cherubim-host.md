---
type: Service
title: CHERUBIM host (MacBook Air) — logical naming
description: Canonical logical naming for the MacBook Air connected to TIALA, with no operational role assigned yet.
lilith_safe: false
status: draft
generated: { by: devin/cloud, at: 2026-12-08T12:21:51Z }
stale_after: 2027-03-08T12:21:51Z
tags: [service, infra, cherubim, tiala, host, naming]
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

# Operational boundary

CHERUBIM is a MacBook Air connected to TIALA. It is not a replacement for
TIALA, and no MAGI runtime role, launchd job, OpenClaw pairing, tunnel,
observability label or production data path is assigned to it yet. Do not
infer operational responsibilities from this naming entry; add them only after
host verification and a corresponding OKF update.
