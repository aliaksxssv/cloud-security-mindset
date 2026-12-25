# Report: assessment file, priorities, publishing

## Assessment file

`memory/assessments/<YYYY-MM-DD>-<name>.json`. Save it after every answer, so that an interrupted assessment can continue. A full example: `examples/demo.json`.

```json
{ "company": "Example Corp", "date": "2026-12-25", "language": "en",
  "measures": {
    "SEC02-BP03-CODE-002": {
      "present": 0, "desired": 3,
      "finding": "Repositories are not scanned for secrets.",
      "risk": "A key pushed by mistake stays valid until somebody notices it.",
      "action": "Turn on secret scanning with push protection for all repositories",
      "evidence": "Interview" },
    "SEC09-BP03-CLUSTER-001": { "present": -2 },
    "SEC08-BP01-CLOUD-001": { "skipped": "waiting for the platform team" } } }
```

| Field | Rule |
|---|---|
| `present`, `desired` | required for a score, 0 to 3. `present: -2` alone means not applicable |
| `initial` | only when the user names an earlier starting point. Otherwise the first `present` becomes the baseline |
| `finding` | what is true today, one or two sentences |
| `risk` | what can happen because of it, in plain words. Needed for measures that can become P0 |
| `action` | the next step, starts with a verb, can be finished and checked |
| `evidence` | `Interview` or `Read-only check` |
| `priority` | only when the user changes the calculated one |
| `skipped` | why there is no score |

**Keep identifiers out.** No account ids, ARNs, IP addresses, host names, people's names or keys: write "two old databases", not their names. The script refuses the patterns it can recognize; the rest is on you.

**Other languages.** Write the texts in the language of the profile, set `language`, add a translated `title` to a measure, and translate the fixed texts with a `labels` object. The keys are in `LABELS` in `scripts/report.py`; keep the `{placeholders}`.

## Priorities

Impact and effort come from ThinkCNAP. Only assessed measures below their target get a priority.

| Priority | Rule | When |
|---|---|---|
| P0 | high impact and present = 0, at most 10 | within 30 days |
| P1 | every other measure with high impact. Those that did not fit into P0 come first | within 3 months |
| P2 | medium and low impact | later |

Inside a group: lower effort first, then the larger gap. The limit exists because most measures have high impact, and fifty urgent tasks are the same as none. The user has the last word: a changed priority goes into the assessment file.

## Publishing

1. Build the page: `assess.py report <framework> <assessment> memory/assessments/<same name>.html`. It is one file and loads nothing from outside.
2. Ask whether to publish it as a Claude artifact or keep the file only. The page describes security weaknesses, so this is the user's decision every time.
3. On yes, publish that file with the artifact tool. A new artifact is private to the user. Say so, and say that sharing is up to them. For a repeated assessment, ask whether to update the earlier page or make a new one.
4. If no artifact tool is available, or the user says no, give the path of the file. It opens in any browser.
