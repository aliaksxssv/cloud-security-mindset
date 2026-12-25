# cloud-security-mindset

Find out how mature your cloud, Kubernetes, container and code security is, and what to fix first, by talking to [Claude Code](https://claude.com/claude-code).

Claude asks questions in plain words. You get a report with the main risks and a roadmap: P0 for the next 30 days, P1 for three months, P2 for later.

![Example report with a radar of seven security domains and the gaps in four layers](images/report.png)

*An example with invented data.*

## Start

You need Claude Code and Python 3.9 or newer.

```bash
git clone https://github.com/aliaksxssv/cloud-security-mindset.git
cd cloud-security-mindset
claude
```

Then type `/cloud-security-assess`. No account and no cloud access is needed, and you can stop and continue at any time.

## Get more out of it

- **Fewer questions.** If `aws`, `kubectl` or `gh` works in your terminal, Claude can check facts itself. It only reads, and asks first.
- **Track progress.** With a free [ThinkCNAP](https://thinkcnap.org) account the scores are saved there. Copy the API token from *Attack Simulation → Deployment → Settings* and set it before starting Claude:

  ```bash
  read -rs THINKCNAP_API_TOKEN && export THINKCNAP_API_TOKEN
  ```

- **Discuss and remember.** Say `let's discuss Kubernetes audit logs` to go deeper into a topic, and `update memory` to keep the decisions.
- **Make it yours.** Say `set up my profile` to choose your language and level of detail.

## Your data

![Profile, questions, scores, report. Optionally the scores go to ThinkCNAP and the findings to local notes](images/how-it-works.svg)

Answers and reports stay in `memory/` on your computer, outside git. Claude processes them like any conversation. Only scores go to ThinkCNAP, and only after you say yes. Keys and tokens are never saved.

## License

[Apache 2.0](LICENSE). The ThinkCNAP name is not covered. Control names come from the AWS Well-Architected Framework; this project is not affiliated with AWS.
