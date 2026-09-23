---
name: doc-writing
description: Structure any documentation around four questions — What, Why, How, Who — so a reader can scan it top-to-bottom and get oriented fast. Applies to docs in a repo (README, guides, comments-as-docs) AND to docs written for external platforms — Confluence, Google Docs, Notion, wikis, policy portals, an email that is really a doc. Invoke when the user asks to write, update, add, or revise documentation — "write docs", "update the docs", "document this", "add documentation", "write a README", "write up X", "draft a Confluence page", "write a Google Doc", "explain this in the docs", "revise the doc" — and also whenever a doc is being produced as part of a larger task, even if nobody said the word "documentation".
---

# Doc structure — What / Why / How / Who

Every doc answers four questions, in this order:

1. **What** — what this is. One or two sentences up front. No history, no throat-clearing.
2. **Why** — the motivation. What problem it solves, what breaks without it.
3. **How** — how it works or how to use it. Steps, commands, config, API. Usually the longest section.
4. **Who** — who it's for, who owns it, who to contact, who is affected (audience, permissions, on-call).

This holds regardless of where the doc lands. What changes by platform is **delivery** — headings, navigation, and how ownership is recorded — not the structure.

## Rules

- **Answer all four, but don't pad.** If a section is genuinely one line, ship one line. Never invent a "Who" to fill the slot — if ownership is unknown, say so or ask.
- **Wording can flex.** Headings adapt to the material (*Overview / Rationale / Usage / Audience*, or *What it does / Why it matters / How to run it / Who maintains it*) as long as each question is clearly answered and the order holds.
- **Order is fixed.** What → Why → How → Who. The reader gets the "what" before the "why" before the mechanics.
- **Updates follow the same shape.** When revising, reorganize toward this structure if the doc is close. Don't force a full rewrite of a large doc unless asked — flag the mismatch and offer.
- **Match the surroundings.** Heading level, tone, and formatting follow the file, repo, or space you're writing into. Local house style beats this skill.
- **Applies to byproduct docs too.** If a task produces a README section, a runbook, a design note, or a page for someone else to read, this structure applies even though the user never said "write documentation".

## Writing for external platforms

Off-repo docs fail differently from in-repo docs: nobody runs `git blame` on a wiki page, and nothing breaks when one goes stale. Two adjustments:

- **"Who" is mandatory, not optional.** In a repo, history answers who wrote something and when. On a wiki it rots invisibly. Put an explicit owner and review date near the top:
  `**Owner:** <team or role> · **Last reviewed:** YYYY-MM-DD · **Status:** draft | current | superseded`
  Prefer a team or role over a person's name — people change teams, pages don't.
- **"Why" carries more weight.** A wiki page outlives the conversation that produced it. State the problem it solves explicitly; a reader two years later has no other source for it.

### Confluence

- The page title is the **What** in miniature — make it a noun phrase that reads correctly out of context in the page tree, not a verb phrase or a ticket id.
- The title is H1, so body headings start at **H2**. Don't open with a second H1.
- Headings generate anchors, and anchors are what other pages and indexes link to. **Once published, treat a heading as an API** — rewording it silently breaks inbound links.
- Use the code macro for commands and config; pasted plain text loses formatting. Tables render well; deep nesting does not.
- Labels are audience metadata — they serve the **Who**. Set them.

### Google Docs

- The outline pane is built from **Heading styles**, not bold text. A doc styled with bold instead of headings has no navigation. Use real heading styles.
- Put the owner/status/review line in the first paragraph, not a footer — the first screen is all most readers see.
- Use comments for open questions instead of leaving `TBD` in the body; a `TBD` in prose reads as a finished statement to a skimmer.

### Delivery

Unless a connector or MCP server for the platform is actually attached, **you cannot publish to it**. Produce the content so it pastes cleanly, say plainly that the user has to paste it, and never claim a page was created or updated when it was not. If a connector *is* attached, use it and report the resulting link.

## Reviewing an existing doc

When asked to update rather than write, audit before editing and report in one short list:

1. Which of the four questions is **missing**.
2. Which is **buried** — present, but below something it should precede.
3. What is **padding** — text that answers none of the four.
4. Whether the **owner/review date** is present and plausible (off-repo docs).

Then propose the reorganisation. Rewrite only what the audit justifies.

## Guardrails

- Don't create new documentation files unless the user asked for one; prefer editing the existing doc.
- No emojis unless the user asks.
- When referencing code, cite `file_path:line_number`.
- Project conventions win. If the working directory defines house rules (`CLAUDE.md`, a style guide, an active topic pin), follow them over anything here.
