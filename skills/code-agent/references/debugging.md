# Debugging hard bugs (Code Agent, on demand)

Adapted from mattpocock/skills `diagnosing-bugs` (MIT), shortened (Niko, 2026-12-27).
**Use when** the cause is not clear after a first look, the bug is flaky, or a first fix did not
work. An obvious bug → fix it with a failing test first, skip this page.

1. **Red command first.** Build one command (test, `curl`, script, browser batch) that shows
   exactly the symptom Niko described, and run it before forming a theory. Make it fast and
   repeatable (fixed clock, seed). Flaky → raise the failure rate (loop, parallel calls, slow down
   the suspect) until it fails often enough. Not possible → stop, say what you tried and ask Niko
   for what is missing (log, recording, access).
2. **Shrink it:** remove input, steps and config one at a time while it stays red.
3. **3–5 hypotheses, ranked,** each with a prediction: "if X is the cause, then changing Y makes it
   disappear". Show Niko the list in one block and go on without waiting.
4. **Test one variable at a time.** Temporary logs carry one unique tag (`[DEBUG-412]`).
   Two fixes on the same assumption failed → the assumption is wrong, test that next.
5. **Fix the root** ([[coding-rules]]) with a regression test that was red before. No place where a
   test can catch the real pattern → say so in the report, don't write a test that proves nothing.
6. **Clean up:** the red command is green, `grep` finds no debug tag, throwaway files are gone.
   Name the confirmed cause in the commit message.

Never print secrets in commands, logs or captured requests.

Evidence note: gstack measured its own, longer debugging skill at 50.0 % vs. 47.2 % fixed without it
(not significant) and removed it ([[agent-skill-repos]]). So keep this page short, and retire it if
the effect check shows no use.
