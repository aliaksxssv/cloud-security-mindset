# Security knowledge base

This folder is a living team knowledge base of security discussions and decisions, organized along two axes:

1. **What** — a specific control from the [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) (one of ~62 best practices like *SEC08-BP02 Enforce encryption at rest*).
2. **Where** — one of the **4Cs** scopes that give this repo its name: **code, cloud, cluster, container** (or `cross` when a discussion genuinely spans multiple).

The same control is a very different conversation in each scope — *least privilege* in AWS IAM is not the same as in Kubernetes RBAC, container runtime caps, or application-level authorization. Keeping them in separate files preserves precision.

## Layout

```
memory/security/<domain>/<sec-id>/<scope>.md
```

- `<domain>` — one of the seven Security Pillar areas (folders here).
- `<sec-id>` — lowercased best-practice id, e.g. `sec08-bp02`.
- `<scope>` — `code` | `cloud` | `cluster` | `container` | `cross`.

Example:

```
memory/security/data-protection/sec08-bp02/
├── cloud.md
├── code.md
├── cluster.md
├── container.md
└── cross.md
```

Domain-wide notes (when a discussion covers a whole domain rather than one BP) live under:

```
memory/security/<domain>/_domain/<scope>.md
```

`_domain` is reserved — never used as a `<sec-id>` slug.

## File format

Each scope file starts with a stable header (written once on first save):

```markdown
# SEC08-BP02 — Enforce encryption at rest  ·  scope: cloud
AWS doc: https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/sec_protect_data_rest_encrypt.html
```

Entries are **appended** as dated sections — never overwritten:

```markdown
## 2026-06-30 — Default encryption rollout plan
**Author:** Jane Doe

**Context:** review on 2026-06-15 flagged unencrypted buckets.

**Decisions**
- Default all S3 buckets to SSE-S3 — covers the compliance requirement at zero key-management cost; rejected SSE-KMS for now because per-request KMS charges on the log buckets were prohibitive.

**Core facts**
- 14 of 61 buckets were unencrypted; all 14 were pre-2024 and in the legacy account.

**Open questions**
- Whether the regulated-data buckets need CMK — depends on the retention policy, unanswered.

**Sources**
- Data Encryption Standard §4.2 — https://confluence.example.com/x/AbCd#encryption-at-rest — mandates CMK for regulated data; the reason SSE-KMS stays on the table (confluence)
- AWS: Protecting data with server-side encryption — https://docs.aws.amazon.com/… — SSE-S3 vs SSE-KMS cost model (vendor-doc)
```

Sections may be omitted when genuinely empty — never padded. **Sources** is the section most often skipped and the most expensive to reconstruct: record *why* each link mattered, not just the URL.

Manual edits are welcome — stick to this format so the skill can keep parsing the file.

## How entries land here

- **On demand**: say *"update memory"* at any point. The `update-memory` skill (`.claude/skills/update-memory/`) drafts the entry, asks you to confirm, and appends it here — no need to switch topics first.
- **Automatically**: via the `security-compass` skill when a discussion wraps up. It drafts the summary and hands the write to `update-memory`, so both routes produce the same format.
- **Manually**: edit the file directly.

## Why this exists

So future you doesn't have to re-derive context every time a security topic comes up. Each entry is short, dated, and pinned to one control × scope — easy to skim, easy to cite, organized exactly the way AWS organizes its own guidance.

These files are **git-ignored by default** — they stay in your working tree and do not reach the remote. Share one deliberately with `git add -f <path>`.
