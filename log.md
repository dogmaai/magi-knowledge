# Bundle Update Log

このファイルは直近 30 日分のエントリだけを保持します（新しい順）。
それより古いエントリは [log-archive/](log-archive/) の月別ファイルにあります。
古くなったエントリは `python scripts/okf_log_rotate.py` で移します。

## 2026-12-30 (TIALA → CHERUBIM: external SSD moved, Ollama stopped on TIALA)
* **Jun (Claude Duet, 2026-12-30 00:20 UTC):** "OKF案を担当に割り振って" —
  draft the OKF changes for the SSD move Jun asked for on 2026-12-29 23:46
  UTC ("cherubimに移したい SSDごと"). Drafted by claude/cloud from the
  terminal output Jun relayed; not human verification.
* [tiala-host](system/services/tiala-host.md): Jun's 2026-12-29 direction
  (development on CHERUBIM, as little as possible on TIALA, OpenD stays on
  TIALA); the five Ollama agents marked stopped 2026-12-30 (plists moved to
  the disabled dir, not deleted); new section *SSD move and Ollama shutdown
  (2026-12-30)*; HuggingFace link and warm-up DST items updated; status of
  the *Local LLM retirement* steps.
* [cherubim-host](system/services/cherubim-host.md): development role, and
  the external SSD with a loopback-only Ollama (no MAGI runtime role).
* [aka-memory](system/services/aka-memory.md): the SSD backup leg can no
  longer reach the SSD from TIALA (expected, not observed); what to do with
  it is Jun's decision. Host paragraph notes Ollama stopped.
* [cloudflare](system/services/cloudflare.md), [boreas](system/plm-units/boreas.md),
  [services index](system/services/index.md): origin/connector stopped,
  weights moved, index rows updated.
* [secrets-inventory](system/services/secrets-inventory.md): the
  `OLLAMA_AUTH_TOKEN` TIALA copy is no longer read by a running proxy.
  This file needs review by someone other than the implementer (or Jun).
* **Jun (Claude Duet, 2026-12-30 00:50 UTC):** "コストがかかってなければ構成は残そう、
  将来的にはローカルでやる" — keep the `magi-ollama` tunnel and DNS record
  while they cost nothing (tiala-host step 6 and its launchd row,
  cloudflare, plm-lifecycle-watch, model-consolidation, boreas,
  aka-memory and a magi-moni pointer updated so no text still says the tunnel will be removed). Tunnel `down`, `magi-bridge` `healthy` per the Cloudflare API;
  billing not checked.
* GPT/Codex independent review of `cc2fca5` (2026-12-30): the AKA Drive
  leg after the move is marked unconfirmed (the 23:00 success is from
  before the move), and step 1 cites Devin's 2026-12-24 report instead of
  claiming it is still paused. No findings on secrets-inventory.
* Still pending Jun: delete
  `OLLAMA_BASE_URL` / `OLLAMA_AUTH_TOKEN`, the archived Ollama plists on
  TIALA, the HuggingFace link on TIALA, and the AKA SSD backup leg.
  `status` stays `draft`; no `verified` entries added. Base `eca5ac1`.

## 2026-12-30 (tiala-host: correct OpenD log growth rate from host measurement)
* **Jun (Devin Web, 2026-12-30 00:00 UTC):** "OKF FIX" — correct the
  overstated OpenD log growth rate in `tiala-host.md` using the 2026-12-30
  TIALA directory measurement (`du -sh` / `ls -lhS`). Drafted by devin/cloud;
  not human verification.
* [tiala-host](system/services/tiala-host.md): *Open items — OpenD log growth*
  corrected from "~5 GiB per 14 days (~10 GiB/month)" (which had conflated the
  2026-11-21 ~5 GiB cumulative pre-14-day deletion with the 14-day remainder of
  623 MiB) to the observed rate: 623 MiB (2026-11-21) → 1.25 GiB / `1.3G`
  (2026-12-30, +~660 MiB over 39 days, ~17 MiB/day / ~0.5 GiB/month average;
  ~40–50 MB/day on continuous days from 7.0 MB `FutuOpenD_*.ftlog` rolls every
  3–4 h). `status` stays `draft`; no `verified` entries added. Base `eca5ac1`.

## 2026-12-29 (magi-moomoo: /bars fix reached production; affected period)
* **Jun (Claude Duet, 2026-12-29 11:52 UTC):** "作って" — draft an OKF
  addition recording that magi-moomoo#102 was not deployed until today and
  which data the stale bars affected. Drafted by claude/cloud; not human
  verification.
