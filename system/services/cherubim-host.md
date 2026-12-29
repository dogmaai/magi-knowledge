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

> **Draft — pending Jun's merge.** Jun tried Qwen
> on 2026-12-29 and said his trust in it is not high ("信頼はそんな高くない",
> Claude Duet, 13:05 UTC): its external review that day misread three
> premises (whether `/kill` had been exercised, the `/bars` fix date, and
> the Optuna retraining). On "cherubimにいれるか" (13:18 UTC) the PM
> (Claude) proposed this role, and Jun answered "作って" (13:18 UTC) to
> drafting it here. At 13:22 UTC he chose the PM's recommendation for
> the three open points ("直す"; see [Decisions](#decisions-2026-12-29)).
> Nothing below is installed or verified yet.

[Qwen Code](https://github.com/QwenLM/qwen-code) is a terminal coding agent
(Apache-2.0, forked from Gemini CLI) that can use Qwen and other model
providers. It is a **development tool**, unrelated to the
[QWEN](../plm-units/qwen.md) trading unit: it is not a PLM unit, takes no
part in trading decisions, and nothing it produces is fed into a unit's
prompt or training data. The [LILITH boundary](../../index.md) is unchanged.

| Item | Rule |
|---|---|
| Role | Research and second opinions: gather background, list questions, and point out what another agent or a document may have missed. |
| Weight of findings | Leads, not conclusions. Before anything is acted on, recorded in this bundle or reported to Jun as fact, Claude, GPT/Codex or the real data (BigQuery, broker records, deployed configuration) confirms it. |
| Reviews | Its findings never grant approval and never satisfy the [independent-review requirement](../../COLLABORATION.md#changes-requiring-independent-review), whatever vendor's model it runs; treat them like the [automated review bots](../../COLLABORATION.md#automated-pr-review-bots). |
| Credentials on CHERUBIM | Only the dedicated Qwen Code model key (see Decisions). None for production: no GCP service-account key or `gcloud` login with project access, no broker (moomoo / OpenD) credentials, no trading-path API keys, including the QWEN unit's own key. |
| Repository access | Read-only, public repositories only (see Decisions). No PR, push, comment, review, label, merge or close. |
| Posting | None on GitHub. Its findings reach the shared record only through Jun, Claude or GPT/Codex, labelled as coming from Qwen Code (CHERUBIM). |
| Production | No deploy, GCP, Cloud Scheduler, IAM, Discord `/kill` / `/resume` or other operation. |

## Decisions (2026-12-29)

Jun asked "推奨は？" (13:22 UTC) and accepted the PM's recommendation with
"直す" (13:22 UTC):

1. **Model provider:** Qwen through DashScope, with a key dedicated to
   Qwen Code and separate from the [QWEN](../plm-units/qwen.md) unit's key,
   so the production unit's key is never on CHERUBIM. LLM-provider keys are
   outside the [secrets ledger](secrets-inventory.md)'s scope, so where
   this key is stored is not recorded in this public repository.
2. **Repositories:** public repositories only — `magi-knowledge`,
   `magi-moni`, `magi-moomoo` and `magi-price-tracker`. Sending a private
   repository's content (for example `magi-core`) to DashScope is new
   egress and needs Jun's separate approval, as it did for the
   [Gemini PMO](../../COLLABORATION.md#gemini-pmo-scheduled-project-check).
3. **Draft PRs:** not for now; read-only. Revisit after some weeks of use.

# Operational boundary

CHERUBIM is a MacBook Air connected to TIALA. It is not a replacement for
TIALA, and no MAGI runtime role, launchd job, OpenClaw pairing, tunnel,
observability label or production data path is assigned to it. The Qwen
Code role above is a development role only. Do not infer other operational
responsibilities from this entry; add them only after host verification and
a corresponding OKF update.
