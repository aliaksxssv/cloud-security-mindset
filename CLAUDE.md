# cloud-security-mindset — Claude conventions

This repo is a shared knowledge base for cloud-native security work, organized along two axes:

1. **Control** — a specific best practice from the [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) (`SECxx-BPyy`).
2. **Scope** — one of the **4Cs** of cloud-native security: **code, cloud, cluster, container** (plus `cross` for genuinely multi-scope discussions).

Every discussion is pinned to a `{control, scope}` pair. The skill at `.claude/skills/security-compass/` enforces this.

## The skill: `security-compass`

Activates whenever the user signals a new topic (e.g. "new topic", "let's discuss", "switch topic", or whole-domain phrasing like "review data protection") — and at conversation start whenever no pin exists yet (see the session-start gate below). Workflow:

1. **Closes the previous discussion** — drafts a 3–6 bullet summary and asks whether to save it. Destinations:
   - **Project memory** (in-repo, **local only — not synced**) → `memory/security/<domain>/<sec-id>/<scope>.md` *(appended, never overwritten)*.
   - **User memory** (private) → the auto-memory directory named in the memory section of the system prompt.
2. **Maps the new topic** via an `Explore` subagent against the catalog at `.claude/skills/security-compass/reference/security-pillar.md`. The subagent returns both the BP control AND the detected scope (with confidence and cues).
3. **Confirms** both axes with the user. If scope is unknown or low-confidence, the skill explicitly asks before pinning.
4. **Loads prior notes** scope-first: primary file (`<domain>/<sec-id>/<scope>.md`), then sibling-scope files for the same control — and, when a doc index exists under `memory/docs/index/`, pulls matching external links via subagents (Step 4b).
5. **Pins** the active `{control, scope}` pair with a line of the form:
   ```
   **Active control:** SEC08-BP02 — Enforce encryption at rest  (domain: data-protection, scope: cloud)
   ```
   This pin lasts until the next new-topic trigger.

Mid-discussion the user may say *"switch scope to <X>"* — the skill re-emits the pin with the new scope and reloads prior notes for that scope, without re-running the matcher.

## The skill: `assess-aws`

Where `security-compass` organizes what the team *knows*, `assess-aws` at `.claude/skills/assess-aws/` measures what a live AWS account *does*. Invoked by `/assess-aws` (or "assess aws", "score my aws account", "check our aws maturity"). It:

1. Requires `THINKCNAP_API_TOKEN`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` in the environment — it never prompts for or stores credentials.
2. Fetches the [think-cnap](https://thinkcnap.org) framework, drills down domain → control → measure, and scores each selected measure `0–3` from read-only AWS CLI evidence or a targeted tooling question.
3. Submits the scores to thinkcnap.org after an explicit review gate.
4. **Files the findings into `memory/security/`** — measure ids are `SECxx-BPyy-AWS-nnn`, so each finding appends a dated section to `<domain>/<sec-id>/<scope>.md` (scope defaults to `cloud`; CI/dependency/bug-bounty measures are `code`, EKS `cluster`, image/registry `container`). Those notes are what `security-compass` later surfaces as **Prior context**.

The two skills are complementary and do not chain automatically: an assessment never emits a pin. Discussing a finding afterwards is an ordinary new-topic trigger.

## The skill: `update-memory`

`.claude/skills/update-memory/` owns every write into `memory/`. Invoked on demand — "update memory", "save to memory", "remember this", "write this down" — at any point, without switching topics.

**Its primary destination is a control note under `memory/security/<domain>/<sec-id>/<scope>.md`.** That is the repo's core tree and the default assumption for any "update memory" request. `memory/decisions/` is the fallback for content that maps to no `SECxx-BPyy`, not the main path.

**"Update memory" always means the in-repo `memory/` tree**, never the user's private auto-memory directory. Route to auto-memory only when the user says *private*, *personal*, or *don't put that in the repo*.

An entry carries four things, any of which may be empty but none of which may be invented:

1. **Decisions** — what was decided and why, including rejected options and the reason. A decision without its rationale gets re-litigated.
2. **Core facts** — durable things that took effort to establish, not readable from code, config, or git history.
3. **Open questions** — so the next session doesn't mistake a gap for a settled answer.
4. **Sources** — every external page, repo, or ticket that informed the discussion: Confluence, Google Docs, repositories, vendor docs, tickets — each with *why it matters*, not just a bare URL. Never credentials; access hints only.

Destination is resolved by the cheapest route: an **active pin** first; then a **control the user named outright** ("save this under SEC08-BP02" — never re-run the matcher over an id you were given); then the `security-compass` **matcher**, confirming both axes. Only when no `SECxx-BPyy` fits does it fall back to `memory/decisions/<slug>.md`. New HTTP sources are offered to `doc-context` for indexing, so the next discussion of that control surfaces them automatically.

`security-compass` Step 1 delegates its save to this skill rather than carrying its own copy of the format.

## Memory layout

```
memory/security/
├── README.md
├── security-foundations/
├── identity-and-access-management/
├── detection/
├── infrastructure-protection/
├── data-protection/
├── incident-response/
└── application-security/

