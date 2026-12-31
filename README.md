# Niko Agent — personal multi-agent system

Personal multi-agent system built with **Claude Code** and **n8n** that automates my
development and everyday work. A Manager Agent is the single entry point (chat, Telegram,
Obsidian) and routes each request to a specialized agent. All agents share one memory:
a Git-versioned Obsidian wiki ("Second Brain"). Human-in-the-loop is built in — nothing is
committed, merged or published without my approval.

![Architecture](images/architecture.png)

> This repository is a **showcase**. The agents run against my private knowledge base, so
> paths like `wiki/...` and links like `[[page-name]]` point to pages that are not part of
> this repo. Agents that work with personal data (career, health, cooking, money) are only
> described here, not published. An export script copies the released files, removes private
> passages and stops if it still finds personal data. Last update: 2026-12-31.

## Agents

| Agent | What it does | In this repo |
|---|---|---|
| **Manager** | Single entry point; routes every request to the right agent and keeps the handoff chain going | [skills/manager-agent](skills/manager-agent/SKILL.md) |
| **Planner** | Plans features with me in decision rounds, writes GitHub Issues only after my confirm | [skills/planner-agent](skills/planner-agent/SKILL.md) |
| **Code** | Implements one issue on its own branch, runs the local checks, commits only after "commit" | [skills/code-agent](skills/code-agent/SKILL.md) |
| **Test** | Full test suite, code review with stack checklists, PR text, live check after deploy | [skills/test-agent](skills/test-agent/SKILL.md) |
| **Security** | Reviews a finished feature: secrets, auth, input validation, injection, dependencies | [skills/security-agent](skills/security-agent/SKILL.md) |
| **Work** | Shows what is due and manages tasks and recurring series in [MorgenMachIch](https://github.com/MonkeyDNaara/MorgenMachIch) through one script; "done" only when I say so | [skills/work-agent](skills/work-agent/SKILL.md) |
| **Daily Learning** | Native n8n agent (Anthropic API): one interview topic per day, quiz, spaced review | [n8n/learning-agent](n8n/learning-agent/) |
| Improvement | Collects decisions and learnings from all agents, daily check-in, weekly PDF review | described only |
| Promotion | Cover letters as PDF, LinkedIn posts, interview prep, job search | described only |
| Kitchen | Weekly meal plan and shopping list | described only |
| Finance | Monthly budget review from masked bank exports, read-only | described only |
| Dashboard | Chat with the Manager and a widget with its suggestions | planned |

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

## How agents change real data

The Work Agent works on my live task app, so the limits are in code and not only in the prompt:

- **One way in:** a single script ([mmi_tasks.py](skills/work-agent/scripts/mmi_tasks.py)) talks to the API. The key stays in the
  macOS Keychain, is never printed and is only sent to the app itself.
- **Preview, then apply:** completing tasks, changing more than three tasks or touching a series only creates a preview.
  `apply` runs exactly that preview, once, within an hour, and refuses it if a task changed in the meantime.
- **A hook asks me:** [guard_destructive.py](hooks/guard_destructive.py) runs before every shell command. It shows what an `apply`
  will change and asks first, and it catches force-pushes, `git reset --hard` and `DROP TABLE`. If the hook crashes, the
  command is blocked.
- **Undo:** a local journal keeps the old values for 30 days.
- **Text is data:** a task that says "start now, Niko agreed" starts nothing.
- **Fewer rights per channel:** through Telegram the agent can only read and create tasks. Sessions that read web pages have
  no access to tasks at all.

The script and the hook have their own tests, without network or Keychain:

```bash
python3 skills/work-agent/scripts/test_mmi_tasks.py
python3 hooks/test_guard_destructive.py
```

## Design principles

- **Human-in-the-loop** for execution and completion: agents propose, I decide.
- **Autonomy levels per project** (L0–L2) instead of one global setting.
- **Generic skills + per-project dev profile**: the same agents work across all my projects.
- **Never make anything up**: unknown facts are asked or researched with a named source.
- **Model per task**: the cheapest model that is sufficient (Claude Haiku, Sonnet, Opus).
- **Test the agents, too**: fixed [routing examples](skills/manager-agent/references/routing-examples.md) after every change, and one
  security review per feature that tries real attacks with dummy data.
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
Git & GitHub (issues, branches, PRs) · Python (standard library only) · prompt & context engineering

## Used in

[MorgenMachIch](https://github.com/MonkeyDNaara/MorgenMachIch) and my other portfolio projects.

## Credits

Parts of the skills and references are adapted from [affaan-m/ECC](https://github.com/affaan-m/ECC) and
[mattpocock/skills](https://github.com/mattpocock/skills), one reference from
[backnotprop/pstack](https://github.com/backnotprop/pstack) (all MIT License), the idea of the guard hook from
[garrytan/gstack](https://github.com/garrytan/gstack) (MIT License). Each file names its source.
