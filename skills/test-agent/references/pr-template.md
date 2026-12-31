# PR template + copy-paste blocks

The Test Agent runs these itself with gh after Niko's "PR" / "merge"
(`.claude/skills/github-cli/SKILL.md` section 4). The blocks below are the fallback when gh
is denied, and the PR body format in both cases. Title: Conventional Commits
(`feat: …`, `fix: …`) in Niko's own repos.

```bash
# 1. Push
cd <local path from the profile>
git push -u origin <branch>

# 2. Create the PR
gh pr create --base main --head <branch> \
  --title "<type>: <short title>" \
  --body-file - <<'PRBODY'
## What
- <change 1 — why>
- <change 2 — why>

## Spec
- `<capability>`: + <n> added, ~ <n> modified, - <n> removed (`openspec/specs/…`) | none

## Checks
- <command → result> (incl. `npm run spec:check`)
- <scenario → ✅ evidence>, one line each

## Merge danger
- Undo: <easy — revert the PR | hard — what a revert does not bring back (data, migration, sent mail)>
- Can affect: <users, data or features outside this change> | nothing else

## After merge
<manual steps / live checks>

Closes #<n>
PRBODY

# 3. Merge and pull
gh pr merge --squash --delete-branch
git switch main && git pull
```

**Merge danger** (2026-12-27, adapted from mattpocock/skills `pr`, MIT): always filled in, one line
each. "Undo: hard" → also say it in the chat when asking Niko for "merge".

Rules: body ends with `Closes #N` (or `Refs #N` + reason when manual steps follow);
no AI attribution lines; one block per step so Niko can run them one by one.
