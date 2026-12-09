# PR template + copy-paste blocks

```bash
# 1. Push
cd <local path from the profile>
git push -u origin <branch>

# 2. Create the PR
gh pr create --base main --head <branch> \
  --title "<short title>" \
  --body-file - <<'PRBODY'
## What
- <change 1 — why>
- <change 2 — why>

## Spec
- `<capability>`: + <n> added, ~ <n> modified, - <n> removed (`openspec/specs/…`) | none

## Checks
- <command → result> (incl. `npm run spec:check`)
- <scenario → ✅ evidence>, one line each

## After merge
<manual steps / live checks>

Closes #<n>
PRBODY

# 3. Merge and pull
gh pr merge --squash --delete-branch
git switch main && git pull
```

Rules: body ends with `Closes #N` (or `Refs #N` + reason when manual steps follow);
no AI attribution lines; one block per step so Niko can run them one by one.
