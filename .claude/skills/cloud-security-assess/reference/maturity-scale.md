# Maturity scale

| Value | Shown as | Meaning |
|---|---|---|
| `-2` | Not applicable | The measure does not fit this environment, for example Kubernetes where there is none |
| `-1` | Not assessed | Nobody has looked yet. Unknown, not bad |
| `0` | No adoption | Somebody looked: the practice does not exist |
| `1` | Low adoption | Done from time to time, no process |
| `2` | Medium adoption | A process exists but does not cover everything |
| `3` | High adoption | A process exists and covers everything |

`-1` and `0` are different answers. "I don't know" is never a `0`: leave the measure not assessed and note why.

## The three scores

- **initial**: the starting point. Set once, from the first real assessment, and never changed after that.
- **present**: where things stand today.
- **desired**: a realistic target, not always 3.

"Not applicable" is one answer for the whole measure: all three become `-2`.

**Baseline.** A measure has a baseline when `initial` is 0 or higher. The exception is `0/0/0` in all three fields: older ThinkCNAP accounts store "not assessed" that way, so the script treats it as no baseline. `scripts/assess.py` applies this rule. Do not work around it.

## From an answer to a score

| Answer | present |
|---|---|
| No, nothing like that | 0 |
| Sometimes, by hand, or only some people | 1 |
| Yes, for part of the systems | 2 |
| Yes, everywhere, and it is kept up to date | 3 |
| I don't know | leave out, record `skipped` with the reason |
| It does not apply to us | -2 |

If the answer falls between two levels, ask one follow-up question about coverage. If it is still unclear, take the lower level and say so in the finding.

## Choosing desired

Start from 2 and adjust with the profile:

- **3** when the measure has high impact and a compliance requirement or low effort supports it.
- **2** for most other measures.
- **1** when the team is very small, the effort is high and the impact is medium or low.
- Never below present. Reaching the target must fit the improvement timeframe in the profile.
