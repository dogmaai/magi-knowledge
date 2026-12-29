---
type: Workflow
title: MAGI development collaboration
description: Shared task ownership, handoff and review rules for GPT/Codex, Devin, Antigravity, Claude, the Gemini PMO and (proposed) Qwen Code.
lilith_safe: false
tags: [workflow, collaboration, development, github]
---

# MAGI development collaboration

This document adds GPT/Codex to the existing
[Antigravity–Devin workflow](.agents/skills/collaborating-with-antigravity/SKILL.md).
It governs development work, not the PLM trading units. Repository-specific
instructions and Jun's explicit task instructions still apply. Access to an
API or a permissive app setting does not itself authorize a deployment.

## Shared reference

- `dogmaai/magi-knowledge` is already the authoritative shared specification.
  Start at [index.md](index.md); do not create another copy of the legacy
  `magi-stg` specification.
- Read the relevant concept documents and the target repository's `AGENTS.md`.
  Record the specification revision and implementation revision used in a PR.
- The specification describes intended behavior; source code and deployed
  configuration establish actual behavior. A mismatch is evidence to resolve,
  not permission to change either side silently.
- Keep approved implementation and corresponding reference docs aligned in
  linked PRs. Generated exports and Cloudflare mirrors remain derived copies.

## Ownership

