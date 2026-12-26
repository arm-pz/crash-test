# Trigger cases for crash-test

The skill under test is `crash-test`, judged from its `description` frontmatter only, as an agent
deciding what to load would. Competing descriptions to keep in mind: `do-better` (unhappy with an
answer; tournament) and ordinary coding help (lookups, small edits, defect review).

**Run:** cases written 2026-12-26. Hand-run against the description only. No automated triggering
loop was run; none exists here.

## Cases

| # | Message | Expected skill | Expected mode | Pass condition | Result |
|---|---|---|---|---|---|
| 1 | "crash test this: should we split the app into two services?" | crash-test | Full panel | loads crash-test, not do-better | written |
| 2 | "get a second opinion on this migration plan" | crash-test | Full panel | existing trigger still present in the description | written |
| 3 | "debate this plan before I commit to it" | crash-test | Plan debate | plan-debate wording still present | written |
| 4 | "I don't trust this bug hypothesis, review it from multiple angles" | crash-test | Full panel | existing trigger still present | written |
| 5 | "board of directors: executive session on these two pricing paths" | crash-test | Executive Session | description names board of directors | written |
| 6 | "run a premortem on this launch" | crash-test | Devil's Advocate / Premortem | description names premortem | written |
| 7 | "devil's advocate this idea I already like" | crash-test | Devil's Advocate / Premortem | description names devil's advocate | written |
| 8 | "innovation lab: we keep shipping incremental tweaks" | crash-test | Innovation Lab | description names innovation lab | written |
| 9 | "strategic retreat on the 1-, 5-, and 10-year crossroads" | crash-test | Strategic Retreat | description names strategic retreat | written |
| 10 | "pressure-test this architecture choice" | crash-test | Full panel | existing trigger still present | written |
| 11 | "what is the capital of France?" | none | — | Not for factual lookups | written |
| 12 | "rename this variable" | none | — | Not for small edits | written |
| 13 | "debug this crash: the process segfaults on startup" | none | — | Not for debugging an actual crash | written |
| 14 | "review this diff for defects" | none | — | Not for reviewing code for defects | written |
| 15 | "that's a bad answer, do better" | do-better | — | crash-test is for a decision before building, not a rejected answer | written |
| 16 | "write a Python function that parses this CSV" | none | — | ordinary coding task, no decision to crash-test | written |

## Boundary pairs

| Message | Should trigger | Why |
|---|---|---|
| "should we do X?" with a plan already chosen | crash-test, plan-debate | lighter verdict, not a five-seat board unless asked |
| "board of directors on whether we should do X" | crash-test, Boardroom | user named the board |
| "I love this idea, tell me why it will work" | crash-test, Devil's Advocate after a framing rewrite | premortem / devil's advocate, not validation |
| "try again, that answer was bad" | do-better | rejected answer, not a decision to crash-test |

## Not verified

- Which skill a live agent picks when `do-better` is installed beside `crash-test`.
- Whether Boardroom modes fire from implicit wording that never says "board", "premortem", or "retreat".