* [magi-moomoo](system/services/magi-moomoo.md): new section
  *Production deployment and the affected period (2026-12-29)* — TIALA ran
  `12389a7` (without `52269c8`) until Jun updated it to `e2a7bfc` at
  2026-12-29 11:46:44 UTC; XOM `/bars` checked against the exchange close.
  #99, #104 and #105 also reached production in the same update. Proposed
  exclusion window 2026-05-07 to 2026-12-29 11:46:44 UTC, by timestamp,
  no schema change (Jun's decision). `status` stays `draft`; no `verified`
  entries added. Base `6b564df`.

## 2026-12-29 (COLLABORATION: Gemini PMO)
* **Jun (Claude Duet, 2026-12-29 07:20 UTC):** "OKF更新はお願い" — record
  the Gemini PMO in this bundle. Implemented by claude/cloud; not human
  verification.
* [COLLABORATION.md](COLLABORATION.md): Gemini (PMO) row in the ownership
  table and a draft
  [Gemini PMO](COLLABORATION.md#gemini-pmo-scheduled-project-check)
  section describing magi-core#774 and #779 as merged, with Jun's
  decisions: Gemini as PMO ("Geminiで", 2026-12-25 11:08 UTC), egress
  limited to `magi-core` and `magi-knowledge` ("magi-coreだけ",
  2026-12-25 11:15 UTC), other-repository mentions sent as they are
  ("そのまま送る", 2026-12-26 12:16 UTC). The daily run is not enabled yet.
* Writing rules for the public repository: records Jun's confirmation that
  `magi-moni`, `magi-moomoo` and `magi-price-tracker` are public as
  intended ("意図どおり公開", 2026-12-27 22:32 UTC) and proposes applying
  the same rules there, pending Jun.
* [secrets-inventory](system/services/secrets-inventory.md): records
  `GEMINI_API_KEY_PMO` as a `GH:magi-core` secret with no `SM` copy. This
  file needs review by someone other than the implementer (or Jun).

## 2026-12-28 (trades: deferred confirmed sells leave the warn-only entry path)
* **Jun (Claude Duet, 2026-12-28 23:44 UTC):** "作る" — exclude deferred
  confirmed sells from the warn-only measurement's entry path, in the SQL
  and the OKF together. Implemented by claude/cloud; not human
  verification.
* [trades](system/echidna-tables/trades.md): the counterfactual entry-path
  definition excludes `side = 'sell' AND price_confirmed = TRUE AND result
  IS NULL` rows and counts them separately; Close events rule 7 no longer
  lists this as open drift. Matching SQL change: magi-core#780 (Draft).

## 2026-12-28 (L1.7 / trades: magi-core#776 merged)
* **Jun (Claude Duet, 2026-12-28 09:20 UTC):** "作る" — update the #776
  status that the entry below recorded as Draft. Implemented by
  claude/cloud; not human verification.
* Jun merged [magi-core#776](https://github.com/dogmaai/magi-core/pull/776)
  as `e60e4fb` (09:09 UTC); the Cloud Run deploy succeeded at 09:16 UTC.
  The #776 files in `e60e4fb` are identical to the reviewed `0d77102`.
  [l1-7](system/guards/l1-7.md) and Close events rule 7 in
  [trades](system/echidna-tables/trades.md) now say merged instead of
  Draft. No behaviour text changed.

## 2026-12-28 (L1.7 / trades: deferred confirmed sells, magi-core#776)
* **Jun's decisions (Claude Duet, 2026-12-28):** unpriced deferred sells
  block by default ("止める（block）", 06:08 UTC); Claude drafts this OKF
  PR before #776 is merged ("作る", 08:39 UTC). Implemented by claude/cloud;
  this is not human verification.
* [l1-7](system/guards/l1-7.md) and [trades](system/echidna-tables/trades.md)
  (Close events rule 7, `pnl_amount` row) now describe
  [magi-core#776](https://github.com/dogmaai/magi-core/pull/776) as read at
  `0d77102` (Draft, implemented by Devin, reviewed by Claude): order-time
  estimated P&L for deferred confirmed sells counts in same-day L1.7, the
  evaluator overwrites it in place, and `L17_UNPRICED_PENDING_SELL_POLICY`
  defaults to `block`.
* Still open: the `sql/measure_warn_only_layers.sql` entry-path drift
  (recorded in trades rule 7, Jun to decide). Both concepts stay `draft`.

## 2026-12-25 (log.md rotation — keep 30 days, archive older entries by month)
* Source: Jun's request in a Claude chat (2026-12-21, realigned to main
  2026-12-25), implemented by claude/cloud. This records the work request,
  not human verification of this revision.
* `log.md` had grown to 146 entries / ~3,800 lines. Every agent reads it at
  the start of a task, so the whole history was loaded into each context.
* `log.md` now keeps the last 30 days. The 114 older entries moved, unchanged
  apart from root-relative links (prefixed with `../`), to
  [log-archive/](log-archive/) as one file per month, newest first.
  Links written as `/system/...` already resolve from the repository root
  and were left as they were.
* New `scripts/okf_log_rotate.py` repeats the move (`--days`, `--today`;
  `--check` exits 1 when entries are due and changes nothing). Re-runs do
  not duplicate archived entries.
* `log-archive/` is excluded from concept scans in `scripts/okf_common.py`
  and `server.ts`, like `log.md` itself. Concept documents, frontmatter,
  mirrors and the LILITH boundary are unchanged.

## 2026-12-23 (plm-lifecycle-watch: record magi-moni#66)
* **Jun's request (2026-12-23 06:23 UTC, Claude Duet):** align the magi-moni
  lifecycle watch with the current roster ("確認して対応させて"); Jun asked
  for the merge of [magi-moni#66](https://github.com/dogmaai/magi-moni/pull/66)
  at 08:43 UTC and for this OKF PR at 08:54 UTC ("PRを出して").
* magi-moni#66 merged (`62f7fd1`) and deployed (2026-12-23, revision
  `magi-moni-00091-lb8`): QWEN is watched as `qwen4-max`, BOREAS/ollama and
  the Ollama version check are gone, and both `OLLAMA_*` bindings were removed
  from the service with `--remove-secrets`.
* [plm-lifecycle-watch](system/services/plm-lifecycle-watch.md): checks,
  watchlist, secrets and the former "Pending (magi-moni)" item now describe
  that state, and note that BOREAS's still-running job is no longer watched.
  The `magi-moni` items in [magi-moni](system/services/magi-moni.md),
  [tiala-host](system/services/tiala-host.md) (clean-up step 4),
  [cloudflare](system/services/cloudflare.md) and
  [secrets-inventory](system/services/secrets-inventory.md) are marked done.
* **Still pending Jun:** deleting `magi-scheduler-boreas` and the
  `magi-core-boreas` job, then the `OLLAMA_*` secrets, the `magi-ollama`
  tunnel and DNS, and the TIALA launchd clean-up (tiala-host steps 3, 5–7).
* **Scope**: documentation only; no `verified` entry added, no status change,
  no schema/guard/trading/LILITH change. Recorded by claude/cloud, not
  human-verified. Base `fb48b8ab28`.

## 2026-12-22 (JEV 2.0.0 decisions and the independence rule)
* **Jun's request (2026-12-22 08:55 UTC, Claude Duet): "PMとして判断して"** —
  the PM (claude/cloud) decides the six items that
  [magi-knowledge#273](https://github.com/dogmaai/magi-knowledge/pull/273)
  left pending; Jun's merge of this change confirms them. The text is a draft
  by claude/cloud — not human-verified.
* [JEV](system/guards/jev.md): keep the running values (24 h ceiling with
  30 min fallback, 5 s future tolerance, one shadow ERROR journal attempt per
  5 min). The magi-core#766 review does not count as independent; Devin does a
  retrospective review of `9206041..111346e` (not done yet). The two
  ChatGPT-request lines below stay unconfirmed until Jun checks his ChatGPT
  history. `status` stays `draft`.
* [COLLABORATION.md](COLLABORATION.md#changes-requiring-independent-review):
  the independence rule (Jun, or an agent from a different vendor than the
  implementer) is now in force.
* #273 itself was merged by Jun (2026-12-22 07:51:55 UTC, his confirmation at
  08:55 UTC) without an independent review on record. The independent review
  of this change also covers the #273 diff (`b3deb73..5a7ccff`).

## 2026-12-22 (JEV 2.0.0: record the deployment, list pending decisions, propose the independence rule)
* **Jun's decision (2026-12-22 03:17 UTC, Claude Duet): "A〜Eまとめて"** —
  one PR for the five OKF follow-ups to
  [magi-core#766](https://github.com/dogmaai/magi-core/pull/766) /
  [magi-knowledge#267](https://github.com/dogmaai/magi-knowledge/pull/267).
  The text is a draft by claude/cloud — not human-verified.
* [JEV](system/guards/jev.md) stays **draft**. It now records that #766 was
  merged (2026-12-20T09:26:32Z, `111346e`) and deployed (09:27Z) and runs in
  the default `shadow`; lists the values Jun has not confirmed (24 h ceiling
  with 30 min fallback, 5 s future tolerance, 5 min shadow ERROR journal
  budget) and the open review question; adds the read-only checks to run
  before Jun verifies it back to `stable`; names the trading-policy and L0.5
  checks that also run before JEV; and documents the existing `readJevConfig`
  fallbacks. Checked against magi-core `c89a591` (JEV code unchanged since
  `111346e`); no production log or Cloud Run setting was read.
* The two 2026-12-20 JEV entries below quote Jun's requests from a ChatGPT
  conversation without a UTC time; the bundle has no confirmation from Jun.
  They are now marked as unconfirmed transcriptions.
* [COLLABORATION.md](COLLABORATION.md#changes-requiring-independent-review):
  proposed rule for who counts as an independent reviewer, **pending Jun's
  decision** (not in force until he confirms it; decided in the entry
  above).

## 2026-12-21 (Claude review context kept out of the lint tree)
* **Update by devin/cloud — not human-verified**: fixed the first live
  [Claude PR review](COLLABORATION.md#claude-pr-review-magi-knowledge) workflow
  failure mode. Copies of base root documents under
  `.claude-review-context/base/` were staged inside the PR checkout, so the
  full-tree linter treated `base/index.md` as a forbidden non-root `index.md`
  with frontmatter and returned exit 1 even when the PR itself passed lint.
  Review context is now staged under `/tmp` and copied only into the sanitized
  workspace after the checkout snapshot. The approved Anthropic egress scope,
  `_lilith_safe/` exclusion, trigger rule, Claude tool restrictions, and
  independent-review requirement are unchanged.

## 2026-12-21 (Mistral consistency check: attach changed files smallest first, log.md as diff only)
* **Jun's choice (2026-12-21 10:16 UTC, Claude Duet): "案A".** On
  magi-knowledge#269 the consistency check wrote a review but left five
  changed documents unchecked: the post-change files are attached in API
  order, `log.md` comes first, and its first 8,000 characters (entries that
  are already in the diff) took a third of the 24,000-character file budget,
  so five documents did not fit.
* **Changes**: the magi-knowledge Mistral step no longer attaches the full
  text of `log.md` (it says so in the context instead) and attaches the
  other changed `.md` files smallest first. Changed files cut at the
  per-file cap are now named in the footer as partly sent. On #269 this
  leaves one document unattached instead of five, with no more data sent.
  [COLLABORATION.md](COLLABORATION.md#automated-pr-review-bots) records
  this.
* **Unchanged**: the caps (24,000 characters for changed files, 8,000 per
  file; 15,000 for related documents), the model and the prompt.

## 2026-12-20 (Mistral review limited to OKF checks in every repository)
* **Jun's decisions (2026-12-20, Claude Duet):** "全部ドリフト確認だけにする"
  (03:45 UTC), "OKF内の矛盾だけ確認" for magi-knowledge itself (05:54 UTC),
  and "この計画で進める" (08:00 UTC) for the plan, including sending OKF
  excerpts to Mistral.
* **Changes**: [COLLABORATION.md](COLLABORATION.md#automated-pr-review-bots)
  now says the Mistral step is an OKF check in every repository and records
  the egress approval. This PR switches the magi-knowledge Mistral step to an
  OKF consistency check (`scripts/okf-drift-context.cjs` copied from
  magi-core 665c8ab, `max_tokens` 16000 → 24000 after a review on
  magi-knowledge#261 ended with no text; related documents are chosen from
  changed `.md` lines only and capped at 15,000 characters, after the first
  two consistency checks on this PR also ended with no text — Jun's choice
  on 2026-12-21, "減らす修正を足す"). Companion PRs switch magi-moni,
  magi-moomoo and magi-price-tracker to the drift check.
* **Unchanged**: model (`mistral-large-4`), the failure notice, the
  review-is-reference-only rule and the independent-review requirement.

## 2026-12-20 (Secrets ledger: GRAFANA_ML_API_TOKEN retired with magi-core#763)
* **Jun's decision (2026-12-20 07:59 UTC, Claude Duet: "台帳の依頼文を書いて";
  08:05 UTC: "Claudeが直す"): update the ledger to match
  [magi-core#763](https://github.com/dogmaai/magi-core/pull/763).** The text
  itself is a draft by claude/cloud — not human-verified. Merged after
  #763 (`c89a591`, 2026-12-21).
* [secrets-inventory](system/services/secrets-inventory.md): the
  `GRAFANA_ML_API_TOKEN` row now records no reader (`lib/grafana-ml.js` gone
  since `553e4cb`; #763 removes the `lib/secrets.js` export and the skill
  lines). The `GRAFANA_SA_TOKEN` row also drops the deleted `lib/grafana-ml.js` and the retired LILITH job (only `magi-tiala-host-monitor` binds it in `deploy.yml`). Checked with `git grep` in magi-core (#763 head `576ec3a`),
  magi-moni, magi-moomoo, magi-price-tracker and magi-knowledge. The
  follow-up to bind it to the LILITH job is dropped, and the
  `GRAFANA_ML_TOKEN` alias follow-up is done by #763. The Secret Manager and
  Devin org copies are kept; deleting them is Jun's decision.
* `TOGETHER_API_KEY` (also removed by #763) is an LLM provider key, which this
  ledger leaves out of scope, and no OKF document lists it, so nothing else
  changes.

## 2026-12-20 (Remove template PR reviews and document GitHub Apps)
* Jun's decision (2026-12-20): remove the checklist review, automatic
  reviewer request and tracking comment. The implementation PRs are
  [magi-core#762](https://github.com/dogmaai/magi-core/pull/762),
  [magi-knowledge#262](https://github.com/dogmaai/magi-knowledge/pull/262),
  [magi-moni#64](https://github.com/dogmaai/magi-moni/pull/64),
  [magi-moomoo#106](https://github.com/dogmaai/magi-moomoo/pull/106) and
  [magi-price-tracker#9](https://github.com/dogmaai/magi-price-tracker/pull/9).
  Mistral keeps its existing scope in each repository.
  [COLLABORATION.md](COLLABORATION.md#automated-pr-review-bots) and
  [PROMPT.md](PROMPT.md) list SonarQube Cloud and Copilot as advisory only.
  See the [review request and checks](https://github.com/dogmaai/magi-core/issues/757#issuecomment-7881886221).

## 2026-12-20 (JEV review follow-up — bound shadow ERROR journal volume)
* Source: ChatGPT request "レビューを確認して費用に応じて修正して", transcribed
  by GPT/Codex (unconfirmed transcription: no UTC time and no confirmation
  from Jun in this bundle — 2026-12-22 note). This is an implementation request, not human verification of
  this resulting revision. The JEV specification remains draft.
  Implementation: magi-core#766 at
  `aacff681cba2fa21a3af595d4423a438e5483fb4`.
* Keep one structured event for every evaluation, but limit the additional
  shadow ERROR thoughts journal to one attempt per unit/session per process
  per 5 minutes. Failed writes also consume the budget. Use a monotonic clock
  and a bounded 256-key cache; restarts/evictions reset budgets. Enforce and
  ordinary non-PASS journals keep their existing behaviour.
* Expose attempted/suppressed journaling in the JSON event so error counts
  are retained. The mocked 100-error burst retains 100 verdicts and makes
  1 additional guard-journal attempt rather than 100. This is an operation
  count comparison, not measured production bill savings.
* Skip JEV's diagnostic broker risk lookup in shadow, where it cannot change
  the decision. Keep the 30 min fallback for invalid/over-24h settings, but
  expose that fallback explicitly in the structured event. No trading-mode,
  deployment, new LLM API, new job or new table change.

## 2026-12-20 (JEV 2.0.0 upgrade proposal — GPT/Codex)
* Source: ChatGPT user instruction (2026-12-20), transcribed by GPT/Codex:
  "このままアップデートして欲しい" (unconfirmed transcription: no UTC time and
  no confirmation from Jun in this bundle — 2026-12-22 note). This records the work request, not human
  verification of this resulting revision. Implementation is based on magi-core
  `9206041e1bf6c7310adac816b53ac93f15b7eba9`, using OKF
  `c69e1ff81e456adb7536fb9dfd7b9d8bc4cefce4`.
  Initial implementation: [magi-core#766](https://github.com/dogmaai/magi-core/pull/766)
  at `638cab5dd5887c14a342a36c415905d0f22b381c` (historical revision).
  The review follow-up above records the current head `aacff681...`.
* [JEV](system/guards/jev.md) becomes **draft** for the proposed new check
  semantics and structured audit. Old human verification is retained in
  prose as historical evidence; the current draft has no `verified` field.
  GPT/Codex does not attest a new human review.
* Reject coerced confidence/quantity, missing analysis action/symbol and
  invalid/future timestamps. Keep numeric strings. Propose a 24 h maximum
  analysis-age setting; invalid/over-limit values use the existing 30 min
  default. This new ceiling and a fixed 5 s future-time tolerance are review
  items; the tolerance accommodates small wall-clock corrections.
* Add one structured JSON event per JEV evaluation, including PASS and
  internal ERROR, with lineage, mode, codes, age, version and actual JEV
  blocking decision. Internal errors attempt the existing thoughts journal;
  journal failures preserve shadow/enforce/exit decisions. No new table,
  LLM API call, polling job or scheduler. Some audit storage volume grows.
* The core PR keeps the existing OKF pin and default shadow mode.
  No merge, deployment, enforce activation, production query,
  order or live notification is performed by this task. Independent review
  and Jun's final decisions remain required.

## 2026-12-20 (sync to magi-core#731 / #732 / #734 / #735 — draft, awaiting Jun)
* **Draft by claude/cloud — not human-verified.** First read against
  magi-core `63888b2` (2026-11-25), re-checked 2026-12-20 against
  `665c8ab` (main; includes #731 `133fd97`, #732, #734, #735): the reservation
  code, `deploy.yml` (no `L15_*` / `MOOMOO_URL_FALLBACK`; six unit jobs
  `SIMULATE` + `cash`, no `margin`) and the other cited files are unchanged
  apart from the PANIC `failClosed` path already documented in
  [L1.5](system/guards/l1-5.md). Nothing was deployed or queried in
  production; whether the changes run in Cloud Run was not inspected.
  magi-core's `vendor/magi-knowledge` pin is not touched here.
* [L1.5](system/guards/l1-5.md): rebased onto the Jun-verified 2026-12-03
  text (#249 / #250, which already covers the in-flight exposure stages).
  Only an unverified *Supplement* section is added — option-B lifecycle table,
  quantity bounds, 2-min PENDING window, 10-min TTL, 5 s
  `FILL_REFLECTION_MARGIN_MS` (**unmeasured assumption**), env defaults, and a
  wording note on the concurrent-position count. Frontmatter unchanged
  (`stable`).
* [magi-core](system/services/magi-core.md): unverified pointer section —
  optional Firestore dependency, `L15_*` / `MOOMOO_URL_FALLBACK` variables,
  #731 changes, #734 alerts; watchdog points to
  [magi-watchdog](system/services/magi-watchdog.md) (#242) instead of
  repeating it. Frontmatter unchanged.
* [position_guard_evals](system/echidna-tables/position-guard-evals.md):
  `outcome` gains `SHADOW_NO_ORDER`; `applied_stop_pct` is tighten-only
  (-5% floor); position-guard failure reporting. → `draft`.
* [service_endpoints](system/echidna-tables/service-endpoints.md):
  magi-moomoo URL cache (10 min), failure back-off (60 s),
  `MOOMOO_URL_FALLBACK` (https only, unset by default). → `draft`.
* [trades](system/echidna-tables/trades.md) (already `draft`):
  `price_confirmed` only on a final fill; unconfirmed rows may hold a
  partial `qty` that the evaluator `MERGE` replaces on confirmation
  (`T.price_confirmed = FALSE AND S.price_confirmed = TRUE`).
* [position-management](system/constitution/position-management.md) and
  [cash-account-constraint](system/constitution/cash-account-constraint.md):
  unverified notes (frontmatter unchanged). The `ACCOUNT_TYPE=cash` evidence
  moves from #631 to #732; the -5% floor is now code-enforced; and the
  position-management / cash-account-constraint mismatch is reconciled as
  "effective mode of the six deployed unit jobs is cash". **For Jun:** which
  of #679's seven declarations is gone, and whether margin is to return.
* #734 was already catalogued in
  [thought-embeddings](system/echidna-tables/thought-embeddings.md).

## 2026-12-20 (Claude added to the collaboration ownership table)
* **Jun's decision (2026-12-20 02:55 UTC, Claude Duet): "加える"** — answering
  whether to add Claude to the [COLLABORATION.md](COLLABORATION.md#ownership)
  ownership table. Claude already opened many magi-core and magi-knowledge PRs
  and the magi-core handoff issues #744 and #757, but the table listed only
  GPT/Codex, Devin, Antigravity and Jun. Adds a Claude row (overall project
  management under Jun's direction, spec-vs-implementation checks, bounded
  implementation, recording approved changes, the on-request `@claude review`
  workflow; Claude is not the independent reviewer of its own implementation)
  and names Claude in the document description. No change to review
  independence, deploy rules or any workflow; Claude's automated PR reviews stay reference information only.

## 2026-12-20 (proposal: exit order gating — L1.6.EXIT)
* **Update by devin/cloud — not human-verified**: the draft
  [L1.6.EXIT](system/guards/l1-6-exit.md) proposal, first opened in the
  2026-12-16 PR and revised on 2026-12-20, responds to the 2026-12-04 /
  12-07 pre-market STOP_LOSS SELLs for AMAT / AMD (sent by the
  `magi-position-guard` job's 09:00 ET run, never filled, `can_sell_qty=0`
  until they expired): no exit order outside the US regular session
  (`skip_reason='market_closed'`, NYSE holidays and 13:00 ET early closes
  included); the standalone guard cancels and re-sends its own exit SELL
  left unfilled for 10 regular-session minutes, only after the broker
  confirms the cancel with nothing filled and never while the kill switch
  is engaged or unreadable; a per-symbol Firestore exit lease across the
  guard and PLM SELLs; and a SIMULATE MARKET SELL sent as a LIMIT 0.5 %
  below the bid. The stable [L1.6](system/guards/l1-6.md) and
  [position_guard_evals](system/echidna-tables/position-guard-evals.md)
  concepts are unchanged until Jun verifies the proposal.

## 2026-12-19 (QWEN back to stable)
* **Jun's decision (2026-12-19 07:18 UTC, Claude Duet): "Qwenは一つ止めたと思う。それであれば戻そう。"**
  [QWEN](system/plm-units/qwen.md) returns from `draft` to `stable`, with a
  new `verified` entry for that decision and `stale_after` 180 days later.
  The content is unchanged. Checked read-only before this change:
  magi-core main `0cc6ef7` has a single QWEN job (`magi-core-qwen`,
  `LLM_PROVIDER=qwen`, `QWEN_MODEL` unset, so `qwen4-max`), and
  `magi_core.llm_metrics` shows `qwen-plus` calls ending 2026-12-04 and
  `qwen4-max` calls from 2026-12-07 to 2026-12-18. The draft status had made
  magi-core's OKF drift check fail (a deployed job must map to a stable unit
  doc), so the daily pin bump has failed since 2026-12-09.

## 2026-12-19 (Proposal: offline outcome analyzer, carried forward from #220)
* **Jun's instruction (Claude session), not human-verified**: use the plan
  from magi-knowledge#220 (closed unmerged 2026-11-16) as the base for
  consolidating offline LLM trade-outcome analysis. magi-core#713 is closed
  (its companion magi-knowledge#222 was closed on 2026-12-08).
* **Docs**: new [magi-outcome-analyzer](system/services/magi-outcome-analyzer.md)
  (draft, proposal only) and a row in `system/services/index.md`. Changes from
  #220: the model is not selected and is chosen by a same-input comparison;
  the API credential or budget is separate from live PLM units; the report
  must have a named reader and decision; baseline facts were checked against
  magi-core `0cc6ef7a1545f7f6d8c42403aedb29f6c50e3007`. The analyzer stays
  an observer: no PLM prompt path, DAPHNE unchanged.
* **Drift reported, not resolved**: magi-core defines
  `vw_lilith_gemini_pattern_analysis` over `gemini_pattern_analysis`, which
  is not described in the OKF; the current Gemini analyzer exits 0 without a
  row on rate-limit exhaustion or empty output.
* **Unchanged**: the stable MELCHIOR-1, gemini-pattern-analysis and
  magi-core concepts, and the causal-analysis ownership table, stay as they
  are until cutover. No GCP, table, deploy or PLM change.

## 2026-12-09 (Safety-first Claude review design)
* **Decision and update by devin/cloud — not human-verified**: Jun chose the
  safety-first design for [Claude PR review (magi-knowledge)](COLLABORATION.md#claude-pr-review-magi-knowledge).
  The workflow now uses `anthropics/claude-code-action/base-action` instead of
  the higher-level action, runs Claude in a sanitized copy without `.git`,
  `_lilith_safe/`, symlinks or PR-controlled agent/MCP/shell startup
  configuration, and denies shell / git / gh / npm / probe execution while
  removing Write/Edit from the available tools. Full-tree Python gates run
  outside Claude after the review snapshot is created, and only command names
  plus exit codes are exposed in the review context. Reviewer instructions are taken from the workflow revision
  rather than the PR head. The workflow extracts Claude's final assistant
  message and posts it as a single PR comment. The tradeoff is intentional:
  Claude cannot independently execute tests or probes in this repository.
  The prechecks still execute PR-controlled gate scripts outside Claude under
  the trusted same-repository actor assumption; they receive neither the Claude
  OAuth token nor `GH_TOKEN`, and their output is suppressed.

## 2026-12-08 (Claude PR review extended to magi-knowledge)
* **Decision and update by devin/cloud — not human-verified**: Jun decided to
  enable Claude PR reviews for `magi-knowledge` as well. Added the on-request
  workflow design to [COLLABORATION.md](COLLABORATION.md#claude-pr-review-magi-knowledge),
  added `.github/claude/**` to the independent-review path inventory, and
  updated [secrets-inventory](system/services/secrets-inventory.md) (still
  draft; generated/verified metadata updated by devin/cloud). The Anthropic
  egress scope covers the PR checkout, base comparison, PR metadata and
  pre-fetched comments **excluding `_lilith_safe/`**; PRs touching that tree
  are skipped unless Jun separately approves a workflow change. Registering
  the `CLAUDE_CODE_OAUTH_TOKEN` GitHub Actions secret in `magi-knowledge`
  remains a Jun operation from Secret Manager `CLAUDE_CODE_OAUTH_TOKEN_PR_REVIEW`.

## 2026-12-08 (BOREAS retired; no local LLMs on TIALA)
* **Decision (Jun, 2026-12-08)**: retire [BOREAS](system/plm-units/boreas.md)
  and stop running local LLMs on TIALA. Evidence read the same day: weekly
  `CALL_FAILED` session rates up to 86–100% (weeks of 10-12, 10-19, 11-16),
  almost all HTTP 502/524 through the `magi-ollama` tunnel; 14 entries /
  −$218 realized since 2026-10-02.
* **Docs**: `boreas.md` → `unit_status: retired`, `status: draft` (retirement
  edit, needs Jun's re-verification); roster moves to the retired table;
  the docs record that magi-core#751 (proposed, not merged or deployed as of
  this entry) adds `ollama` to `DEPRECATED_PROVIDERS`. Draft concepts edited
  directly:
  `cloudflare` (`magi-ollama` has no PLM consumer; deletion pending),
  `tiala-host` (new *Local LLM retirement* section with the clean-up order;
  the 2026-11-25 `llama-server` / Bonsai plan marked superseded),
  `aka-memory`, `secrets-inventory`, `adam`, `model-consolidation` (TIALA
  runtime plan superseded), `magi-model-health-check`, `plm-lifecycle-watch`.
  Stable `magi-core`, `magi-moni` and `sophia-5` (surge `SECONDARY_JOB`
  inheritance) get unverified pointers only. The magi-core side is
  dogmaai/magi-core#751 (proposed, not deployed as of this entry).
* **Dependencies found**: the deployed `magi-core-boreas` job binds both
  Ollama secrets until Jun deletes it, and magi-moni's plm-lifecycle-watch
  still reads Ollama and binds both `OLLAMA_BASE_URL` and `OLLAMA_AUTH_TOKEN`
  (magi-moni#63; its version check reportedly runs unconditionally). The job
  deletion and the magi-moni change (watchlist, version check, both bindings
  removed from workflow and service) come before the tunnel and secret
  deletions — order in `tiala-host`.
* **Out of scope**: the `magi-bridge` tunnel stays — it is still
  magi-moomoo's live fallback route.
* **Scope**: documentation only; no `verified` entry added; no schema, guard,
  trading-mode or LILITH change. Base `df0e82728cc47559d9ef843c6579025cbbd65815`.

## 2026-12-08 (OKF v0.2 optional-family conformance)
* **Update by devin/cloud — not human-verified**: strengthened the local OKF
  tooling against upstream v0.2 (`GoogleCloudPlatform/knowledge-catalog`
  `62432a095456147ee71e70ac6e4dc0d2dea3ac30`). The zero-dependency parsers now
  read the indented block mapping/sequence subset used by `sources`,
  `parameters`, `executor` and `attester`; advanced YAML features remain
  unsupported. Review follow-up: tab indentation is rejected consistently in
  both parsers, and anchors / aliases are parse errors rather than plain
  strings. The workbench parser lives in dependency-free
  `scripts/okf_frontmatter.mjs` so the conformance test can execute the same
  implementation with the runner's Node runtime. `okf_lint.py` and the
  workbench validate the optional
  provenance and Attested Computation families when present: timestamp-valued
  keys need explicit UTC offsets, `usage_count` needs a usage window, source
  entries need `resource`, Attested Computation needs `runtime` plus exactly
  one computation source. Added `scripts/test_okf_v02_conformance.py` to the
  conformance workflow. `sources[].author` is shape-checked as a non-empty
  string rather than forced into §7 because the upstream normative text and
  its `team:ga4-docs` example currently disagree. The export digest preamble
  was also corrected from OKF v0.1 / flat-frontmatter wording to v0.2. No
  existing concept content was changed.

## 2026-12-08 (QWEN switched to qwen4-max)
* **Update by claude/cloud — not human-verified**: [QWEN](system/plm-units/qwen.md)
  (stable → draft) records the `qwen-plus` → `qwen4-max` switch from
  magi-core#750 (Jun asked for the switch on 2026-12-06 if the cost increase
  was negligible; merged and auto-deployed the same day). It adds the
  `QWEN_MODEL` override, `enable_thinking: false`, model history
  (attribution by `llm_metrics.model`; no statistics reset, since
  model-cohorting is not in force), the `lib/qwen-rates.js` cost
  accounting, and the first-day result: 87.2% cache hit and $0.447
  for 96 calls. The [registry](system/plm-units/index.md) row and the
  `cost_usd` note in [llm_metrics](system/echidna-tables/llm-metrics.md)
  now record that qwen rows before 2026-12-06 overstate the real cost by
  about 2×. The registry's *Model changes and cohort identity* section,
  which still described model-cohorting as in force, now records Jun's
  2026-11-07 decision not to apply it.

## 2026-12-06 (CHERUBIM logical host naming)
* **Creation by devin/cloud — not human-verified**: Jun designated the MacBook
  Air connected to TIALA as `CHERUBIM`. Added draft
  [cherubim-host](system/services/cherubim-host.md) with canonical public
  forms (`CHERUBIM` in prose, `cherubim` when a lowercase machine-safe form is
  required, `cherubim-host` for infrastructure labels) and no operational role
  assignment. Host-private identifiers stay outside this public repository.

## 2026-12-03 (OKF pin bump auto-merge)
* **Update by claude/cloud — not human-verified**: magi-core#745 (Jun:
  "pinのbump PRは自動マージにして") makes `okf-pin-bump.yml` squash-merge its
  bump PR when `npm run test:okf` and `npm test` pass against the new pin; a
  failure leaves the PR open for review. Recorded on the `GITHUB_TOKEN` row of
  [secrets-inventory](system/services/secrets-inventory.md). Background: bump
  PR magi-core#730 sat unmerged from 2026-11-21, leaving the pin 12 days
  behind (magi-core#744).
* Follow-up (magi-core#748): the first auto-merge (#747) landed while
  #745's deploy was building, and `deploy.yml` stale-blocked that deploy (no
  runtime change was lost — only the workflow and the pin differed). The
  workflow now auto-merges only from main, only on the tested base, and never
  while a drift-check / deploy run is active on main.

## 2026-12-03 (l1-5.md verified)
* **Verified by human:jun** (2026-12-03T04:46:00Z, Jun's "Ok" in the Claude session, recorded by claude/cloud): [l1-5](system/guards/l1-5.md) returns draft → stable with the *In-flight exposure* section of magi-knowledge#249.

## 2026-12-02 (L1.5 in-flight exposure documented)
* **Update by claude/cloud — not human-verified**: [l1-5](system/guards/l1-5.md)
  (stable → draft) gains an *In-flight exposure* section — stage-1 working
  orders / intents / reservations, option A pre-dispatch re-check, option B
  Firestore reservation (magi-core#729 (4)), their non-blocking store-error
  handling, and the PANIC trend-lane fail-closed exception (magi-core#742:
  stage-1 lookups as well as the re-check / reservation — the stage-1 part
  was added to #742 after the 2026-11-30 entry above). Raised by Devin's
  review of magi-knowledge#246/#247: the l6.md trend-lane text recorded
  there cites l1-5.md for this non-blocking behaviour, which l1-5.md did not
  yet describe.

## 2026-11-30 (l6.md verified)
* **Verified by human:jun** (2026-11-30T21:13:00Z, Jun's "Ok" in the Claude session, recorded by claude/cloud): [l6](system/guards/l6.md) returns draft → stable, including the PANIC trend-lane fail-closed paragraph (magi-core#742) Jun was shown verbatim before approving.

## 2026-11-30 (L6 trend lane verified; PANIC lane fails closed)
* **Verified by human:jun** (2026-11-30, recorded by claude/cloud on Jun's
  instruction "1 承認" for the magi-knowledge#246 content, the OKF PR that
  recorded magi-core#740/#741):
  [vix-regime](system/constitution/vix-regime.md) returns draft → stable
  (body unchanged since #246). [l6](system/guards/l6.md) stays **draft**:
  the PANIC fail-closed paragraph below was written by Claude after that
  approval and awaits Jun's own review (COLLABORATION.md: `verified` records
  Jun's actual review act).
* Same message, Jun's decision "2 パニックのときだけ止める": a PANIC
  trend-lane BUY fails closed when the in-flight re-check / reservation
  cannot run (magi-core#742); EXTREME_FEAR keeps the L1.5
  non-blocking default. l6.md records it in place of the former open item.

## 2026-11-28 (L6 trend lane, `L6_TREND`)
* **Update by claude/cloud — not human-verified**: records magi-core#740
  (merged): the L6 trend lane — EXTREME_FEAR/PANIC BUYs that pass a
  VIX-falling + symbol-uptrend check, capped at 4.5% / 2.25% of equity.
  Jun decided on 2026-11-28 to enable it (`L6_TREND=live`) immediately
  (magi-core#741; units stay `TRD_ENV=SIMULATE`, paper).
  * [l6](system/guards/l6.md) (stable → draft): new *Trend lane* section;
    the PANIC rule now excepts trend-lane BUYs.
  * [vix-regime](system/constitution/vix-regime.md) (stable → draft): PANIC
    row and a *Trend exception* paragraph matching the `L6_TREND=live`
    prompt line in `magi-core/lib/constitution.js`.
  * [trades-shadow](system/echidna-tables/trades-shadow.md): new
    `trade_mode` `L6_TREND` and its `order_id` format.

## 2026-11-27 (`CALL_FAILED` rows leave the `thought_embeddings` target)
* **Update by claude/cloud — not human-verified**:
  [thought-embeddings](system/echidna-tables/thought-embeddings.md) records
  magi-core#739 (merged on Jun's request): the shared embedding target now
  excludes `action = 'CALL_FAILED'` — their reasoning is the error text — for
  both the daily sync and the evaluator's coverage check. The 216 rows
  already embedded (NULL labels, outside the L5 read set) stay in the table;
  deleting them is listed as open.
