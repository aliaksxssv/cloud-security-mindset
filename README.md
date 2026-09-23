# cloud-security-mindset

A knowledge base for cloud-native security, organized along two axes:

- **What** — a specific control from the [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) (`SECxx-BPyy`, e.g. *SEC08-BP02 Enforce encryption at rest*).
- **Where** — one of the **4Cs** of cloud-native security:
  - **Code** — application source: SAST/DAST/SCA, dependencies, secrets in code, secure-coding, PR review
  - **Cloud** — cloud-provider services: AWS/GCP/Azure resources, IAM, KMS, networking, account/org guardrails
  - **Cluster** — orchestrator: Kubernetes (EKS/GKE/AKS), RBAC, NetworkPolicies, control-plane, service mesh
  - **Container** — image + runtime: Dockerfiles, base images, registries, image scanning, runtime hardening
  - *(plus `cross` for discussions that genuinely span ≥2 scopes)*

The same control is a very different conversation in each scope — *least privilege* in AWS IAM is not the same as in Kubernetes RBAC, container runtime caps, or application authorization. Keeping these separate preserves precision.

![How it works: a question passes through four lenses — Security Pillar control, 4Cs scope, delivery, persona — and comes back as grounded advice, saved to local memory](images/how-it-works.png)

## Layout

```
memory/security/<domain>/<sec-id>/<scope>.md

# example
memory/security/data-protection/sec08-bp02/cloud.md
memory/security/data-protection/sec08-bp02/cluster.md
```

The seven `<domain>` folders match the AWS Security Pillar's best-practice areas:

| Folder | Covers |
| --- | --- |
| `security-foundations/` | SEC01 |
| `identity-and-access-management/` | SEC02, SEC03 |
| `detection/` | SEC04 |
| `infrastructure-protection/` | SEC05, SEC06 |
| `data-protection/` | SEC07, SEC08, SEC09 |
| `incident-response/` | SEC10 |
| `application-security/` | SEC11 |

Each file is append-only: every new discussion adds a `## YYYY-MM-DD — <short title>` section. Manual edits are welcome — see [`memory/security/README.md`](memory/security/README.md) for the entry format.

## How notes get added

