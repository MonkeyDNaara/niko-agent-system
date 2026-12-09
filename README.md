# Niko Agent — personal multi-agent system

Personal multi-agent system built with **Claude Code** and **n8n** that automates my
development and everyday work. A Manager Agent is the single entry point (chat, Telegram,
Obsidian) and routes each request to a specialized agent. All agents share one memory:
a Git-versioned Obsidian wiki ("Second Brain"). Human-in-the-loop is built in — nothing is
committed, merged or published without my approval.

![Architecture](images/architecture.png)

> This repository is a **showcase**. The agents run against my private knowledge base, so
> paths like `wiki/...` and links like `[[page-name]]` point to pages that are not part of
> this repo. Agents that work with personal data (career, health, cooking) are only
> described here, not published.

## Agents

| Agent | What it does | In this repo |
|---|---|---|
| **Manager** | Single entry point; routes every request to the right agent and keeps the handoff chain going | [skills/manager-agent](skills/manager-agent/SKILL.md) |
| **Planner** | Plans features with me in decision rounds, writes GitHub Issues only after my confirm | [skills/planner-agent](skills/planner-agent/SKILL.md) |
| **Code** | Implements one issue on its own branch, runs the local checks, commits only after "commit" | [skills/code-agent](skills/code-agent/SKILL.md) |
| **Test** | Full test suite, code review with stack checklists, PR text, live check after deploy | [skills/test-agent](skills/test-agent/SKILL.md) |
| **Security** | Reviews a finished feature: secrets, auth, input validation, injection, dependencies | [skills/security-agent](skills/security-agent/SKILL.md) |
| **Daily Learning** | Native n8n agent (Anthropic API): one interview topic per day, quiz, spaced review | [n8n/learning-agent](n8n/learning-agent/) |
| Improvement | Collects decisions and learnings from all agents, daily check-in, weekly PDF review | described only |
| Promotion | Cover letters as PDF, LinkedIn posts, interview prep, job search | described only |
| Kitchen | Weekly meal plan and shopping list | described only |
| Work · Dashboard | Tasks and calendar, daily "Today" view | planned |

## How the dev loop works

```
Planner ──► Code ──► Test ──► Security
   ▲                              │
   └──────── findings ◄───────────┘
```

1. **Plan** — the Planner clarifies every open point in numbered decision rounds, presents
   the plan and creates GitHub Issues only after an explicit "yes".
2. **Build** — the Code Agent works on one issue per branch (`<number>-<slug>`), follows the
   project's dev profile (paths, checks, conventions) and stops before committing.
3. **Test** — the Test Agent runs the full suite, reviews the diff with a stack-specific
   checklist (React/TS, Python/FastAPI, C#/ASP.NET Core), prepares the PR and checks the
   deploy live.
4. **Secure** — once a whole feature is built and tested, the Security Agent reviews it and
   hands findings with severity and fix suggestions back to the Planner.

Every agent ends with a structured **handoff block** (state, decisions, learnings, next
agent) → [docs/agent-handoff-protocol.md](docs/agent-handoff-protocol.md). The playbook
behind it, including what did not work: [docs/ai-assisted-dev-workflow.md](docs/ai-assisted-dev-workflow.md).

## Design principles

- **Human-in-the-loop** for execution and completion: agents propose, I decide.
- **Autonomy levels per project** (L0–L2) instead of one global setting.
- **Generic skills + per-project dev profile**: the same agents work across all my projects.
- **Never make anything up**: unknown facts are asked or researched with a named source.
- **Model per task**: the cheapest model that is sufficient (Claude Haiku, Sonnet, Opus).
- **Learnings compound**: every decision and learning goes into a shared inbox and is
  turned into interview answers and playbook updates.

## Daily Learning agent (n8n)

Ten n8n workflows expose a small webhook API (`today`, `next`, `feedback`, `quiz`,
`quiz-answer`, `deepen`, `review`, `import`, `current`) behind header auth. Topics live in
an n8n Data Table; the agent picks or invents a unique topic, explains it with Claude and
tracks the status *new → learning → understood* — a topic only counts as understood after
passing a short quiz; "unsure" triggers a deeper explanation.

![n8n workflow "Learning - Generate"](images/n8n-learning-generate.png)

Credentials, workflow IDs and table IDs were removed from the exports; set your own
Anthropic and header-auth credentials after importing.

## Tech stack

Claude Code (skills, subagents, headless CLI) · Anthropic API (Claude Opus, Sonnet, Haiku) ·
n8n (self-hosted: webhooks, schedules, Data Tables) · Telegram Bot API · Obsidian / Markdown ·
Git & GitHub (issues, branches, PRs) · prompt & context engineering

## Used in

[MorgenMachIch](https://github.com/MonkeyDNaara/MorgenMachIch) and my other portfolio projects.

## Credits

Parts of the review, testing and security references (marked in each file) are adapted from [affaan-m/ECC](https://github.com/affaan-m/ECC)
(MIT License).
