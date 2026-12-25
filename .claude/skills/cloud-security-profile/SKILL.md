---
name: cloud-security-profile
description: Create or update the user's profile in memory/profile.md — company, compliance, team size, technology, security tools, budget, timeframe, and how the user wants to work with Claude (language, role, level of detail). Other skills read it instead of asking again. Use for "set up my profile", "update my profile", "we moved to X", "answer in <language>", "explain in more/less detail", "заполни профиль", "обнови профиль".
---

# Profile

One file with the facts that every skill needs: `memory/profile.md`. The user answers once, `cloud-security-assess` and `delivery-management` read it. The file is local and not in git.

## Create

1. Say what it is for in one sentence and that every question can be skipped.
2. If `memory/delivery/self-assessment.md` or `memory/assessments/user-profile.md` exists from an earlier version of this repository, offer to take the answers from there. Copy only the facts from the template below, no findings and no account ids.
3. Ask the nine questions **one at a time**, "Question N of 9", with a few typical answers to choose from. Start with the last three: they change how the rest is asked.
4. Show the result, ask for corrections, save.

## Update

Change only what the user named and set today's date on that line. When a skill relies on a line older than six months, or on tools older than three months, it confirms that line in one question instead of asking everything again.

## Template

```markdown
# Profile

## Company
- **Industry:** <finance, health, e-commerce, SaaS, public sector, ...> (YYYY-MM-DD)
- **Compliance:** <PCI DSS, SOC 2, HIPAA, ISO 27001, none> (YYYY-MM-DD)
- **Security team:** <number of people, main skills> (YYYY-MM-DD)
- **Technology:** <cloud, Kubernetes or not, where the code lives, CI> (YYYY-MM-DD)
- **Security tools:** <what is in use, or none> (YYYY-MM-DD)
- **Budget and timeframe:** <open source or commercial, months to improve> (YYYY-MM-DD)

## Working with me
- **Language:** <language of the conversation and the reports>
- **Role:** <security engineer, developer, manager, ...>
- **Detail:** <short, with explanations, from the basics>
```

A skipped line keeps the value `not answered`. A skill that needs it asks that one question and saves the answer.

## Rules

- **Never store** passwords, keys, tokens, account ids or names of people.
- Working preferences apply right away, in every skill. The tone of voice is separate: see `disc-persona`.
