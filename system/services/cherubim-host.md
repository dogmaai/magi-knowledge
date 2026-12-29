---
type: Service
title: CHERUBIM host (MacBook Air) — naming and Qwen Code workstation
description: Canonical logical naming for the MacBook Air connected to TIALA, and its proposed role as the Qwen Code workstation for research and second opinions (draft, pending Jun).
lilith_safe: false
status: draft
generated: { by: claude/cloud, at: 2026-12-29T13:30:00Z }
stale_after: 2027-03-29T13:30:00Z
tags: [service, infra, cherubim, tiala, host, naming, qwen-code, development]
repo: infra (CHERUBIM MacBook Air)
---

# Overview

**CHERUBIM** is the logical name Jun assigned on 2026-12-06 to the MacBook
Air connected to [TIALA](tiala-host.md). The naming entry was first written
by devin/cloud on 2026-12-08; on 2026-12-29 Jun asked for a draft that gives
CHERUBIM a role as the workstation for **Qwen Code** (see
[Proposed role](#proposed-role-qwen-code-workstation)). No `verified` entry
is claimed for either part.

This concept records only public logical naming and role. The actual macOS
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

# Proposed role: Qwen Code workstation

> **Draft — proposal, pending Jun's decision and merge.** Jun tried Qwen
> on 2026-12-29 and said his trust in it is not high ("信頼はそんな高くない",
> Claude Duet, 13:05 UTC): its external review that day misread three
> premises (whether `/kill` had been exercised, the `/bars` fix date, and
> the Optuna retraining). On "cherubimにいれるか" (13:18 UTC) the PM
> (Claude) proposed this role, and Jun answered "作って" (13:18 UTC) to
> drafting it here. Nothing below is installed or verified yet.

[Qwen Code](https://github.com/QwenLM/qwen-code) is a terminal coding agent
(Apache-2.0, forked from Gemini CLI) that can use Qwen and other model
providers. It is a **development tool**, unrelated to the
[QWEN](../plm-units/qwen.md) trading unit: it is not a PLM unit, takes no
part in trading decisions, and nothing it produces is fed into a unit's
prompt or training data. The [LILITH boundary](../../index.md) is unchanged.

| Item | Proposed rule |
|---|---|
| Role | Research and second opinions: gather background, list questions, and point out what another agent or a document may have missed. |
| Weight of findings | Leads, not conclusions. Before anything is acted on, recorded in this bundle or reported to Jun as fact, Claude, GPT/Codex or the real data (BigQuery, broker records, deployed configuration) confirms it. |
| Reviews | Its findings never grant approval and never satisfy the [independent-review requirement](../../COLLABORATION.md#changes-requiring-independent-review), whatever vendor's model it runs; treat them like the [automated review bots](../../COLLABORATION.md#automated-pr-review-bots). |
| Credentials on CHERUBIM | None for production: no GCP service-account key or `gcloud` login with project access, no broker (moomoo / OpenD) credentials, no trading-path API keys. |
| Repository access | Read, or at most a Draft PR. No merge, approve, request-changes, push to another agent's branch, label or close. |
| Posting identity | Anything it posts on GitHub starts with `From: Qwen Code (CHERUBIM)`, so it is not read as Jun's own words when it uses Jun's account. |
| Production | No deploy, GCP, Cloud Scheduler, IAM, Discord `/kill` / `/resume` or other operation. |

**Still open (Jun's decisions):**

1. **Model provider.** Which provider Qwen Code calls (for example Qwen
   through DashScope, or another). Sending repository content to a
   provider is new egress, as it was for the
   [Gemini PMO](../../COLLABORATION.md#gemini-pmo-scheduled-project-check).
2. **Which repositories it may read.** Proposal: public repositories only
   (`magi-knowledge`, and the other public MAGI repositories) until Jun
   approves sending a private repository's content to the chosen provider.
3. **Whether Draft PRs are allowed**, or read-only only.

# Operational boundary

CHERUBIM is a MacBook Air connected to TIALA. It is not a replacement for
TIALA, and no MAGI runtime role, launchd job, OpenClaw pairing, tunnel,
observability label or production data path is assigned to it. The Qwen
Code role above is a development role only. Do not infer other operational
responsibilities from this entry; add them only after host verification and
a corresponding OKF update.
