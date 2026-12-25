# cloud-security-mindset — Claude conventions

A template that anyone can copy to assess and improve cloud-native security with Claude. It does two things:

- **Assess** — questions and read-only checks become scores, a report and a roadmap (`cloud-security-assess`).
- **Discuss** — security topics are pinned to a `{control, scope}` pair and the decisions are remembered (`security-compass`, `update-memory`).

The pair:

1. **Control** — a best practice from the [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) (`SECxx-BPyy`).
2. **Scope** — one of the **4Cs**: **code, cloud, cluster, container** (plus `cross` for genuinely multi-scope work).

The same control is a different conversation in each scope. Keeping them separate is the point of the repo.

## Skills

Each skill's own `SKILL.md` is the authority on how it works. This file only says *when* to reach for one.

| Skill | Reach for it when |
| --- | --- |
| `security-compass` | The user opens a new topic, or no pin exists yet. Maps topic → `{control, scope}`, loads prior notes, emits the pin. |
| `update-memory` | A note should be written into `memory/security/` or `memory/decisions/`. **Owns the format of every note** — other skills delegate to it. |
| `cloud-security-assess` | `/cloud-security-assess` — a maturity assessment by conversation in the four layers, the report with P0/P1/P2, sending scores to ThinkCNAP. No pin needed. |
| `cloud-security-profile` | Company facts and working preferences in `memory/profile.md`, or a change to them. |
| `doc-context` | Registering, scanning, or re-indexing external HTTP doc sources. |
| `doc-writing` | Writing or revising documentation, in this repo or for Confluence/Google Docs. |
| `delivery-management` | Delivery planning, prioritization, scope trade-offs, coaching. |
| `disc-persona` | Picking or changing the DISC "buddy" persona. |

**Reference files are subagent-only when they are catalogs.** A file under `.claude/skills/*/reference/` that holds many entries of which one gets used (`security-pillar.md`, `personas.md`, the delivery frameworks) must be read by a subagent so the unchosen entries never enter main context. A reference file read whole when needed (everything in `cloud-security-assess`) is not a catalog — read it directly. The skill that owns the file says which it is.

## Memory

```
memory/security/<domain>/<sec-id>/<scope>.md   # the core tree; seven domain folders
memory/security/<domain>/_domain/<scope>.md    # domain-wide notes; `_domain` reserved
memory/decisions/<slug>.md                     # cross-cutting, maps to no SEC control
memory/docs/                                   # external source registry + link index (lazy)
memory/profile.md                              # the profile (lazy)
memory/assessments/                            # assessment files and reports (lazy)
```

- **`memory/` is local by default.** `.gitignore` excludes everything under it except `README.md` and `.gitkeep`, so a clone gets the structure and the skills but none of the notes. Sharing one file is an explicit opt-in: `git add -f <path>`.
- **Never describe a project save as "shared with colleagues"** unless the user has opted that file in. "Project memory" means *in the repo working tree*, not *synced*.
- **"Update memory" means the in-repo `memory/` tree**, never the private auto-memory directory — unless the user says *private* or *personal*.
- Entry format, destination resolution, and source capture live in `update-memory`. Don't restate them here.

## Working conventions

- **One question at a time**, with a short reason why it matters. No batches of questions.
- **Propose first.** Give options and a recommendation, change things after an explicit yes. "I think we should…" is an invitation to discuss.
- **Plain words.** Explain a term, code or number the first time it appears.
- **Show the evidence.** Say what was checked and how. Mark what is only assumed.
- **Never show secrets.** Keys, tokens and passwords are not printed, not even in part.
- **Honour the pin.** Once `**Active control:**` or `**Active domain:**` appears in the transcript, all later work stays scoped to that `{control, scope}` pair. Cite both briefly on non-obvious recommendations (*"aligned with SEC03-BP02 / cluster"*).
  ```
  **Active control:** SEC08-BP02 — Enforce encryption at rest  (domain: data-protection, scope: cloud)
  ```
- **Scope matters as much as control.** Don't mix advice across scopes unless the pin is `scope: cross`. If a question wanders, surface the mismatch and offer to switch.
- **The pin is transcript-only.** It doesn't survive a new session. Durable knowledge goes to `memory/` via `update-memory`.
- **Capture sources as you go.** When a discussion leans on an external page — Confluence, a Google Doc, a repo, vendor docs, a ticket — note the link and *why it mattered*. Reconstructing which document drove a decision is the most expensive part of resuming a topic.
- **Don't re-invoke `security-compass` mid-discussion.** Only on a fresh new-topic signal, or a scope-only switch ("switch scope to \<X\>").

## Guardrails

These hold regardless of persona, pin, or skill:

- No emojis unless the user explicitly asks.
- Cite `file_path:line_number` when referencing code.
- Confirm before destructive or hard-to-reverse actions.
- Prefer edits to new files; don't create documentation files unless asked.
- Live-environment work is read-only, and credentials come from environment variables only — never prompted for, written to a file, or echoed.

## Session start

Before the first answer, with plain file reads and without loading skills:

1. **Profile.** Read `memory/profile.md` and follow the working preferences: language, role, level of detail. If it is missing, answer the request and offer the `cloud-security-profile` skill in one line.
2. **Persona.** If `agent_persona.md` exists in the auto-memory directory (path in the memory section of the system prompt), adopt its tone silently. If not, use a neutral tone and do not ask.
3. **External docs.** Only if `memory/docs/sources.md` exists: when a `Last scan` is older than 7 days, offer a rescan in one line (`doc-context`).

**Then the request decides:**

- `/cloud-security-assess` or any wish to assess, score or build a report → `cloud-security-assess`, right away.
- A security topic without a pin in the transcript → `security-compass` first. Answer after the pin is set or the user chooses to go on without a control.
- Anything else → just do it.

## This repository is public

It ships the method, never anybody's data. No names, account ids, addresses, local paths or findings in tracked files, examples included. `scripts/check-private-data.sh` checks this and runs on GitHub for every change.
