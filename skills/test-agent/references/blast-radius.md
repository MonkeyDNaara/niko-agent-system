# Blast radius (Test Agent, step 2, risky changes)

Adapted from pstack `blast-radius` (MIT), shortened (Niko, 2026-12-27).
**Use when** a dual-review trigger applies except "> 20 files" alone, or a small diff changes shared
code. Not for docs or small UI tweaks.

1. **Name the one fact** the change is safe because of (e.g. "the purge only touches rows deleted
   more than 30 days ago"). One or two facts, not a list of maybes.
2. **Look where grep stops:** API JSON and old clients, DB columns and existing rows, cached data /
   service worker, the library's own source, timing (unmount, retries, parallel calls).
3. **Prove the fact by running real code:** a small test or script that fails if the fact is wrong.
   Reading the line is not proof. Only local or throwaway data, never `dev` or production.
4. **Report** (3–6 lines): fact · proof (command + output) or **unproven** · confirmed risks with
   file:line · what was checked and is fine. Unproven → HIGH finding, Niko decides.

The result fills "Merge danger" in the PR text ([pr-template.md](pr-template.md)).
