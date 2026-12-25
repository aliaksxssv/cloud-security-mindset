---
name: update-memory
description: Write this conversation's decisions and rationale, durable facts, open questions and source links into the repo's memory/ tree — a control note at memory/security/<domain>/<sec-id>/<scope>.md, or memory/decisions/ when no control fits. Use for "update memory", "save to memory", "remember this", "write this down", "save this discussion", "add to the knowledge base", or "record this under SECxx-BPyy". Means the in-repo tree unless the user says private.
---

# Update local memory

Turn what this conversation established into an entry someone can pick up cold months later — including the person who wrote it.

**The main destination is a control note under `memory/security/`.** That tree is the repo's reason for existing: knowledge indexed by `{control, scope}`. Everything below applies to control notes first; `memory/decisions/` is the fallback for the minority of content that maps to no `SECxx-BPyy`.

**"Update memory" always means the in-repo `memory/` tree.** Not the auto-memory directory in the user's home. Use auto-memory only when the user says *private*, *personal*, or *don't put that in the repo*.

## What an entry must carry

The test for every line: *would a reader resuming this topic in six months have to re-derive this?* If yes, it belongs. If they could read it off the code, the config, or git history, leave it out.

1. **Decisions** — what was decided and **why**, including options rejected and the reason. A decision without its rationale gets re-litigated.
2. **Core facts** — durable things that took effort to establish: how the environment is actually configured, a constraint that isn't obvious, a number someone had to go find.
3. **Open questions** — what is still unresolved, so the next session doesn't mistake a gap for a settled answer.
4. **Sources** — every external doc, page, repo, or ticket that informed the discussion. This is the part most often lost, and the most expensive to reconstruct.

Omit a section that is genuinely empty. Never invent one to fill the shape.

## Sources — capture these deliberately

Before writing, scan the conversation for anything external that was consulted or cited, and ask the user for what was consulted outside it:

| Kind | Record |
|---|---|
| Confluence / wiki | Page title, URL with anchor if a specific section mattered, space |
| Google Docs | Doc title, URL, what it governs (policy? design? runbook?) |
| Repository | Repo URL, and the path/file if a specific one mattered |
| Vendor / AWS docs | Title, URL — pin a versioned URL when the vendor has one |
| Ticket / PR | Id and URL |
| Person | Role, not name — *"the platform team's on-call"*, not an individual |

Record **why each link matters**, not just the link. `https://…/SEC-Encryption-Policy` is nearly useless; *"mandates CMK for regulated data — the reason we rejected SSE-S3"* is the actual knowledge.

**Never record credentials, tokens, or session URLs containing them.** Access hints only (*"needs VPN"*, *"auth via $CONFLUENCE_TOKEN"*).

## Workflow

### Step 1 — Determine the destination

**Default — a control note.** Resolve `{control, scope}` by the cheapest route available, in this order:

1. **An active pin** (`**Active control:**` / `**Active domain:**` earlier in the transcript) — use it directly, no questions.
2. **The user named a control** ("save this under SEC08-BP02", "put it in detection/cluster") — use what they said. Ask only for the missing axis; never run the matcher over an id the user already gave you.
3. **Neither** — run the `security-compass` matcher (Step 2 of that skill) to propose `{control, scope}`, and confirm both axes before writing.

Paths:

```
memory/security/<domain-slug>/<sec-id>/<scope>.md      # control mode, e.g. data-protection/sec08-bp02/cloud.md
memory/security/<domain-slug>/_domain/<scope>.md       # domain mode  — `_domain` is reserved
```

`<sec-id>` is the lowercased best-practice id. Scope matters as much as the control — the same BP is a different note in each; when the content genuinely spans scopes write `cross`, not an arbitrary pick.

**Fallback — no control fits.** Only when the content maps to no `SECxx-BPyy` at all (repo conventions, tooling choices, process calls): `memory/decisions/<slug>.md`. Offer the control route first; take this one when the user confirms it, or when the topic is plainly not about a security control.

**Append to an existing file** — the user names the path; use it as given.

Other reserved destinations, used only when the content is plainly theirs:
- `memory/docs/sources.md` — a new external source registry entry (see Step 4).
- `memory/profile.md` — facts about the company and working preferences; **updated in place**, not appended. Owned by the `cloud-security-profile` skill.
- `memory/assessments/` — assessment files and reports; owned by the `cloud-security-assess` skill.

### Step 2 — Draft and confirm

Draft the entry, show it, and ask: **Save** / **Edit first** / **Change destination** / **Cancel**. Never write without showing the draft — the user is the only one who knows what is worth keeping.

### Step 3 — Write

`mkdir -p` the folders. If the file is new, write the header once:

```markdown
# SECxx-BPyy — <control title>  ·  scope: <scope>
AWS doc: <link>
```

(`_domain` files: `# <Domain name> — domain-wide notes · scope: <scope>`. `memory/decisions/` files: `# <Decision title>`.)

Then **append** — never overwrite, never reorder existing sections:

```markdown
## <YYYY-MM-DD> — <short title>
**Author:** <git config user.name, else "claude session">

**Context:** <1–2 lines: what prompted this>

**Decisions**
- <what was decided> — <why>; rejected <alternative> because <reason>

**Core facts**
- <durable fact that would otherwise need re-deriving>

**Open questions**
- <what is still unresolved>

**Sources**
- <title> — <url#anchor> — <why it matters> (confluence | google-doc | repo | vendor-doc | ticket)
```

Get the date from `date +%F` — never guess it. Author from `git config user.name`.

### Step 4 — Register new external sources

If the entry recorded any HTTP source not already in `memory/docs/sources.md`, offer to register it with the `doc-context` skill. That indexes its sections against Security Pillar controls, so `security-compass` Step 4b surfaces the page automatically the next time this control comes up — rather than only for whoever reads this one note.

Skip the offer silently when no new HTTP source appeared.

### Step 5 — Report, and flag sharing

State the path written and the section title. Then, because **`memory/` is git-ignored by default**, add one line: the entry is local only, and sharing it is `git add -f <path>`. Don't nag — say it once.

## Notes

- **Append, never overwrite.** Existing sections are other people's work, including your past self's.
- **One entry per invocation.** If the conversation covered two unrelated topics, write two entries to two paths, and say so.
- **Date from `date +%F`.** A wrong date makes the whole file untrustworthy.
- **Write for a cold reader.** No "as discussed above", no pronouns pointing at the transcript. The transcript will be gone.
- **Don't duplicate the repo.** Skip anything readable from code, config, or git history. Record the *decision* and the *why*, not the diff.
- **Sources are not optional when they exist.** If the discussion leaned on an external page and it is not in the entry, the entry is incomplete.
- **vs `doc-writing`.** "Remember this" and "document this" are near-synonyms with opposite destinations. If the user names an artifact — a README, a page, a doc — it is `doc-writing`. If they name none, the destination is `memory/` and it is this skill.
