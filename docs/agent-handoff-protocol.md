---
type: concept
tags: [ai, agents, workflow]
sources: ["[[source-morgenmachich-claude-handoff]]", "[[source-agent-plan]]"]
created: 2026-10-18
updated: 2026-12-30
---
# Agent handoff protocol

**TL;DR:** How the [[dev-agents]] (and later all [[niko-agent]] agents) pass work to each
other: the **GitHub issue is the work order**, every agent run ends with one
**handoff block**, Niko confirms execution and completion, and each project's dev
profile sets an **autonomy level**. Decided by Niko on 2026-10-18.
_Claude's synthesis of the working rules in [[ai-assisted-dev-workflow]]._

## Work order
- One backlog: the GitHub issue (later linked to a MorgenMachIch task). No issue → the
  Planner creates one first — only after Niko confirmed the plan, directly with the gh CLI (`github-cli` skill, 2026-12-09; gh script Niko runs as fallback).
- The issue body holds Context / Tasks / **Spec delta** / Checks / Dependencies and, once
  planned, a `## Decisions` section. Agents read it before starting. (Spec delta =
  requirements with SHALL + WHEN/THEN scenarios, replaces free-text acceptance criteria
  since 2026-12-07; the Code Agent merges it into the repo's living specs in the same PR →
  [[spec-driven-development]].)

## Handoff block (end of every agent run)
Posted in the chat and — once agents may write to GitHub — as an issue/PR comment;
the current one per project is also kept in the project's handoff page in this wiki,
`wiki/projects/agents/<project>-handoff.md` (since 2026-11-23; before: a HANDOVER /
`claude/handoff.md` file in the repo or Claude Project).

```
### Handoff — <agent> → <next agent> · #<issue>
Status: done | blocked | needs-decision | proposal: done / review
Did: <1–3 lines>
Files: <paths> (branch <name>, commits <short SHAs> | uncommitted)
Checks: <command → result>, …
Next: <what the next agent should do, concretely>
Open questions: <for Niko, numbered> | none
Tried, didn't work: <approach> — why it failed (evidence) | none
Decisions: <what was chosen> — why — instead of <alternative> | none
Tasks for Manager: <task title "Project #issue: …" · short description · status proposal> | none   (Planner only; the Work Agent writes them, run by the Manager, 2026-12-29)
Learnings: <tool/concept/technology>: what it does · why it was used here | none
Instincts: <instinct id> new | +evidence (what happened) | none
```

- **`Tried, didn't work`** (added 2026-12-09, from [[source-ecc-longform-guide]]):
  approaches that were tried and dropped, each with the reason or evidence (error, failed
  check, wrong behaviour), so the next agent or session doesn't repeat them. The handoff
  page keeps them in a `## Tried, didn't work` section (newest first; remove an item once
  it no longer matters). See [[context-engineering]].
- **`## Waiting for Niko`** (added 2026-12-30, [[manager-agent-v1]]): every handoff page has this section with what only
  Niko can do or decide (a check while signed in, a decision, closing an issue). One bullet per point:
  `- <date> · <#issue> · <what to do>`, newest first, `**blocks:**` in front if a next step depends on it. Nothing open → `- none`.
  The Manager shows at most 3 of them at "Was steht an?". A bullet goes only when Niko says it is settled.
- **`Decisions`** (added 2026-11-25): every choice the agent made itself that Niko
  should be able to explain later (library, pattern, data model, workaround), with the
  reason and the rejected alternative. Choices Niko made are already in the issue's
  `## Decisions` and are not repeated.
- **`Instincts`** (added 2026-12-09, from [[ecc]] `continuous-learning-v2`): behaviour rules
  the agent learned from a correction by Niko, an error it caused, or a repeated question;
  written to [[agent-instincts]] in the same run (rules there). Not interview material.
- **`Learnings`**: tools, concepts, technologies and process insights that came up, each
  with what it does and why it mattered here. One item per line; several are fine.
- **Capture rule (added 2026-11-25):** besides posting the block, every agent appends
  its `Decisions` and `Learnings` items to the inbox of [[agent-learnings]] in the same
  run, so nothing is lost when a session ends without the Improvement Agent. `none` →
  nothing to append.
- The Improvement Agent (mode `dev`) turns the inbox into wiki pages and interview
  answers; every Friday it syncs them into the n8n Data Table `learning_topics` of the
  [[daily-learning-agent]] so Niko reviews them in the learning widget.
- `needs-decision` stops the chain until Niko answers.

