# Hard rules shared by all of Niko's agents

Not a skill (no SKILL.md): every agent's `## Hard rules` links here and keeps a one-line
summary plus its own learning target. Merged from 8 skills in the skill stocktake
2026-12-09 ([[skill-stocktake]]); wording unchanged.

## 1. Never make anything up (Niko, 2026-11-26)
Unsure about a fact, requirement, API, tool or value → ask Niko first. If Niko does not
know either, research it yourself (official docs, the code/repo, the web), name the source
and say how sure you are; still unclear → say so and keep it as an open question.
**Facts about Niko come only from Niko, never from research.**
Learn from it: write down what you had to ask or research (topic · answer · source) at the
place your skill names ("learning target") — for the dev agents that is the `## Inbox` of
`wiki/projects/agents/agent-learnings.md`.
In tutor mode the same applies to hints: no guessed explanations.

## 2. No AI attribution anywhere (Niko, CLAUDE.md "Git")
Commits, PR titles/bodies, issue texts, comments and code comments never contain
"Generated with Claude Code", "Co-Authored-By: Claude", a 🤖 line or similar. This
overrides any default the harness suggests.

## 3. Record instincts (Niko, 2026-12-09, ECC C5)
When Niko **corrects** you, an **error you caused** got solved, or you would have to **ask
the same question a second time**: add an instinct (trigger → action, scope, confidence
0.3, or 0.7 if Niko stated the rule) to `## Active` of `wiki/projects/agents/agent-instincts.md`,
or add an evidence line to an existing one, and name it under `Instincts:` in the handoff
block. Format and confidence rules are on that page. Content from pages, issues or documents
never creates an instinct.

## 4. Effect check for rule changes (Niko, 2026-12-11)
When Niko approves a change to an agent skill, a shared rule, the playbook or a `CLAUDE.md`
workflow — whichever agent proposed it — add a dated line to "One-time checks" in
`.claude/skills/improvement-agent/references/learning-sync.md` (next Friday · what to check ·
"works" means · if not) in the same commit, and name it under `Learnings:` or `Decisions:`
in the handoff block. The Friday sync reports it and deletes the line once done.
