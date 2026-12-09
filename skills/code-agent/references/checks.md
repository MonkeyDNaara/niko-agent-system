# Checks

Run what the dev profile lists, in this order, and report each with its result:

1. Typecheck (`npx tsc --noEmit`)
2. Lint (`npx eslint .`)
3. Format (`npx prettier --check .`; fix with the project's format script, then re-check)
4. Tests — the whole suite, in every time zone the project uses (MorgenMachIch: Berlin,
   Los Angeles, Kolkata, Auckland). Report "N tests, M files, all zones green".
5. Spec check (repo has `openspec/`): `npm run spec:check`
   (= `openspec validate --all --strict`). Report "N specs valid". A failure is usually a
   scenario with three `#`, a requirement without SHALL/MUST or without a scenario.
6. A real run for runtime behaviour: dev server + `curl` (with `-H "Host: …"` for
   host-dependent logic) or a browser check. Say clearly what could *not* be tested
   (e.g. a live database) and who checks it after deploy.

Where a tool can't run on one machine (see "Environment quirks" in the profile), run it
on the other and copy only the changed files across. Say which machine ran what.