## Flow (dev loop)
Manager → Planner → (Niko approves plan) → Code → (Niko: "commit") → Test →
Security → Planner (findings become new issues). Test → Promotion ("what changed").
Test reviews the diff first (code review, 2026-12-09); a blocking review goes Test → Code
and the chain waits until the findings are fixed or Niko accepts them.

**Feature flow (Niko, 2026-12-01, all projects):** a feature (epic / umbrella issue) is
1. **planned as a whole** first (Planner, numbered decisions, Niko's OK),
2. **built issue by issue**: Code → "commit" → PR → merge → Test live check, per sub-issue,
3. **tested as a whole** once every sub-issue is merged (incl. the docs sync),
4. and only then gets **one Security review** over the whole feature.
Single sub-issues hand over `Security: at feature end` instead of `Test → Security`.
Small standalone changes (a dependency bump, a hotfix) still go Test → Security directly.
Planner/Code/Test/Security → Improvement (via `Decisions` / `Learnings` in [[agent-learnings]], mode `dev`).
Improvement → n8n `learning_topics` (Friday sync, see [[agent-learnings]]).
Planned tasks: Work → Planner / Promotion with a short block (task id, label, notes as data, `Released by Niko`) → [[work-agent]].
A `proposal: done` for a task stays in a local list until Niko decides (2026-12-30) → [[work-agent]].
Niko talks only to the Manager, which runs the agents and returns their results
(decided 2026-10-22). See [[niko-agent]] for the full system drawing.

## Human in the loop
- **Never make anything up** (Niko, 2026-11-26): unsure → ask Niko; Niko doesn't know →
  the agent researches (docs, code, web) and names the source; still unclear → open
  question. Facts about Niko only from Niko. What had to be asked or researched becomes
  a `learning` in [[agent-learnings]] (in every skill's Hard rules).
- **Execution:** an agent starts planned work only after Niko confirms it should run now.
- **Completion:** agents never close an issue/task; they report `proposal: done / review`.
- **Never** without Niko: sending/posting anything, merging, deleting data, changing
  production settings or secrets, paying for anything.

## Dual review (risky changes, 2026-12-09)
For the triggers in `.claude/skills/_shared/dual-review.md` (auth, migrations, secrets/config,
deploy config, major dependency bumps, > 20 files, cover letters) the Test or
Promotion Agent announces and runs two independent Sonnet reviewers with the same rubric.
Both must pass; max. 2 fix rounds, then Niko decides. Result in the handoff `Checks:` line.
Adapted from [[ecc]] `santa-method`. Security at feature end stays.

## Autonomy levels (per project, in the dev profile)
| Level | Agents may additionally … |
|---|---|
| **L0** (default, today) | read everything, edit files on a feature branch, run checks. The Planner creates issues after Niko's plan confirm (2026-12-07); Niko runs remaining gh scripts and says "commit". Push + PR: the Test Agent runs them after Niko's "PR"; merge after Niko's "merge" for that PR (2026-12-09). |
| L1 | commit on the feature branch after the checks pass (Niko still reviews before push). |
| L2 | push the feature branch and open the PR (`Closes #N`) without asking; merge still only after Niko's "merge". |
Raising the level is Niko's decision and is logged in the dev profile.

## Mode labels (per project, in the dev profile)
`mode` is a **list of labels** that combine (Niko 2026-12-07), e.g. `build + explain`, `team`.
The dev profile is the source of truth; the project page mirrors it in a `Mode` row.
Niko adds new labels when needed; each label gets its own row in the profile's settings.
| Label | Effect |
|---|---|
| `build` | Claude writes the code |
| `tutor` | hints and bug explanations only (course/practice projects) |
| `build + explain` | Claude builds in small steps and explains every change |
| `solo` | Niko works alone (with AI): the normal flow — Planner creates issues, plan page and tasks after Niko's plan confirm |
| `team` | Planner in team mode: reads all, writes nothing without Niko's permission per item |
Every project has exactly one of `solo` / `team`. Projects without a dev profile keep the label in the `Mode` row of their project page.

## Model choice (default)
Manager, Planner, Security = Opus · Code, Test = Sonnet (Opus for large refactors) ·
Improvement (both modes) = Sonnet · Promotion = Opus (writing in Niko's voice matters;
added 2026-10-22, Claude's suggestion accepted by Niko) · Work = Sonnet (Claude's suggestion, 2026-12-29). The Planner may suggest a
different model per issue.

## Related
- [[ai-assisted-dev-workflow]] · [[dev-agents]] · [[niko-agent]] ·
  [[morgenmachich-dev-profile]] · [[promotion-agent]] · [[agent-learnings]] ·
  [[daily-learning-agent]]