memory/decisions/      # cross-cutting decisions, no SEC control
memory/docs/           # external source registry + per-domain link index
memory/delivery/       # delivery self-assessment
memory/assessments/    # assess-aws working state
```

- **`memory/` is local by default and does not sync with the remote.** `.gitignore` excludes everything under `memory/` except `README.md` files and `.gitkeep` placeholders, so a fresh clone gets the structure and the skills but none of the notes. Sharing a specific note is an explicit opt-in: `git add -f memory/security/<domain>/<sec-id>/<scope>.md`.
- One folder per control: `memory/security/<domain>/<sec-id>/`.
- One file per scope inside: `cloud.md`, `code.md`, `cluster.md`, `container.md`, `cross.md` — created on demand.
- Domain-wide notes live under `memory/security/<domain>/_domain/<scope>.md` (`_domain` is reserved).
- Entries are **appended** as dated sections (`## YYYY-MM-DD — <short title>`). Author comes from `git config user.name`, or `claude session` if unset.
- The delivery self-assessment lives at `memory/delivery/self-assessment.md` — current-state facts (company & external compliance, security team size & skills, budget posture) gathered by the `delivery-management` skill at the first conversation and reused by its triangle intake. Unlike the discussion logs above, its sections are **updated in place**, each ending with `_Last updated: YYYY-MM-DD_`; skipped questions are tracked under `## Open questions` and re-offered later. Created lazily on first save.
- External doc context lives under `memory/docs/`: `sources.md` (registered HTTP sources, access hints — never secrets — last-scan dates, scan stats) and `index/<domain-slug>.md` (links/anchors mapped to Security Pillar controls, consumed by `security-compass` Step 4b). Maintained by the `doc-context` skill; index files are read only by subagents. Created lazily.
- Cross-cutting decisions that map to no SEC control live at `memory/decisions/<slug>.md` — repo conventions, tooling choices, process calls. One file per decision, appended dated sections, same entry format as the rest of `memory/`. A reversal is a new dated section in the same file, never an edit to the old one. Written by `update-memory`; see `memory/decisions/README.md`.
- Assessment working state lives at `memory/assessments/user-profile.md` — cached tooling answers, business context, and per-AWS-account findings written by the `assess-aws` skill. Git-ignored like all of `memory/`, and the last file that should ever be opted back in: it names a real account id next to its weaknesses. It never holds credentials. Shareable conclusions from an assessment are filed into `memory/security/<domain>/<sec-id>/<scope>.md` like any other note (skill Step 10).

## For Claude (working conventions)

- **Run the session-start gate first.** In a fresh session — or any transcript with no pin — don't start substantive work until the checks in the session-start gate section below have resolved: persona loaded/picked, external doc sources registered or staleness-checked (skippable), `{control, scope}` pinned (or the user explicitly chose to proceed without a control), and — on the very first conversation only — the delivery self-assessment offered (every answer skippable).
- **Honour the pin.** If a `**Active control:**` or `**Active domain:**` line appears earlier in the transcript, all subsequent work stays scoped to that `{control, scope}` pair. Cite both briefly when making non-obvious recommendations (e.g. *"aligned with SEC03-BP02 / cluster"*).
- **Scope matters as much as control.** Don't mix advice from different scopes in one answer unless the pin is `scope: cross`. If the user's question wanders into another scope, surface the mismatch and offer to switch scope.
- **Don't re-invoke `security-compass` mid-discussion.** Only on a fresh new-topic signal — or on a scope-only switch ("switch scope to <X>"), which uses a shorter path.
- **Skills with catalog/reference files must read them via subagents.** Any skill in `.claude/skills/*/reference/` or `.claude/skills/*/references/` holds multi-entry reference data where only one entry ends up used. Route both the catalog scan and (where applicable) the materialization of the chosen entry through subagents so the unchosen entries never enter main context. Applies to `security-compass` (Security Pillar catalog → matcher subagent), `disc-persona` (personas catalog → summarizer + materializer subagents), `delivery-management` (framework references → delegation-protocol subagents), `doc-context` (source scans and `memory/docs/index/` lookups → scan/lookup subagents that map content against the Security Pillar catalog), and to any future skill of the same shape. **Exception — whole-file contracts.** `assess-aws`'s `reference/maturity-scale.md` (scoring rubric) and `reference/thinkcnap-api.md` (API contract) are single-entry documents read in full on every run, not catalogs with unchosen entries; read them directly. The multi-entry payload in that skill is the framework JSON fetched at runtime, which stays out of main context via a scratch file queried with `python3`/`jq`.
- **Live-environment work is read-only, credentials come from the environment.** `assess-aws` queries a real AWS account: every check is a describe/list/get call bounded by the `SecurityAudit` managed policy, and `THINKCNAP_API_TOKEN` / AWS keys are read from environment variables only — never prompted for, never written to a file, never echoed (mask as `***`). Ambiguous evidence is recorded as **skipped**, never scored — a fabricated `0` becomes a permanent `initial_maturity` baseline. Submission to thinkcnap.org is an outward-facing action: it happens only after the explicit review gate.
- **The pin is transcript-only.** It doesn't survive new sessions. Durable knowledge belongs in `memory/`, written via `update-memory`.
- **Capture sources as you go.** When a discussion leans on an external page — Confluence, a Google Doc, a repo, vendor docs, a ticket — note the link and *why it mattered* so `update-memory` can record it. Reconstructing which document drove a decision is the most expensive part of resuming a topic, and the part most reliably lost.
- **Project vs user memory.** Default save destination is project — `memory/` in the repo working tree. Both destinations are now local: project memory is git-ignored by default (above), so "project" means *in the repo, visible in the working tree, portable if the user chooses to share it* — not *automatically shared*. Fall back to user memory (the auto-memory directory) when the content is personal, or when it should survive independently of this checkout. Never describe a project save as "shared with colleagues" unless the user has opted that file in with `git add -f`.