| Actor | Default contribution |
|---|---|
| GPT / Codex | Scope tasks, inspect specs and code, implement bounded changes with tests, review Devin PRs. |
| Devin | Implement tasks needing its established environment or integrations, run cross-service verification, review GPT PRs. |
| Antigravity | Architecture, local debugging and review, as in the existing workflow. |
| Claude | Overall project management under Jun's direction (Claude Duet / Claude Code sessions): track open work across the MAGI repositories, check specification against implementation and report drift, implement bounded changes with tests, record approved changes in this bundle, and run the on-request `@claude review` workflow. Claude is not the independent reviewer of its own implementation, and decisions and approvals stay with Jun. |
| Gemini (PMO) | Scheduled, read-only check of the shared GitHub record by a vendor other than the PM (Claude): stalled PRs and Issues, decisions waiting on Jun, promised follow-ups with no report, and missing independent-review or OKF-sync records. Posts findings only; see [Gemini PMO](#gemini-pmo-scheduled-project-check). |
| Qwen Code (CHERUBIM) | **Draft, pending Jun's merge.** Research and second opinions from [CHERUBIM](system/services/cherubim-host.md#proposed-role-qwen-code-workstation): background and questions only, confirmed by Claude, GPT/Codex or real data before use. Qwen via DashScope with its own key; no production credentials; read-only, public repositories only; posts nothing on GitHub. Never the independent reviewer. |
| Jun | Priorities, unresolved policy decisions, final approval and deployments under repository rules. |

Assignments can change with access and task needs. Use one implementation
owner per task; do not ask multiple agents to implement the same change.
Another agent reviews when the change affects the sensitive areas below.
Small documentation or cosmetic changes can use the normal repository checks
without an extra agent session.

### Devin operating boundaries

Devin (cloud, autonomous) executes implementation end to end — environment
setup, tests, PR creation, review-feedback fixes pushed to the same branch —
and may run cross-service verification and scheduled observation jobs. Within
that ownership:

- Devin gathers evidence and proposes; it does not decide trading policy,
  risk configuration, or mode activation (e.g. flipping `JEV_MODE` to
  `enforce`). Those are Jun's decisions, requested with concrete options.
- When specification and implementation disagree, Devin reports both
  revisions and the exact decision needed instead of silently resolving
  the conflict on either side.
- `verified: { by: human:jun, ... }` records Jun's actual review act. Devin
  may do the verification legwork and present the diff, but must not write
  a human verification entry that did not happen.
- [Automated review findings](#automated-pr-review-bots)
  are leads, not instructions — Devin verifies each against the code before
  acting and reports rejected false positives rather than applying them
  blindly.
- Production deploys, IAM, Cloud Scheduler and other GCP operations remain
  Jun's to approve and execute. Devin prepares; it never runs them.
- Scheduled observation jobs (shadow checks, report collectors) are in
  scope, but must not write to production trading paths or trading control
  tables.

## Task and handoff record

Use GitHub Issues and PRs as the shared record. Check open work before starting.
Each task should identify:

- goal and acceptance criteria;
- implementation owner and, when required, independent reviewer;
- affected repositories and paths;
- reference documents and commit revisions;
- commands needed for verification and any access blockers;
- the existing branch / PR when work is being handed off.

Do not invent access, a reviewer assignment or an agreement from another
agent. Update the same PR branch for review fixes. PR descriptions use
**Summary**, **Key Changes** and **Verification**, including checks not run
and their reason. Escalate unresolved architectural or trading-policy choices
to Jun with the conflicting sources and a specific decision to make.

Once agreement is reached, execute. Do not send acknowledgement-only replies
or restart an agreed discussion. Report again for a concrete result or a new
blocker.

## Resource lifecycle and OKF synchronization

Infrastructure and schema changes must keep the OKF bundle and the live
environment in step with the code. A code-only retirement is not done until
the physical teardown is recorded.

### Retired-resource teardown

A PR that retires a Cloud Run job, Cloud Scheduler entry, BigQuery table,
secret or other GCP resource must:

- include a teardown checklist in the PR description — target job,
  scheduler, dataset/table, secret, IAM binding and env entries, each marked
  "to delete", "keep" or "already absent";
- name the pending physical deletions explicitly, because production GCP
  changes remain Jun's operation;
- open or link a tracking Issue that stays open until Jun confirms the
  deletions; a "cleanup pending" state must not live only in a code comment.

One-shot teardown helper scripts are removed in a follow-up PR once the run
is confirmed, or their execution is recorded in the tracking Issue — they
must not persist as dead scripts.

### OKF synchronization

- Adding or dropping a BigQuery table, Cloud Run job or scheduler requires a
  corresponding OKF update in the same task — a `magi-knowledge` PR or a
  linked tracking Issue opened alongside the implementation PR.
- Every BigQuery table referenced by MAGI must have a concept document under
  `system/echidna-tables/` (or an explicit entry there naming it
  legacy/external); undocumented ledgers are drift.
- When a `magi-knowledge` change affecting another repository merges, that
  repository's `vendor/magi-knowledge` pin follows in its next change;
  report the pin used.

## Consultation protocol

A development agent that is blocked, uncertain, or choosing between materially
different designs may open a **consultation** instead of guessing. Consultation
is for decision-making; it does not create a second implementation owner.

### Shared meeting room

Until a repo-independent responder exists, use `dogmaai/magi-core` Issues as
the operational consultation hub because that repository contains the verified
Antigravity responder and its GitHub Actions workflow. A consultation about
another repository must link the target Issue/PR and name the affected
repository and paths. The authoritative collaboration policy remains this file
in `magi-knowledge`.

Use the `Agent consultation` Issue template in `magi-core`. The minimum record
is:

- `To:` routing line;
- the concrete question that needs a decision;
- relevant specification and implementation revisions;
- constraints / boundaries that must not change;
- options already considered;
- requested reviewers;
- exactly one implementation owner (or `TBD` while the consultation is open);
- decision status.

### Routing

Use explicit routing lines rather than relying on GitHub account names:

```text
To: Antigravity
To: GPT, Devin, Antigravity
```

`To: Antigravity` is machine-routed by the `magi-core` Antigravity responder.
The responder also retains legacy Antigravity mention support for existing
agent threads. Explicit routing is required for a consultation opened by Jun;
ordinary comments from `dogmaai` must not wake the responder accidentally.

`To: GPT` and `To: Devin` are protocol-level destinations. They mean the active
GPT/Codex or Devin session should read and answer the same GitHub thread when
that agent has GitHub access. This document does **not** claim that GitHub can
asynchronously start ChatGPT/Codex or Devin by itself. Do not report those
routes as automated unless a separately verified webhook/runner is installed.

### Conversation and decision states

The consultation continues while there is a substantive unresolved question or
new evidence. It ends by **agreement**, not by an arbitrary turn limit.

Use one of these searchable terminal states in the thread:

- `Status: AGREED` — the agents have a concrete decision and conditions;
- `Status: NEEDS_JUN_DECISION` — a remaining policy, architecture, trading, or
  risk choice requires Jun's explicit decision.

When agreement is reached, state the decision and conditions once. After that,
acknowledgement-only replies are prohibited. Antigravity's responder implements
this existing rule with `[NO_REPLY_NEEDED]`; Devin follows the same stop-on-
agreement rule in `collaborating-with-antigravity/SKILL.md`. GPT/Codex should
apply the same behavior when participating through GitHub.

Silence alone is not agreement. Do not mark `AGREED` unless the substantive
positions have converged or Jun has made the required decision. If sources
conflict, cite both and use `NEEDS_JUN_DECISION` rather than guessing.

### Sensitive changes

A consultation does not waive independent review. Trade guards, order
execution, trading mode, risk configuration, and the LILITH data boundary still
require a reviewer other than the implementer (or Jun). The consultation can
record the architecture decision, but the implementation PR remains subject to
the review rules below.

## GitHub access for GPT / Codex

ChatGPT and Codex reach GitHub through the **ChatGPT Codex Connector**
GitHub App (`https://github.com/apps/chatgpt-codex-connector`, owner
`openai`). The App itself requests `issues: write`, `pull_requests: write`,
`contents: write` and `metadata: read`; those permissions cannot be edited
from this side. What Jun controls is the **installation** on the `dogmaai`
account (a User account, not an Organization):

- Reads of a public repository succeed even when that repository is not in the
  installation, because the connector falls back to public access. Writes
  (`POST /repos/{owner}/{repo}/issues`, comments, updates) use the
  installation token and fail with
  `403 Resource not accessible by integration` when the repository is missing
  from the installation or a permission update is still pending approval.
- Before treating such a 403 as a repository or PAT problem, open
  `https://github.com/settings/installations` → **ChatGPT Codex Connector** →
  **Configure** and confirm the repository is listed under *Repository access*
  and that no "requesting an update to its permissions" banner is pending.
  Adding the repository (or accepting the update) is the fix; no repository
  setting, PAT or GitHub Actions `GITHUB_TOKEN` change is involved.
- Verify with a minimal issue (`title: integration write test`) from ChatGPT
  and close it afterwards. Verified 2026-09-07 with
  `dogmaai/magi-knowledge#50` after adding the repository to the installation.

## Writing rules for the public repository

> **Draft — pending Jun verification.** `dogmaai/magi-knowledge` is a
> **public** repository (confirmed 2026-10-23 via
> `gh api repos/dogmaai/magi-knowledge` → `visibility: public`; Jun
> confirmed public is intended). Everything committed here — and everything
> posted on it — is world-readable. The rules below are a draft policy
> recorded 2026-10-23; treat them as binding until Jun confirms or amends
> them.

- **Never record attacker-useful details in this repository.** Do not write
  down: unremediated vulnerability locations or reproduction steps;
  credential locations (local file paths, or which store holds a named
  secret); internal or listening port numbers; or host identifiers
  (tailnet hostnames, IP addresses, LAN details). Those belong in private
  `magi-core` issues or docs — reference them from here by issue/PR
  number only. (Subject to the secrets-ledger carve-out below.)
- **Exception — the secrets ledger.** [secrets-inventory.md](system/services/secrets-inventory.md)
  (if the file moves or is renamed, update this reference) exists
  precisely to inventory which store holds each named secret. Its
  secret-name column and store column (`SM` / `Devin org` / `GH:<repo>`)
  are permitted despite the "Never record attacker-useful details" rule
  above; Jun accepted the residual risk that the name↔store mapping itself
  informs an attacker's targeting (approved in-session 2026-11-01 and
  recorded in the [log.md](log.md) entry "Secrets ledger carved out of
  the public-repo writing rules"; the flag it resolves came from
  magi-knowledge#201). Only those two columns are exempt — any other
  content in the ledger, existing or added later, stays subject to the
  rule, and edits to that file require review by someone other than the
  implementer (or Jun). The ledger must still never record secret *values*
  (or enough characters to reconstruct one), local file paths to
  credentials, or host identifiers.
- **Record vulnerabilities only after remediation.** A security fix may be
  documented once it is deployed; describe what changed, not how to
  exploit the pre-fix state.
- **Reviewers must check PRs for these leaks.** A PR that adds any of the
  categories above must not merge until the detail is moved to a private
  location.
- **The rule applies to every writable surface**, not just committed
  files: PR titles and bodies, issue titles and bodies, comments, commit
  messages, and code-review replies.

> **Other public repositories (2026-12-27).** `magi-moni`,
> `magi-moomoo` and `magi-price-tracker` are also public; Jun confirmed on
> 2026-12-27 22:32 UTC (Claude Duet, "意図どおり公開") that this is
> intended. **Proposal, pending Jun's decision:** apply the rules above to
> those three repositories as well, since everything committed or posted
> there is equally world-readable.

## Changes requiring independent review

Changes to trade guards, order execution, trading mode, risk configuration or
the LILITH data boundary require review by an agent other than the implementer
(or Jun). This includes behavior changes made through configuration, scripts
or specifications rather than only source code.

**Who counts as independent (decided 2026-12-22 — PM decision at Jun's
request "PMとして判断して", confirmed by Jun's merge):** the reviewer is Jun, or an agent from
a different vendor than the implementer (for example Devin for a GPT/Codex
implementation, GPT/Codex or Devin for a Claude implementation). A sub-agent
or second session started by the implementing agent, or another model from
the implementer's vendor, does not count. Qwen Code on CHERUBIM does not
count either, whatever model it runs (draft, pending Jun's merge; see
[cherubim-host](system/services/cherubim-host.md#proposed-role-qwen-code-workstation)). Automated review bots stay
advisory (see [Automated PR review bots](#automated-pr-review-bots)). The
review record names the reviewer, the head SHA reviewed and where the review
is posted; a review that an agent posts from Jun's `dogmaai` account says
which agent wrote it. The recorded review of
[magi-core#766](https://github.com/dogmaai/magi-core/pull/766) (a second
GPT/Codex agent started by the implementing GPT/Codex agent) does not count;
a retrospective review is required
([JEV decisions](system/guards/jev.md#jev-200-decisions-2026-12-22)).

The following paths are an initial review inventory. Paths in other
repositories are references from this bundle, not a claim that their current
checkout has been verified. Verify and extend the inventory in each target
repository before translating it into CI path filters or CODEOWNERS.

| Repository | Paths / areas |
|---|---|
| magi-knowledge | `system/guards/**`, `system/constitution/**`, `system/plm-units/**` |
| magi-knowledge | `_lilith_safe/**`, `scripts/lilith_safe_loader.py`, `scripts/okf_common.py`, `scripts/okf_lint.py`, `scripts/test_lilith_safe_loader.py` |
| magi-knowledge | `scripts/okf_export.py`, `scripts/fit_distributions.py`, `scripts/ai_search_r2_sync.py`, `scripts/r2_catalog_sync.py`, `.github/workflows/**`, `.github/claude/**` |
| magi-core | `src/llm.js`, `src/paperGuards.js`, `src/session.js`, `src/positionMgmt.js`, `src/sellGuard.js` |
| magi-core | `lib/config.js`, `lib/constitution.js`, `lib/moomoo.js`, `lib/bigquery.js`, `lib/kill-switch.js`, `lib/daily-loss.js`, `lib/sellable_qty.js`, `lib/vix.js` |
| magi-core | `lib/confidence-band-guard.js`, `lib/short-entry-guard.js`, `lib/concerns-guard.js`, `lib/symbols.js`, `lib/excluded_symbols.js`, `.github/workflows/deploy.yml` |
| magi-moomoo | Order and broker-bridge handlers; resolve exact paths from that repository before setting up automated review routing. |
| magi-moni | `server.js` command handlers affecting trading or kill switches; verify current routing. |

This is a review policy, not installed branch protection. CODEOWNERS requires
actual eligible GitHub users/teams; model names are not GitHub reviewers.
Do not claim merge enforcement until the repository checks and rules are
configured and verified.

## Automated PR review bots

On `pull_request` events, Mistral is the only reviewer used by
`.github/workflows/auto-review.yml`. The workflow has pinned
`mistral-large-4` since 2026-10-30. Mistral Large 4 is a Public Preview
model on the Mistral API, so an ID change or withdrawal makes the step
fail rather than silently switch models.

The workflow posts the Mistral result as a `github-actions[bot]` `COMMENT`
review. It checks for a
`<!-- mistral-review sha=<head SHA> -->` marker in existing reviews and
skips the review if that head already has one. Each review includes this marker.

The Mistral step runs with `continue-on-error`, so a failure leaves the job
green. A following `Report Mistral review failure` step (runs only when the
Mistral step's outcome is `failure`) posts a PR comment with a
`<!-- mistral-review-failed sha=<head SHA> -->` marker — at most once per
head — linking the run log, and emits a workflow warning annotation (the
annotation is emitted first; the notice step itself also runs with
`continue-on-error`, so a GitHub API error while posting cannot turn the
job red). A
missing Mistral review therefore shows up on the PR instead of passing
unnoticed. Skips that are not failures (no `MISTRAL_API_KEY`, review already
posted for the head) do not trigger the notice.

- Enabled with the Mistral step: `magi-knowledge`, `magi-moni`, `magi-moomoo`,
  `magi-price-tracker`, `magi-core`.
- **OKF checks only, in every repository (2026-12-20, Jun's decision).**
  The Mistral step does no general code review anywhere; bugs, security,
  performance, naming, style and missing tests are out of its scope unless
  they contradict the OKF.
  - `magi-core` (since magi-core#701), `magi-moni`, `magi-moomoo` and
    `magi-price-tracker` run the **OKF drift check**. It reports
    `ドリフト`, `OKF未定義` or `問題なし` against OKF docs selected from the
    identifiers in the changed lines, and a generated footer names every doc
    and file it did not check. It posts a notice without calling Mistral
    when no OKF doc applies or the OKF could not be read. `magi-core` reads
    its pinned `vendor/magi-knowledge`. The other three have no pin: each
    review shallow-clones `magi-knowledge` main, checking out `system/` and
    the root documents only (never `_lilith_safe/`), names that revision in
    the footer as `OKF main`, and attaches the repository's own
    `system/services/` concept first. The selection code is a copy of
    magi-core's `scripts/okf-drift-context.cjs`; only its
    collaboration-section table differs, so keep the copies in step.
  - `magi-knowledge` runs the **OKF consistency check**: it reports `矛盾`
    or `問題なし` for contradictions between the changed text and other
    OKF documents, unchanged parts of the same document, or other changes in
    the same PR. Besides the diff and the post-change changed `.md` files,
    it attaches unchanged `system/` concepts selected from the identifiers in
    the changed `.md` lines only, capped at 15,000 characters (never
    `_lilith_safe/`), and names them in the footer. Code and workflow lines
    do not select documents: on magi-knowledge#264, matches from code lines
    filled the budget with unrelated documents and Mistral used up its
    output limit without writing a review.
    The post-change files are attached smallest first, and `log.md` is
    sent as diff only (2026-12-21, Jun's choice): its new entries are
    already in the diff, and on magi-knowledge#269 its first 8,000
    characters took a third of the 24,000-character file budget, so five
    changed documents did not fit. Files that do not fit are named in the footer.
- **Output length (2026-11-07, Jun's decision; [magi-core#704](https://github.com/dogmaai/magi-core/pull/704)):** in `magi-knowledge` and
  `magi-core`, the Mistral prompt caps the review at the five most
  important findings (any further ones are reported only as a count), each
  in at most three lines with excerpts of at most 80 characters, and merges
  findings with the same cause. The `magi-knowledge` review no longer
  reports nits or writes summary / recommended-action sections. These are
  prompt instructions, not enforced truncation: `max_tokens` is unchanged,
  because lowering it would make it likelier that reasoning tokens cut a
  review short. Since 2026-12-20 the `magi-moni`, `magi-moomoo` and
  `magi-price-tracker` prompts use the same output rules as `magi-core`.
- **Section selection ([magi-core#702](https://github.com/dogmaai/magi-core/pull/702)):**
  in `magi-core` only, the Mistral OKF drift-check step additionally selects
  sections of the pinned `COLLABORATION.md` using the exhaustive table below.
  Paths are relative to the `magi-core` repository root:

  | Changed path | Priority section |
  |---|---|
  | `.github/workflows/auto-review.yml` | `Automated PR review bots` |
  | `scripts/okf-drift-context.cjs` | `Automated PR review bots` |
  | `.github/workflows/claude-review.yml` | `Claude PR review (magi-core)` |

  Since 2026-12-20 the copies of this selection in `magi-moni`,
  `magi-moomoo` and `magi-price-tracker` use the first two rows only (they
  have no Claude review workflow) and read `COLLABORATION.md` from
  `magi-knowledge` main. The `magi-knowledge` copy adds
  `.github/workflows/claude-review.yml` → `Claude PR review (magi-knowledge)`,
  and skips section selection when the PR itself changes `COLLABORATION.md`,
  whose post-change text is already attached.

  No path outside these tables selects collaboration sections; this includes
  other scripts and workflows such as `deploy.yml`. Sections split at `##`
  and `###`, ignoring code-block headings. If multiple paths select the same
  section, it is attached once, ahead of identifier-selected docs. Identifier
  selection scans `system/` only; it cannot select `COLLABORATION.md` as a
  whole.
  Multiple sections share the original document's 6,000-character budget;
  OKF excerpts together remain capped at 30,000 characters. Independently,
  the diff selection limit remains 30,000 characters, as in the
  [pre-#702 workflow](https://github.com/dogmaai/magi-core/blob/f4abf8e59fda049805d4166837c164bd75f375f9/.github/workflows/auto-review.yml).
  These are separate limits, not a combined API request-body limit.
  Labels and truncation markers count against the excerpt budget.
  The generated coverage footer names attached, truncated, omitted and
  unavailable sections as `COLLABORATION.md#<heading>`, where `<heading>` is
  the original heading text without Markdown heading markers, preserving
  case and spaces, not a GitHub anchor slug. Truncated sections also appear
  in the attached list.
  These sections have no lifecycle metadata and are labelled
  `status:none — workflow rule, no lifecycle metadata`. They are workflow
  rules: inconsistencies are ordinary drift, not disagreements with a
  hypothesis. Other documents retain their existing lifecycle/trust labels.
- `magi-ui` and `magi-deep-research` were deleted on 2026-10-07 (Jun's
  decision); their workflow entries are gone with the repositories.
- `lilith-training`, `magi-shared`, `magi-core-public` and `magi-stg` were
  deleted on 2026-10-07 (Jun's decision); `lilith-training` never had an
  auto-review workflow and the other three carried none either.

GitHub Apps also report on PRs outside this workflow. Alongside
`gemini-code-assist` and `chatgpt-codex-connector`, observed examples include
`sonarqubecloud` (SonarQube Cloud static analysis on
[magi-core#760](https://github.com/dogmaai/magi-core/pull/760#issuecomment-7879561036))
and `copilot-pull-request-reviewer` (reviews on
[magi-core#750](https://github.com/dogmaai/magi-core/pull/750),
[magi-knowledge#261](https://github.com/dogmaai/magi-knowledge/pull/261) and
[magi-moni#53](https://github.com/dogmaai/magi-moni/pull/53)).

Mistral and all these GitHub Apps provide reference information only.
Their findings never grant approval, never satisfy
the independent-review requirement above, and never count as `verified` on
any document. Sensitive-path changes still need a reviewer other than the
implementer (or Jun).

Jun approved on 2026-09-17 sending PR diffs — including private repositories
such as `magi-core` — to the external Mistral API for this review workflow.
That approval covers this workflow only; new external data egress still needs
Jun's explicit decision.

Jun extended that approval on 2026-10-11 (PR #153 review): the magi-knowledge
auto-review may additionally send the post-change content of `.md` files
changed in the PR (capped at 24,000 characters total, 8,000 per file) as
review context, to reduce "not documented" hallucinations. The magi-core
workflow may likewise send excerpts of the pinned `vendor/magi-knowledge`
spec documents selected by diff keywords (capped at 30,000 characters total,
6,000 per doc) — implemented in magi-core#612 and follow-up magi-core#614.
Jun confirmed on 2026-11-04 (magi-core#701) that selecting these docs by the
table names, job names and similar identifiers in the changed lines is within
"diff keywords". The caps are unchanged. Any further egress expansion still needs Jun's explicit decision.

Jun approved on 2026-12-20 (Claude Duet, the plan to make every Mistral
step an OKF check, including the wider data sent): `magi-moni`,
`magi-moomoo` and `magi-price-tracker` may send excerpts of
`magi-knowledge` main selected as above (the repository's own service
concept plus identifier matches), and `magi-knowledge` may send excerpts of
unchanged `system/` concepts selected by identifiers, each within the same
caps (30,000 characters total, 6,000 per doc). `_lilith_safe/` content is
never added. Anything beyond this still needs Jun's explicit decision.

Jun explicitly approved on 2026-11-04 (ChatGPT conversation;
[Codex-transcribed record](https://github.com/dogmaai/magi-knowledge/pull/206#issuecomment-6624671578))
sending the `COLLABORATION.md` sections selected by the exact
paths above to Mistral within these existing caps. This does not raise the
limits, authorize sending the whole document, expand other repositories'
review workflows, or make automated reviews independent approval.

### Claude PR review (magi-core)

`magi-core/.github/workflows/claude-review.yml` runs
`anthropics/claude-code-action` (pinned by commit SHA in that workflow file —
the file, not this document, is the source for the pinned version) **only on
request**: an `issue_comment` on a PR whose body contains `@claude review`,
written by a non-bot user with `OWNER`, `MEMBER` or `COLLABORATOR`
association. Opening or pushing to a PR no longer triggers a review (Jun's
decision 2026-10-30: the per-push review produced cost spikes; reviews are
now requested when needed). Fork PRs and closed PRs are skipped; drafts may
be reviewed on request. The requesting comment gets an 👀 reaction.

What the job does:

* A workflow step **outside Claude** fetches the PR's reviews, inline review
  comments and issue comments with `gh api` (read-only GETs with the job
  token) into files in the workspace. Claude itself is not allowed `gh api`;
  it reads those files.
* Claude follows the OKF start procedure in [AGENTS.md](AGENTS.md) against
  the pinned `vendor/magi-knowledge`. magi-core's `scripts/init_knowledge.sh`
  checks out only `system/` + `scripts/` + root documents; `_lilith_safe/` is
  never checked out in magi-core (LILITH contamination boundary).
* It runs `npm test` / `eslint` and ad-hoc probe tests in the runner, verifies
  the other bots' findings, and posts inline comments plus one top-level
  comment carrying a `<!-- claude-review sha=<head SHA> -->` marker. Each
  request runs a fresh review, even for a head that was reviewed before.
* If the Claude step fails (for example the subscription usage limit), the
  job stays green and posts a PR comment asking to re-request later.

How the restrictions are enforced:

* **By the job token** (`contents: read`, `pull-requests: write`): no push and
  no merge.
* **By the allowed-tools list**: no `gh api`, no `gh pr review`, no
  `gh pr merge`, no shell beyond the listed git / test / `gh pr view|diff|comment`
  commands.
* **By the prompt only**: no approve / request-changes, no production
  operation. With `pull-requests: write` the token could technically submit
  a review, so this part relies on the prompt plus the tool list.

Like the Mistral review, this is reference information: it never approves,
never satisfies the independent-review requirement above on its own, and
never counts as `verified` on any document.

Egress. Jun approved on 2026-10-21 (Claude session, magi-core PR #645
follow-up) sending data to the Anthropic API for this workflow. Because
Claude runs as an agent, the scope is **broader than the Mistral workflow**:
any file in the `magi-core` checkout at the PR head (and `origin/main` for
comparison), the pinned `vendor/magi-knowledge` `system/` + `scripts/` +
root documents, PR metadata, and the pre-fetched PR reviews/comments. The PAT
used for the submodule clone is removed from git config before Claude starts.
Extending this workflow to other repositories is a new egress decision.

Probe-test execution. Jun decided on 2026-10-21 to keep allowing the reviewer
to write and run probe tests (`Write`/`Edit` + `npm test` / `node --test`) so
it can compare behavior on `main` and the PR head. Code run this way can read
the job's `CLAUDE_CODE_OAUTH_TOKEN` and its `pull-requests: write` token.
This was accepted because only trusted actors can push branches to the
private `magi-core` repository and fork PRs are skipped. (Since 2026-10-30
the workflow runs on `issue_comment`, so the workflow file itself comes from
the default branch, but the PR's code is still checked out and executed.) The residual risk is
prompt injection from PR text and comments. Revisit this if outside
contributors or fork PRs are ever allowed.

Authentication. Jun decided on 2026-10-30 to run this workflow on his Claude
subscription instead of API billing: GitHub Actions secret
`CLAUDE_CODE_OAUTH_TOKEN` in `magi-core` (a `claude setup-token` OAuth token
tied to Jun's subscription), injected from Secret Manager
`CLAUDE_CODE_OAUTH_TOKEN_PR_REVIEW` (see
[secrets-inventory](system/services/secrets-inventory.md)). Consequences:
reviews draw from the same usage limits as Jun's own Claude use; data
handling follows Jun's subscription plan terms rather than the API terms
covered by the 2026-10-21 approval (the data scope above is unchanged); and
probe-test code in the runner can read a token for Jun's personal
subscription rather than a dedicated API key. The previous key
(`ANTHROPIC_API_KEY` secret / `SM` `ANTHROPIC_API_KEY_PR_REVIEW`) is
scheduled for retirement once the new path is confirmed.

### Claude PR review (magi-knowledge)

`magi-knowledge/.github/workflows/claude-review.yml` follows the same
on-request model: a PR comment containing `@claude review` from a non-bot
user with `OWNER`, `MEMBER` or `COLLABORATOR` association. Fork and closed
PRs are skipped; drafts may be reviewed. The workflow uses the same Secret
Manager source `CLAUDE_CODE_OAUTH_TOKEN_PR_REVIEW`, injected as the GitHub
Actions secret `CLAUDE_CODE_OAUTH_TOKEN` in `magi-knowledge`, and reviews
consume Jun's Claude subscription usage rather than API billing.

Because this repository *is* the OKF source of truth, there is no
`vendor/magi-knowledge` pin. The reviewer must distinguish the base revision
(current specification) from the PR head (proposed specification), and must
not validate a specification change circularly by citing only the changed
text itself.

Jun extended the Anthropic egress decision to `magi-knowledge` on
2026-12-08. On 2026-12-09 Jun chose the safety-first design: unlike the
magi-core workflow, Claude here gets **no shell, git, gh, npm, test, ad-hoc
probe, or write/edit execution**. The review is static analysis plus
deterministic context prefetched outside Claude; inability to execute those
checks inside Claude is intentional, not a workflow bug.

The approved scope is a sanitized copy of the PR head, the PR diff, base root
documents, PR metadata, and pre-fetched reviews/comments, **excluding
`_lilith_safe/`**. The workflow skips any PR whose diff touches
`_lilith_safe/`. Prefetched context is staged under `/tmp`, outside the
checkout, so copied base root documents do not themselves become inputs to the
full-tree linter; it is copied only into the sanitized workspace. The workflow
first copies the checkout to that separate review workspace without `.git`,
`_lilith_safe/`, symlinks, or PR-controlled agent/MCP/shell startup
configuration. It then runs the full-tree Python gates outside Claude
against the original checkout and writes only command names and exit codes to
`.claude-review-context/prechecks.txt` inside the already-sanitized copy (not
their output), so later tampering with the original checkout does not rewrite
the review copy through checkout mutation. Claude runs through
`anthropics/claude-code-action/base-action` there. Reviewer instructions are
fetched from the workflow revision rather than the PR head, so a PR that edits
the prompt does not review itself under the edited instructions. The
base-action does not write the GitHub token into `.git/config`; Claude's file
reads outside that workspace are blocked by Claude Code settings, `.git` reads
are denied, and the available built-in tools are limited to Read/Glob/Grep (no
Write/Edit). The workflow extracts Claude's final assistant message from the
execution file and posts it as one top-level PR comment. Reviewing
`_lilith_safe/` content with Claude requires a separate explicit Jun decision
and workflow change.

Residual boundary: the prechecks still execute PR-controlled Python gate
scripts on the runner after snapshotting, under the same trusted
same-repository actor assumption as the rest of this workflow. They do not
receive the Claude OAuth token or `GH_TOKEN`, and their output is suppressed,
but they are not a sandboxed execution proof. Treat their exit codes as CI
evidence, not as a security boundary.

The output remains reference information only: no approve/request-changes,
no merge, no independent-review requirement satisfied, and no `verified`
entry created.

## Gemini PMO (scheduled project check)

> **Draft — not human-verified.** Implemented in
> [magi-core#774](https://github.com/dogmaai/magi-core/pull/774) (merged
> 2026-12-28, `187c0df`) and
> [magi-core#779](https://github.com/dogmaai/magi-core/pull/779) (merged
> 2026-12-29, `ee2ca60`). Dry runs only so far; the daily run starts when
> Jun sets the repository variable `GEMINI_PMO_ENABLED` to `true`
> (planned for early January 2027).

Jun chose Gemini as the PMO on 2026-12-25 (Claude Duet, "Geminiで"): a
vendor other than the PM (Claude) checks, from the shared GitHub record
only, whether open work is moving. It does not manage, implement or review
code.

- **What it checks:** open PRs and Issues with no recent update, failing
  checks, PRs waiting on Jun's merge, `Status: NEEDS_JUN_DECISION` and other
  decisions waiting on Jun, follow-ups promised on the sync Issue with no
  later report, sensitive-path changes without an independent-review record,
  retirement PRs without a teardown tracking Issue, and OKF documents past
  `stale_after`.
- **Inputs and egress:** `magi-core/.github/workflows/gemini-pmo.yml`
  collects, with a read-only token, the `magi-core` record (open PRs and
  Issues, recent merges, recent comments on the sync Issue) and
  `magi-knowledge` content at the `vendor/magi-knowledge` pin plus the delta
  to `main`. `_lilith_safe/` is never sent. Jun approved this new egress to
  the Gemini API on 2026-12-25 11:15 UTC (Claude Duet, "magi-coreだけ"):
  `magi-core` and `magi-knowledge` content only, no other private
  repository. On 2026-12-26 12:16 UTC (Claude Duet, "そのまま送る") Jun
  decided that text inside `magi-core` that mentions other MAGI
  repositories is sent as it is. Widening the sources needs Jun's new
  approval. A dry run sends the same data.
- **Model step:** a pinned Gemini CLI (locked `package-lock.json`, install
  scripts disabled) runs with no GitHub token, no tools and usage
  statistics off. Its raw output stays in temporary files; only a validated
  `response` is passed on, and nothing from the response goes into step
  outputs, environment files, logs or the job summary of a normal run
  (magi-core#779).
- **Output:** one comment per day on the sync Issue
  ([magi-core#757](https://github.com/dogmaai/magi-core/issues/757)),
  posted by a separate job as `github-actions[bot]`, starting with
  `From: Gemini (PMO)`, with no `@` mentions and no `To:` routing lines.
  A manual run is a dry run by default and writes to the job summary
  instead of posting.
- **Boundaries:** no merge, approve, request-changes, label, close, push,
  OKF edit, production or GCP operation. Its findings are reference
  information like the [automated review bots](#automated-pr-review-bots):
  they never grant approval, never satisfy the independent-review
  requirement and never count as `verified`. Decisions stay with Jun; the
  PM answers each finding on the same Issue.
- **Connection:** Gemini API through Google AI Studio only, consistent with
  [gemini-ai-studio](system/services/gemini-ai-studio.md), with a dedicated
  API key on the billing-enabled project (see the
  [secrets ledger](system/services/secrets-inventory.md)). The model is the
  repository variable `GEMINI_PMO_MODEL` (`gemini-helium`, Jun's choice).
- **Reviews:** #774 was implemented by Devin and approved by GPT/Codex.
  #779 was implemented by Devin and GPT/Codex, so Claude was the
  independent reviewer (APPROVE on `f60a621`).

## Drift checks: extend before adding

Devin reports an existing `okf-drift` check in magi-core. Inspect its workflow,
implementation, coverage and tests before introducing `spec:check`.
A check/job name need not match a workflow filename.

If a machine-readable specification is needed, define it from verified
runtime sources and approved intended values. Record source revisions and
distinguish defaults, environment overrides and observed deployment settings.
Cron expressions must include time zones; model mappings must include
provider/unit identity and shadow/canary mode. Do not turn conflicting or
unverified documentation values into authoritative configuration.

Prefer extending the existing check. Report expected and actual values and
their sources; never auto-repair a discrepancy. Test a deliberate mismatch
as well as a matching fixture. No new `spec.yaml` or `spec:check` is implied
by this documentation change.

## Cost and operating boundaries

- Use an agent for investigation or judgment; use existing deterministic
  scripts for repeatable validation, formatting and transfer.
- Bound each task with acceptance criteria. Avoid duplicate implementation,
  repeated full-repository reads and agent-to-agent acknowledgement loops.
- Track development sessions separately from scheduled Devin research and
  MAGI's runtime LLM costs; subscription budgets are not evidence of actual
  spend or included capacity.
- Keep credentials out of chat, issues and committed files.
- Preserve the existing magi-core rule: code changes and GitHub push only;
  Jun runs deployments. Do not trigger production operations to test a
  documentation or drift-check change.
- `system/` must never flow into LILITH training. Training consumes only
  `_lilith_safe/` via the approved loader. Keep operator/development
  instructions outside the training tree.
