# crash-test

Crash-test a decision before you build it. Four fixed roles — Pragmatist, Skeptic, Specialist,
Contrarian — get the same task in separate contexts, review each other's drafts anonymously as Draft
A/B/C, and then the main agent chairs: it **merges** what survived, keeps a **dissent log** of what it could not resolve, and runs a **grounding pass** over the winner's claims before adopting them. An optional fifth seat, the **Operator**,
reviews cost, rollout, reversibility and maintenance for anything you'll have to run six months from
now. A lighter **plan-debate** mode runs Skeptic against Contrarian on a plan for about 5 calls.

An optional **Boardroom** track sits beside those modes. Five simulated strategic lenses — Risk,
Math, Attention, Speed, Taste — run a two-round meeting, vote, and return a Chair's Board Resolution.
Use it for an executive session, a premortem, an innovation lab, or a strategic retreat. Existing
crash-test and plan-debate runs stay the same.

No server, no API keys, no other agent CLIs, nothing to install with pip. One skill folder that runs
inside the agent you already use.

Install:

```
npx skills add arm-pz/crash-test --skill crash-test
```

Also on ClawHub: https://clawhub.ai/arm-pz/skills/crash-test

Ask it things like:

- "crash test this: should we split the app into two services?"
- "get a second opinion on this migration plan"
- "debate this plan before I commit to it"
- "I don't trust this bug hypothesis, review it from multiple angles"
- "run the panel with the operator — this is a pricing change"
- "board of directors: executive session on these two pricing paths"
- "premortem this idea I already like"
- "devil's advocate on the launch plan"
- "innovation lab: we are stuck iterating the same offer"
- "strategic retreat on the 1-, 5-, and 10-year crossroads"

## How it works

| Step | What happens | Calls |
|---|---|---|
| Draft | Four roles answer the identical task alone, each under ~400 words | 4 |
| Cross-review | Each reviews the other three as Draft A/B/C, naming the strongest idea and the most serious flaw **with evidence** | 4 |
| Chair | Adopt, merge, or say none is good enough. Unevidenced objections go to the dissent log, not the answer | 1 |
| Operator (opt-in) | Runs on the chair's candidate answer, before it is finalised: cost, rollout order, reversibility, maintenance | +1 |

Before the chair adopts an answer about code you already have, it runs a **grounding pass**: every
claim the winner treats as given (a path, a function, a count, a default) gets checked against the
source and marked confirmed, wrong or unverifiable. A wrong claim must be fixed before the answer
ships. In its first live run, that pass found a wrong claim made by one of the four members.

Every run reports the same sections: Answer, Operating it (if the Operator ran), What the panel changed,
Rejected and why, Grounding, Dissent log, Confidence — so runs are comparable and the interesting part is the diff, not the prose.

Two knobs if you want them: drop role cards in a `crash-test-roles/` folder to replace a member or
fill the fifth seat, and where your host allows it, give each member a different model.

## Boardroom track

Use Boardroom when you want a structured meeting rather than four drafts of the same task.

| Mode | What the room does |
|---|---|
| Executive Session | Choose among 2–3 concrete paths: independent Round 1, named Round 2 challenges, binding vote |
| Devil's Advocate / Premortem | 2 Advocates vs 3 Skeptics; assume the idea already failed 12 months out; vote Proceed / Modify / Test / Postpone / Abandon |
| Innovation Lab | Each seat pitches one bold concept, then the room critiques, steals, merges, and votes on one winner |
| Strategic Retreat | Weigh 1-, 5-, and 10-year second- and third-order effects across wealth, freedom, health, and long-term reputation |

Default seats: **Risk**, **Math**, **Attention**, **Speed**, **Taste**. They are simulated strategic
lenses, never endorsements or statements from real people. You may swap seats for a domain pack
(for example Systems Architect, Security Auditor, Product Designer, Growth Marketer, Skeptical CFO)
only when every seat cares about a metric another seat is willing to sacrifice.