## Session-start gate (persona + docs + compass + assessment)

At the very start of every new conversation, before your first substantive response, run the checks below **in order** — tone, then external context sources, then topic, then delivery context. No discussion continues until they have resolved.

### 1. Persona check (DISC "buddy")

Check for `agent_persona.md` in your auto-memory directory (the path is given in the "auto memory" section of your system prompt).

- **If it exists**, `Read` it once and adopt the described tone for the rest of the session. Do not announce the load; just start speaking in that voice.
- **If it does not exist**, invoke the `disc-persona` skill at `.claude/skills/disc-persona/` so the user can pick one. The skill writes the file and hands back the adopted persona block.

The persona modifies **tone and style only**. It never overrides these guardrails:

- No emojis unless the user explicitly asks for them.
- Cite `file_path:line_number` when referencing code.
- Confirm before destructive or hard-to-reverse actions.
- Prefer edits to new files; don't create documentation files unless asked.
- Honour any `**Active control:**` / `**Active domain:**` pin from `security-compass`.

The user can change persona at any time by saying "change buddy" / "смени бадди" — those phrases trigger the `disc-persona` skill, which overwrites the persona file. To reset to no persona, delete `agent_persona.md`.

The subagent-only rule for `.claude/skills/*/reference/*.md` (see the working-conventions section above) applies here too: `personas.md` is read by the skill's subagents, never main context.

### 2. External docs check (doc-context)

Check whether `memory/docs/sources.md` exists:

- **If it does not exist** (very first conversation), invoke the `doc-context` skill at `.claude/skills/doc-context/` so the user can register HTTP-based documentation sources (Confluence, Google Docs, wikis, policy portals describing the current state of security controls or security policies) — or skip. Registered sources are scanned by **background subagents** that map found sections/anchors to Security Pillar domains and controls in `memory/docs/index/`; the conversation continues while they run.
- **If it exists**, read it (it is small) and compare each source's `Last scan` date with today. If any is older than **7 days**, offer a rescan — the skill suggests which sources to prioritize based on the stats recorded at scan time. Never rescan without asking.

This check never blocks: skipping registration or a rescan is always valid.

### 3. Compass check ({control, scope} pin)

Next: if no `**Active control:**` / `**Active domain:**` line exists anywhere in the transcript, invoke the `security-compass` skill **before answering — regardless of topic**, including repo-maintenance requests. Treat the user's first substantive message as the topic statement.

The discussion continues only once the skill has emitted the pin — or the user has explicitly chosen **"Proceed without a control"** (the skill's no-match step). That option is the sanctioned exit for non-security work: the clarification exchange still happens, the user decides, and the session is unblocked with an explicit *no pin* note.

### 4. Delivery self-assessment (current state & constraints)

After the pin is resolved, check whether `memory/delivery/self-assessment.md` exists:

- **If it does not exist** (very first conversation), invoke the `delivery-management` skill's self-assessment flow: skippable questions about company & external compliance, security team size & skills, and budget posture. Answers are persisted to that file via a subagent; every question can be skipped.
- **If it exists**, have an `Explore` subagent return its ≤3-line summary plus the `## Open questions` list — never load the full file into main context. If any questions are still open, surface them in a single line (*"2 assessment questions still open — say 'resume assessment' whenever"*) and move on. Don't re-ask.

Unlike checks 1 and 3 this gate never blocks: skipping every question is a valid outcome. Skipped dimensions are re-offered later — on "resume assessment", or one-at-a-time when a delivery decision actually needs the missing answer.