1. **Via Claude Code.** This repo ships a project-local skill (`security-compass`) that runs inside [Claude Code](https://claude.com/claude-code). On every new topic it: (a) maps your question to a {control, scope} pair, (b) asks you to confirm, (c) surfaces any prior notes for that pair (and lists sibling-scope notes for the same control), (d) at the end offers to append a fresh summary to `memory/security/`. Conventions for Claude are documented in [`CLAUDE.md`](CLAUDE.md).
2. **By hand.** Open the relevant `<scope>.md`, add a new `## YYYY-MM-DD — <short title>` section. Commit.
3. **From a live AWS account.** The `assess-aws` skill scores your real environment and files each finding into the same tree — see [Measuring a live AWS account](#measuring-a-live-aws-account--assess-aws) below.
4. **On demand, mid-conversation.** Say *"update memory"*. The `update-memory` skill records the decisions, the durable facts, the open questions, and — the part usually lost — the external sources behind them: Confluence pages, Google Docs, repos, vendor docs, tickets, each with a note on why it mattered. Decisions that map to no SEC control land in `memory/decisions/`.

## Using the skill — examples

Open Claude Code in this repo and use any of the trigger phrases below. The skill activates automatically; no slash command needed.

### Start a discussion on a specific topic

```
> let's discuss kubernetes logging
```

The skill spawns a read-only subagent to match the topic against the Security Pillar catalog, then confirms with you:

```
Proposed mapping:
  Domain     : Detection
  Control    : SEC04-BP01 — Configure service and application logging
  Scope      : cluster   (cues: kubernetes)
  Confidence : control=high, scope=high
Alternatives : SEC04-BP02, SEC04-BP03
```

After you confirm, it loads any prior notes from `memory/security/detection/sec04-bp01/cluster.md` and pins the discussion:

```
**Active control:** SEC04-BP01 — Configure service and application logging  (domain: detection, scope: cluster)
```

Every subsequent answer stays scoped to that pair until you switch topic.

### Discuss a whole domain

```
> review detection in general
```

```
> talk about data protection
```

Pins the *domain* rather than a single BP. Saves land under `memory/security/<domain>/_domain/<scope>.md`.

### Switch scope mid-discussion (no re-matching)

```
> switch scope to cloud
```

Re-emits the pin with the new scope and reloads prior notes for that scope. The control stays the same — useful when the same BP looks different from the cluster vs. cloud side (e.g. SEC03 least-privilege in IAM vs. Kubernetes RBAC).

### Switch to a new topic — closes the previous one first

```
> new topic: KMS key rotation
```

Before mapping the new topic, the skill drafts a 3–6 bullet summary of what was just discussed and asks where to save it:

- **Project memory** (in-repo, local — not synced) — appended to `memory/security/<domain>/<sec-id>/<scope>.md`
- **User memory** (private) — written to your personal `~/.claude/projects/.../memory/`
- **Edit summary first** or **Skip**

Then it runs the same map → confirm → load-prior → pin flow for the new topic.

### Other phrases that trigger the skill

- `"new discussion"`, `"next topic"`, `"change subject"`, `"switch topic"`
- `"I want to discuss X"`, `"start a discussion about X"`, `"talk about X"`
- `"discuss the whole X"`, `"X in general"`, `"review X"` (domain mode)

Follow-up turns inside an already-pinned discussion don't re-trigger the skill — just keep asking questions normally.

## Measuring a live AWS account — `/assess-aws`

Discussion notes capture what the team *decided*. The `assess-aws` skill captures what an AWS account *actually does*, scored against the [think-cnap](https://thinkcnap.org) framework — and files the result into the same `{control, scope}` tree, so the next conversation about a control starts from evidence instead of memory.

### Prerequisites

- A thinkcnap.org account with an API token (thinkcnap.org → Integrations → API Token)
- An IAM user or role with the AWS managed policy `arn:aws:iam::aws:policy/SecurityAudit` attached — every check the skill runs is read-only
- The region you want to assess

Credentials are read from environment variables **only**. The skill never prompts for them and never writes them to disk:

```bash
export THINKCNAP_API_TOKEN="..."
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_DEFAULT_REGION="eu-west-1"
```

In Claude Code you can set them for the session with the `!` prefix: `! export THINKCNAP_API_TOKEN=… AWS_ACCESS_KEY_ID=…`.

### Running it

```
> /assess-aws
```

The flow: verify credentials → fetch the framework → verify AWS access → drill down **domain → control → measure** → score each selected measure `0–3` from CLI evidence (or one targeted tooling question) → confirm business context for realistic targets → **review table before anything is sent** → submit to thinkcnap.org → file findings into `memory/security/`.

```
| measure_id          | Description | Initial | Present | Desired | Key Finding                  |
|---------------------|-------------|---------|---------|---------|------------------------------|
| SEC04-BP01-AWS-001  | CloudTrail  | 1       | 2       | 3       | Log file validation disabled |

  [1] Submit these results to thinkcnap.org
  [2] Edit a value before submitting
  [3] Cancel
```

### How findings reach the knowledge base

Measure ids carry the control: `SEC04-BP01-AWS-001` → `memory/security/detection/sec04-bp01/cloud.md`. After submitting, the skill offers to append a dated section per measure — score, the CLI evidence behind it, affected resources, and action items. Scope defaults to `cloud`; CI/dependency/bug-bounty measures land in `code.md`, EKS ones in `cluster.md`, image and registry ones in `container.md`.

An assessment does **not** pin a control. To discuss a finding, use a normal trigger phrase (`> let's discuss cloudtrail log validation`) and `security-compass` will surface the freshly filed note as prior context.

### What is not shared

Nothing. `memory/` is git-ignored in full (see [Memory is local by default](#memory-is-local-by-default)) — both the raw profile at `memory/assessments/user-profile.md`, which names a real AWS account id alongside its weaknesses, and the curated notes filed under `memory/security/`. Ambiguous evidence is recorded as *skipped*, never scored, so no invented `0` becomes a permanent baseline.

## Why this exists

Security knowledge usually evaporates: it lives in Slack threads, ticket comments, and people's heads. Forcing every discussion into a stable AWS-defined slot **and** a 4Cs scope turns one-off conversations into something you can find, cite, and build on later — without confusing cloud advice with cluster advice.

The notes stay on your machine by default (see below). What the repo shares is the *method* — the skills, the taxonomy, the file format — not the contents.

## Memory is local by default

`memory/` is git-ignored except for `README.md` files and `.gitkeep` placeholders. Clone this repo and you get the skills, the folder structure, and the conventions — no notes, no assessment findings, no doc index.

That is deliberate: the notes describe real environments and their weaknesses, which is not something to push to a remote by accident. Sharing a specific file is an explicit, per-file decision:

```bash
git add -f memory/security/detection/sec04-bp01/cloud.md
```

To share the knowledge base wholesale instead, delete the `/memory/**` block from `.gitignore` — and re-read what is in `memory/assessments/` before you do.

## Getting around

- [`CLAUDE.md`](CLAUDE.md) — conventions for Claude Code (and humans) working in this repo.
- [`memory/security/README.md`](memory/security/README.md) — file format and tree organization.
- [`.claude/skills/security-compass/`](.claude/skills/security-compass/) — the skill itself, including the full Security Pillar catalog and scope-detection cues used for topic mapping.
- [`.claude/skills/assess-aws/`](.claude/skills/assess-aws/) — the live-account assessment skill, its 0–3 scoring rubric, and the thinkcnap.org API contract.
- [`memory/assessments/README.md`](memory/assessments/README.md) — what the assessment profile holds and why it stays out of git.
