---
name: cloud-security-assess
description: Security maturity assessment by conversation, in four layers (cloud, cluster, container, code), against the ThinkCNAP framework. Asks questions, optionally checks AWS, Kubernetes and GitHub read-only, scores measures 0–3, builds a report with a radar, risks and a P0/P1/P2 roadmap, and can send the scores to thinkcnap.org. Use for "/cloud-security-assess", "assess our security", "run an assessment", "how mature is our cloud/cluster/container/code security", "score SECxx-BPyy", "build the report", "submit to thinkcnap", "continue the assessment", "проведи ассессмент".
---

# Security maturity assessment

Claude asks, the user answers, and the answers become scores, a report and a roadmap. The framework comes from [ThinkCNAP](https://thinkcnap.org): over a hundred measures in seven AWS Security Pillar domains and four layers.

This skill does not need a control pin. Nothing is required to start: no ThinkCNAP account, no cloud access.

| Optional | What it adds |
|---|---|
| `THINKCNAP_API_TOKEN` | saved scores are loaded, new ones can be submitted |
| Working `aws`, `kubectl` or `gh` access | Claude checks facts itself and asks fewer questions |

## Rules

- **One question at a time**, with one sentence on why it matters. Explain terms the user may not know.
- **No invented scores.** "I don't know" and unclear evidence mean *skipped*, never `0`.
- **Read-only checks.** Only list, get and describe calls, and only in environments the user has named. If a measure would need a change to be checked, ask instead.
- **Secrets stay in the environment.** Never ask for a key or token in the chat, never print one, never write one to a file, never read credential files.
- **Nothing leaves the computer without a yes.** Submitting scores and publishing the report are two separate questions.

## Files

- `scripts/assess.py`: fetch, list, review, submit, report. Python 3.9+, no packages to install. Run it instead of writing API calls by hand.
- `reference/maturity-scale.md`: read before scoring.
- `reference/report.md`: the assessment file, the priorities, publishing. Read before saving the first answer.
- `reference/thinkcnap-api.md`: read only when a call fails.
- `memory/assessments/`: results. Local, not in git.

`S` below is `.claude/skills/cloud-security-assess/scripts/assess.py`, `F` is `framework.json` in the session scratchpad, `A` is the assessment file.

## Steps

### 1. Prepare

1. Read `memory/profile.md`. If it is missing, offer the `cloud-security-profile` skill in one line. A skipped profile is fine: ask for a missing fact when it is needed.
2. Look for an unfinished file in `memory/assessments/*.json` and offer to continue it.
3. Run `python3 S fetch F`. It says how many measures were loaded and whether saved scores were found. The file is large: query it with `list`, do not print it.

If there is no token, say once that the result can still become a report. To add one, the user closes Claude Code, runs the lines below in the same terminal and starts it again. A variable set from inside the session does not reach later commands.

```bash
read -rs THINKCNAP_API_TOKEN && export THINKCNAP_API_TOKEN
claude
```

### 2. Choose the scope

Ask for the layer first (Cloud, Cluster, Container, Code), then for the depth:

- **Quick** (recommended the first time): the measures of the layer with high impact that are not assessed yet.
- **Full**: all measures of the layer.
- **Selected**: domains, controls or single measures.

Leave out layers the profile rules out, and propose marking them as not applicable. Say how many questions to expect.

`python3 S list F --layer code` shows the measures, `--domain 3` narrows it down, `--id SEC04-BP01-CLOUD-001` shows one measure with its guidance.

### 3. Assess, one measure at a time

1. Read the guidance of the measure (`list --id`). It says what good looks like.
2. **Check first, if access exists.** Work out which read-only commands show the state. Before the first check in an environment, name the account or cluster (`aws sts get-caller-identity`, `kubectl config current-context`) and get a yes. For AWS, the managed policy `SecurityAudit` is enough.
3. **Otherwise ask.** Use `AskUserQuestion` with a single question. Say what is being asked in plain words and offer concrete answers for levels 0 to 3. The user can type "don't know" or "does not apply" instead, so mention both in the question.

   > **Question 3 of 15. Secrets in code**
   > A key that reaches a repository can be used by anyone who sees it. Do you check your code for secrets? If you are not sure or this does not apply, just say so.
   > No · Sometimes, by hand · Yes, in some repositories · Yes, in all of them

4. Score by `reference/maturity-scale.md`. Choose `desired` from the profile and explain it only when it is not obvious.
5. Save the answer to the assessment file right away. For a high-impact gap also write `risk` and `action`.

Do not ask again what the profile or an earlier answer already says. After about ten questions offer a break: the file keeps the progress.

### 4. Review

Run `python3 S review F A` and show the table: scores, priorities, findings, skipped measures. Ask what to change, including the priorities. Apply the changes and show the table again.

### 5. Submit to ThinkCNAP (only with a token)

Ask whether to send the scores. Only the three scores per measure are sent, no findings or evidence. On yes:

```bash
python3 S submit F A --confirmed
```

Report failures as they are. An account that already has a starting point (`initial`) keeps it.

### 6. Report

Build and publish it as described in `reference/report.md`. Then summarize in the chat: the main risks, the first three steps, what is still unknown.

### 7. Keep the findings

Offer once to save the findings as control notes, so that `security-compass` shows them in later discussions. On yes, hand them to `update-memory`: one entry per measure, at `memory/security/<domain-slug>/<sec-id>/<layer>.md`.

- `<sec-id>` is the start of the measure id in lower case, for example `sec04-bp01`.
- `<layer>` is the layer of the measure, the scope is never guessed.
- `<domain-slug>` comes from the Domains table in `.claude/skills/security-compass/reference/security-pillar.md`.