Before Round 1 the chair checks **neutral framing**. A prompt that already argues for one answer is
rewritten as balanced options with the numbers you actually have. Charter rules: truth over harmony,
3–5 sentences per seat per round, a mandatory Round 2 challenge of at least one other seat by name,
and a two-round default cap. The Chair's Board Resolution reports the vote tally, the winning plan,
the three biggest failure modes caught, the dissent, and the single next action.

A Boardroom run is about 11 calls with sub-agents. Seat cards, mode scripts, the resolution
template, and a standalone-chat prompt live in `skills/crash-test/references/`.

## Test results

- **First real-world run on a business decision:** 2026-11-18, a choice of offer and buyer for an AI
  sales team. Mixed models, 10 calls including one diversity rerun. Decision: Merged, confidence
  medium. Cross-review caught a cross-domain error made by one member (3 of 4 reviewers) and an
  under-powered kill threshold (2 of 4). The record, with suggested changes to the skill, is in
  [runs/2026-11-18-offer-and-buyer-decision.md](runs/2026-11-18-offer-and-buyer-decision.md).

Trigger cases for the Boardroom modes are in [evals/trigger-cases.md](evals/trigger-cases.md). They
were written against the skill description; a live triggering loop was not run.

## What it is not

The four members are one model in four contexts, so they are independent in context, **not** in
training. This is a cheap pressure-test, not a substitute for a panel built from different vendors.
Where your host lets you pick a model per sub-agent, you can raise the independence yourself.

The same limit applies to Boardroom. Five seats in one chat are sequential, not parallel. Separate
bots in a group chat buy true parallel reasoning, separate memory, and private 1:1 follow-ups; the
upgrade note is in `skills/crash-test/references/boardroom-prompt.md`.

Unrelated to karpathy/llm-council (one prompt to several *models*, its own web UI), ktaletsk/council
(ensemble *code* review across model CLIs), holochain/wind-tunnel (load testing) and the various
"council", "review panel" and "four voices" skills already listed in the ecosystem. Those ideas are
good; this one needs no infrastructure at all, and adds an evidence rule, a dissent log and a grounding pass over the winner.

## Siblings

[`do-better`](https://github.com/arm-pz/do-better) is the heavy version of the same instinct: up to
100 sub-agents, randomised strategy cards, a single-elimination bracket and a scored champion. Use
`crash-test` as the everyday check, `do-better` when one answer has already failed you.

## Install options

```bash
git clone https://github.com/arm-pz/crash-test.git
cp -r crash-test/skills/crash-test ~/.qoder/skills/     # Qoder
cp -r crash-test/skills/crash-test ~/.claude/skills/    # Claude Code
```

Copy the whole `skills/crash-test` folder so `references/` arrives with `SKILL.md`.

Needs an agent that can spawn sub-agents. Without one, the roles run sequentially in a single
context and every report is marked "Independence: shared context".

## Checks

```bash
python3 scripts/check_skill.py skills/crash-test
python3 scripts/check_release.py
python3 -m unittest discover -s tests
```

`scripts/check_skill.py` is the Skillsmith validator (frontmatter, description length, referenced
files). `scripts/check_release.py` checks version alignment, Boardroom files, and trigger cases.

## License

MIT. See `LICENSE`.

The idea of verifying a synthesis against the source before adopting it was seen in
[STRML/cc-debate](https://github.com/STRML/cc-debate). No code or text from that project is copied
here; the grounding pass in `skills/crash-test/SKILL.md` was written for this skill.

The Boardroom track is inspired by Parker (`@DotComParker`),
[How to Build Your Own AI Board of Directors in 60 Seconds](https://x.com/DotComParker/status/2136549871700320561)
(25 Dec 2026). Meeting modes, strategic lenses, charter rules, and the Chair's resolution are
restated here in this skill's own words. No article text is copied.
