# Assessments

Working state for the `assess-aws` skill (`.claude/skills/assess-aws/`).

| File | Tracked? | Holds |
| --- | --- | --- |
| `user-profile.md` | **No — git-ignored** | Cached tooling answers, business context, and per-account assessment findings |

Everything under `memory/` is ignored by default. `user-profile.md` is the file you would least want to opt back in: it names a real AWS account id alongside its weaknesses. It never holds credentials — those live in environment variables only.

Durable conclusions from an assessment are filed separately, into the normal knowledge base at `memory/security/<domain>/<sec-id>/<scope>.md` (Step 10 of the skill) — curated notes rather than raw evidence. All of `memory/` is git-ignored by default, so neither copy reaches the remote unless opted in per file with `git add -f`.
