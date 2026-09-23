---
name: assess-aws
description: Run a read-only AWS security assessment against the think-cnap framework, score each measure 0–3 with CLI evidence, submit the scores to thinkcnap.org, and offer to file the findings into this repo's memory/security/<domain>/<sec-id>/<scope>.md tree. Invoke when the user says "/assess-aws", "assess aws", "run an aws assessment", "score my aws account", "check our aws maturity", "submit to thinkcnap", or asks how mature a specific SECxx-BPyy control is in their live AWS account. Credentials are read from environment variables only — never prompted, never written to disk.
---

# AWS maturity assessment (think-cnap)

Assess a live AWS environment against the [think-cnap](https://thinkcnap.org) security framework, score each measure with read-only AWS CLI evidence, submit the scores to thinkcnap.org, and — because measure IDs are `SECxx-BPyy-AWS-nnn` — file the evidence into this repo's control × scope memory tree so `security-compass` surfaces it as **Prior context** in later discussions.

## Files this skill uses

- **Rubric** — `.claude/skills/assess-aws/reference/maturity-scale.md`: the 0–3 scale, field semantics, `initial_maturity` preservation rule.
- **API contract** — `.claude/skills/assess-aws/reference/thinkcnap-api.md`: the source of truth for thinkcnap.org endpoints, auth, and schemas. Never duplicate endpoints or schemas inline.
- **Profile** — `memory/assessments/user-profile.md`: cached tooling answers, business context, and prior findings. **Git-ignored** — it holds a real AWS account id. Never holds credentials.
- **Knowledge base** — `memory/security/<domain-slug>/<sec-id>/<scope>.md`: where confirmed findings are filed (Step 10).

Both reference files are **whole-file contracts read directly** — they are not multi-entry catalogs, so the repo's subagent-only rule for `.claude/skills/*/reference/` does not apply to them. The framework JSON fetched in Step 2 *is* multi-entry and is kept out of main context by the scratch-file discipline below.

## Guardrails

- **Credentials live in environment variables only.** Never prompt for them, never read them from a file, never write them anywhere, never echo them. Mask as `***` if they must be referenced. Use `$THINKCNAP_API_TOKEN`, `$AWS_ACCESS_KEY_ID` etc. in commands — never inline the values.
- **Read-only AWS.** Every check must be a describe/list/get call. If assessing a measure appears to need a mutating call, skip the measure and say why.
- **No invented scores.** Ambiguous evidence is a skip, not a guess.
- **Confirm before submitting.** Step 8 POSTs to an external service; Step 7's review gate is mandatory.

## Workflow

### Step 1 — Verify credentials are set in the environment

```bash
for v in THINKCNAP_API_TOKEN AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION; do
  [ -n "${!v}" ] && echo "$v: set" || echo "$v: MISSING"
done
```

Required:

- `THINKCNAP_API_TOKEN` — thinkcnap.org → Integrations → API Token
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` — IAM user/role with `arn:aws:iam::aws:policy/SecurityAudit` attached
- `AWS_DEFAULT_REGION`

If any are missing, stop and instruct the user to export them before re-invoking — e.g. `! export THINKCNAP_API_TOKEN=… AWS_ACCESS_KEY_ID=… AWS_SECRET_ACCESS_KEY=… AWS_DEFAULT_REGION=…` in the Claude Code prompt.

Then read `memory/assessments/user-profile.md` for **non-credential context only**: prior tooling answers (re-ask rules in Step 4b), `## Context` (Step 5), and prior findings. Treat nothing in that file as a credential source.

### Step 2 — Fetch the framework from thinkcnap.org

Read `.claude/skills/assess-aws/reference/thinkcnap-api.md` for the contract, then call `GET /api/integrations/get-user-aws-maturity` authenticating with `$THINKCNAP_API_TOKEN`.

**Context economy** — the response carries every domain, control and measure, of which only a handful get assessed. Write it to the session scratchpad and query it with `python3`/`jq` rather than printing the whole payload:

```bash
curl -s -H "Authorization: Bearer $THINKCNAP_API_TOKEN" \
  "https://thinkcnap.org/api/integrations/get-user-aws-maturity" \
  -o "$SCRATCH/framework.json"
python3 -c "import json;d=json.load(open('$SCRATCH/framework.json'));[print(x['id'],x['name'],len(x['controls'])) for x in d['domains']]"
```

(`$SCRATCH` = the scratchpad directory named in the system prompt.) If the API errors, stop and report it.

### Step 3 — Verify AWS access

```bash
aws sts get-caller-identity
```

Save `Account` — it is the `aws_account_id` for submission and the section key in the profile. If this fails, stop and report the credential error.

### Step 3b — Ask what to assess (drill-down)

One level at a time; wait for the answer before going deeper. Print only the level being asked about — never the whole framework.

**Level 1 — domains.** List domains and ask: a number (`3`), several (`1,3`), or `all`.

**Level 2 — controls** (once per selected domain). List that domain's controls and ask: codes (`SEC04-BP01`), several, or `all`.

**Level 3 — measures** (only when a control has more than one). List them and ask: ids (`SEC04-BP01-AWS-001`), several, or `all`. Skip this level for single-measure controls.

Build the flat measure list only once scope is confirmed at every level. Do not start assessing before that.

### Step 4 — Assess each measure

For each measure, in order:

**4a — Determine what to check.** Read the measure's `measure` name and `comment` from the framework JSON — both are context for what the control requires and what good looks like. Reason about which read-only AWS CLI commands would evidence it: which services implement it, which config/status fields indicate adoption level. If it cannot be evidenced via CLI (external tooling or process), plan a targeted user question instead.

**4b — Run the checks.** Execute the CLI commands. For non-CLI measures, ask the user directly (e.g. *"Do you use a SIEM? If so, which one?"*).

**Before asking any tooling question**, check `## Tooling` in `memory/assessments/user-profile.md`:
- answer present and recorded **≤ 1 month ago** → use it silently, do not ask;
- missing or **> 1 month old** → ask, then write the answer back under `## Tooling` with today's date as `(last confirmed: YYYY-MM-DD)`.

**4c — Score.** Assign a score only on confident evidence — clear CLI output (empty list, specific config field present/absent) or a definitive user answer detailed enough to separate maturity levels. Use the measure's `comment` when interpreting results. Score against `.claude/skills/assess-aws/reference/maturity-scale.md`.

Ambiguous, incomplete, or "I don't know" → mark the measure **skipped** with the reason. Never infer a score from insufficient data.

Write a one-line `key_finding` for every measure, scored or skipped (e.g. *"Multi-region trail exists but log file validation is disabled"*, *"Skipped — user does not know if SIEM is configured"*).

**4d — Append to the profile.** Under `## Assessment findings → AWS account <account_id> — <region>` in `memory/assessments/user-profile.md` (create the section if absent):

1. A summary-table row: `| measure_id | description | initial | present | desired | date |`. Skipped measures get a row marked `SKIPPED` with the reason and are **not** submitted.
2. A detail block:
   ```
   #### <measure_id> — <measure name>
   - **Score:** <score> (<label from the maturity scale>)
   - **Key finding:** <one line>
   - **Affected resources:** <ARNs, or "None" if not configured>
   - **Why this score:** <which CLI output or user answer drove it>
   - **Action items:** prioritized concrete remediation steps
   ```

### Step 5 — Determine desired-maturity context

`desired_maturity` is per measure, derived from company context. Check `## Context` in the profile:

- present and **≤ 1 month old** → use silently, skip to Step 6;
- present but **> 1 month old** → show the saved values, ask to confirm or update;
- missing → ask all four before proceeding:

```
1. Business type?
   [a] Fintech / Banking / Insurance / Healthcare — high compliance, strict targets
   [b] E-commerce / SaaS / Media / Gaming — moderate compliance, balanced targets
   [c] Internal tooling / Early-stage startup / Non-regulated SMB — lighter targets
2. Cloud security engineers working on AWS? (1 / 2–5 / 5+)
3. Security tooling?
   [a] Open-source (Prowler, Trivy, Sigma rules)
   [b] AWS native (GuardDuty, Security Hub, Config)
   [c] Commercial (Wiz, Orca, Lacework, etc.)
4. Improvement timeframe? (6 months / 12 months / 18+ months)
```

If `memory/delivery/self-assessment.md` exists, it already answers compliance posture, team size/skills and budget — have an `Explore` subagent return its ≤3-line summary and pre-fill questions 1–3 from it rather than re-asking. Confirm the pre-filled values; do not assume them silently.

Then save/overwrite `## Context` in the profile:

```markdown
## Context (last updated: YYYY-MM-DD)

- **Business type:** <value>
- **Security engineers:** <value>
- **Tooling:** <value>
- **Timeframe:** <value>
```

### Step 6 — Calculate final values

For each measure:

```
if measure is not applicable:
  initial_maturity = present_maturity = desired_maturity = -1
else:
  present_maturity = score from Step 4
  initial_maturity = existing.initial_maturity if already set, else present_maturity   # never overwrite
  desired_maturity = value from Step 5
```

See the rubric for the `initial_maturity` preservation rule.

### Step 7 — Review gate (mandatory before submission)

```
## Assessment Results

| measure_id          | Description | Initial | Present | Desired | Key Finding                  |
|---------------------|-------------|---------|---------|---------|------------------------------|
| SEC04-BP01-AWS-001  | CloudTrail  | 1       | 2       | 3       | Log file validation disabled |

  [1] Submit these results to thinkcnap.org
  [2] Edit a value before submitting (type: edit SEC04-BP01-AWS-001 present=3)
  [3] Cancel
```

Apply edits, then proceed. Never skip this gate — Step 8 sends data to an external service.

### Step 8 — Submit to thinkcnap.org

`POST /api/integrations/update-measure` per the contract, once per measure, authenticating with `$THINKCNAP_API_TOKEN`. Omit measures where `present_maturity` is `-1` and measures marked skipped. Check each response and report errors before continuing to the next measure.

### Step 9 — Report

- Table with all three maturity levels per measure.
- **Key risks:** measures where `present_maturity` is `0`.
- **Top recommendations:** sorted `impact: high` + `effort: low` first.
- **Progress:** measures where `present_maturity > initial_maturity`.
- Link: `https://thinkcnap.org`.

### Step 10 — File findings into the knowledge base

The assessment produced dated, evidenced notes about specific controls — exactly what `memory/security/` exists to hold. Offer to file them.

**Map each measure to a path.** `<sec-id>` is the lowercased `SECxx-BPyy` prefix of `measure_id`; `<domain-slug>` comes from the SEC number, not from the API's domain name:

| SEC | domain-slug |
|---|---|
| SEC01 | `security-foundations` |
| SEC02, SEC03 | `identity-and-access-management` |
| SEC04 | `detection` |
| SEC05, SEC06 | `infrastructure-protection` |
| SEC07, SEC08, SEC09 | `data-protection` |
| SEC10 | `incident-response` |
| SEC11 | `application-security` |

**Scope** defaults to `cloud` — the evidence is AWS-service configuration. Override per measure when the evidence is not cloud-plane: CI/pipeline scanners, dependency and secret scanning, bug bounty and secure-coding measures are `code`; EKS/Kubernetes-evidenced measures are `cluster`; image/registry/runtime measures are `container`. Propose the non-default scopes in one batch and let the user correct them before writing.

**Then `AskUserQuestion`:**

- **File all scored findings** *(Recommended)* — one appended section per measure.
- **File only measures scoring below desired** — the gaps worth discussing later.
- **Pick a subset** — user names the measure ids.
- **Skip** — findings stay in the profile and on thinkcnap.org only.

**Write format** — `mkdir -p` the folders, write the standard header on first creation, then **append** (never overwrite) a dated section per `memory/security/README.md`:

```markdown
## <YYYY-MM-DD> — AWS assessment: <measure name>
**Author:** <git config user.name, else "claude session">
- **Score:** present <n> / desired <n> (initial <n>) — <label>
- **Evidence:** <the CLI check or user answer behind the score>
- **Affected resources:** <ARNs or "None">
**Why:** automated think-cnap assessment of AWS account <account_id> (<region>).
**Decisions / outcomes:** <the action items>
```

All of `memory/` is git-ignored by default, so the account id does not reach the remote from either the profile or `memory/security/`. It is still written to the working tree in plain text — say so once if the user has not already accepted it, and note that opting a note in with `git add -f` would publish it.

This step does not pin a control. If the user wants to discuss a finding afterwards, that is a normal `security-compass` new-topic trigger.

## Notes

- **Read-only by design.** The `SecurityAudit` managed policy is the intended permission boundary; the skill never needs more.
- **Skipped ≠ zero.** A skip means the evidence was insufficient. Submitting a `0` for it would be a fabricated baseline that `initial_maturity` then preserves forever.
- **The profile is machine-local.** All of `memory/` is git-ignored by default; the profile additionally holds raw evidence naming a real AWS account and its weaknesses. Durable conclusions belong in `memory/security/` (Step 10), which is where a user would opt in from if they ever chose to share one.
