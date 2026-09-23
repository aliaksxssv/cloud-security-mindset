# Decisions

Cross-cutting decisions that belong to no single Security Pillar control — repo conventions, tooling choices, process calls.

## Why this folder exists

`memory/security/` files are indexed by `{control, scope}`, which is the right shape for security knowledge and the wrong shape for everything else. A decision like *"memory is local by default"* maps to no `SECxx-BPyy`, so without this folder it would either be forced into an unrelated control or lost. One file per decision, so a decision can be read — and revisited — on its own.

## How entries land here

Written by the `update-memory` skill (`.claude/skills/update-memory/`) when a discussion produces a decision with no active control pin, or by hand. One file per decision:

```
memory/decisions/<slug>.md
```

Each file opens with `# <Decision title>` and carries appended dated sections, same format as the rest of `memory/`:

```markdown
## YYYY-MM-DD — <short title>
**Author:** <name>

**Context:** <what prompted this>

**Decisions**
- <what was decided> — <why>; rejected <alternative> because <reason>

**Core facts**
- <durable fact that would otherwise need re-deriving>

**Open questions**
- <still unresolved>

**Sources**
- <title> — <url> — <why it matters> (confluence | google-doc | repo | vendor-doc | ticket)
```

A decision that is later reversed gets a **new dated section in the same file**, not an edit to the old one. The history is the point.

## Who reads this

Anyone picking the topic back up — most often the person who wrote it, months later. Write for a reader who has no access to the conversation that produced the entry.

Like everything under `memory/`, these files are **git-ignored by default**. Share one deliberately with `git add -f memory/decisions/<slug>.md`.
