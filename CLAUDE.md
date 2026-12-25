# cloud-security-mindset — Claude conventions

A shared knowledge base for cloud-native security work. Every discussion is pinned to a `{control, scope}` pair:

1. **Control** — a best practice from the [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) (`SECxx-BPyy`).
2. **Scope** — one of the **4Cs**: **code, cloud, cluster, container** (plus `cross` for genuinely multi-scope work).

The same control is a different conversation in each scope. Keeping them separate is the point of the repo.

## Skills

Each skill's own `SKILL.md` is the authority on how it works. This file only says *when* to reach for one.

| Skill | Reach for it when |
| --- | --- |
| `security-compass` | The user opens a new topic, or no pin exists yet. Maps topic → `{control, scope}`, loads prior notes, emits the pin. |
| `update-memory` | Anything should be written into `memory/`. **Owns every write to that tree** — other skills delegate to it rather than carrying their own copy of the format. |
| `assess-aws` | `/assess-aws` — scoring a live AWS account against the think-cnap framework. |
| `doc-context` | Registering, scanning, or re-indexing external HTTP doc sources. |
| `doc-writing` | Writing or revising documentation, in this repo or for Confluence/Google Docs. |
| `delivery-management` | Delivery planning, prioritization, scope trade-offs, coaching; and the delivery self-assessment. |
| `disc-persona` | Picking or changing the DISC "buddy" persona. |

**Reference files are subagent-only when they are catalogs.** A file under `.claude/skills/*/reference/` that holds many entries of which one gets used (`security-pillar.md`, `personas.md`, the delivery frameworks) must be read by a subagent so the unchosen entries never enter main context. A reference file read whole on every run (`assess-aws`'s rubric and API contract) is not a catalog — read it directly. The skill that owns the file says which it is.

## Memory

```
memory/security/<domain>/<sec-id>/<scope>.md   # the core tree; seven domain folders
memory/security/<domain>/_domain/<scope>.md    # domain-wide notes; `_domain` reserved
memory/decisions/<slug>.md                     # cross-cutting, maps to no SEC control
memory/docs/                                   # external source registry + link index (lazy)
memory/delivery/                               # delivery self-assessment (lazy)
memory/assessments/                            # assess-aws working state (lazy)
```

- **`memory/` is local by default.** `.gitignore` excludes everything under it except `README.md` and `.gitkeep`, so a clone gets the structure and the skills but none of the notes. Sharing one file is an explicit opt-in: `git add -f <path>`.
- **Never describe a project save as "shared with colleagues"** unless the user has opted that file in. "Project memory" means *in the repo working tree*, not *synced*.
- **"Update memory" means the in-repo `memory/` tree**, never the private auto-memory directory — unless the user says *private* or *personal*.
- Entry format, destination resolution, and source capture live in `update-memory`. Don't restate them here.

## Working conventions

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

## Session-start gate

At the start of a new conversation, before the first substantive response, resolve these **in order**. Run each check yourself — a cheap `ls` or `Read` — and invoke the skill **only** when the check says to. Loading a skill body to ask a question the check already answered is the thing this gate is written to avoid.

**1. Persona.** `Read` `agent_persona.md` in the auto-memory directory (path is in the memory section of the system prompt) and adopt that tone silently. If absent → invoke `disc-persona`. "change buddy" / "смени бадди" re-triggers it any time.

**2. External docs.** `ls memory/docs/sources.md`.
- Absent → ask in one line whether to register HTTP doc sources. Invoke `doc-context` **only on yes**.
- Present → read it (it is small) and compare each `Last scan` with today. Any older than **7 days** → offer a rescan. Invoke `doc-context` **only on yes**.
- Never blocks. Skipping is always valid.

**3. Compass.** If no `**Active control:**` / `**Active domain:**` line exists anywhere in the transcript, invoke `security-compass` before answering — whatever the topic, repo maintenance included. Treat the first substantive message as the topic statement.
- This one **blocks**: continue only once the pin is emitted, or the user chooses **Proceed without a control** (the skill's Step 5). That option is the sanctioned exit for non-security work — note *no pin* explicitly and carry on.

**4. Delivery self-assessment.** `ls memory/delivery/self-assessment.md`.
- Absent → offer the skippable intake in one line. Invoke `delivery-management` **only on yes**.
- Present → an `Explore` subagent returns its ≤3-line summary plus any `## Open questions`; surface those in one line and move on. Don't re-ask.
- Never blocks.
