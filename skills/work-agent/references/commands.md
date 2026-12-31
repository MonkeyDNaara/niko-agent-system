# Commands of `mmi_tasks.py`

Prefix for all: `python3 -I .claude/skills/work-agent/scripts/mmi_tasks.py`. The answer is JSON.
Put text in single quotes (an apostrophe inside: `'\''`), so the shell changes nothing. Text that starts with `-`:
`--notes='- item'`, and a title after `--` at the end.

## Read
```
list                         overdue and today
list overdue|week|backlog|open|agent
list open --search 'arzt'    also: --label Work
show ID                      with notes and subtasks
labels · history
series-list · series-show ID
```

## Finished work that waits for Niko
```
propose ID --agent promotion      an agent reported "proposal: done"
proposals                         the open ones, with the current title
proposal-remove ID                Niko says it is not finished
```
- A local list with task id, agent and date. It never changes a task: "done" stays `status` plus `apply`.
- Agents: planner, code, test, security, improvement, promotion.
- A task that was completed, skipped or deleted leaves the list by itself.

## Write directly
```
create 'Zahnarzt anrufen' --due 2027-01-08 --label Health
create 'Post über Warm-ups' --due tomorrow --label Work --label post --notes 'Idee: …' --subtask 'Bild'
update ID [ID ID] --due 2027-01-09T14:30 --priority high
update ID --title 'Neu' --append-notes 'Zusatz' --add-label Work --remove-label Home --add-subtask 'X'
reorder ID --top | --bottom | --before ID | --after ID        Backlog only
```
- `--due`: `today`, `tomorrow`, `YYYY-MM-DD` (all day), `YYYY-MM-DDTHH:MM`, `none` (→ Backlog).
- `--priority`: none, low, medium, high. `--notes` replaces the notes, `--append-notes` adds to them.
- `--title` and `--notes` work for one task at a time.
- An unknown label is refused with the existing names; missing agent labels are created.

## Preview, then apply
```
status done|skipped|open ID [ID …]
update ID ID ID ID …         more than 3 tasks
series-create 'Sport' --every weekly --days mon,thu --start 2027-01-04 --label Health
series-create 'Miete prüfen' --every monthly --day-of-month 1 --start 2027-02-01
series-create 'Rückblick' --every monthly --nth last-fri --start 2027-01-29 --end 2027-12-31
series-update ID --interval 2        also: --title --days --start --end --subtask --add-label …
series-pause ID · series-resume ID
undo [HISTORY_ID]
apply PREVIEW_ID
```
- `--every daily|weekly|monthly`, `--interval 1-99`; weekly needs `--days`, monthly `--day-of-month` or `--nth` (`1-mon` … `4-mon`, `last-fri`).
- `--start` with a time (`2027-01-04T18:00`) gives every occurrence that time.
- `--subtask` in `series-update` replaces the whole list.
- A preview changes no task or series (only a missing agent label is created already). It is valid for an hour, once,
  and is refused if the task changed meanwhile → make a new preview and show it again.
- Not undoable: created tasks and series; occurrences that were changed or deleted one by one before a series change.
