# Click-path audit (Test Agent, on demand)

Adapted from affaan-m/ECC (MIT): skill `click-path-audit` (commit 4adeee6), shortened for
React/TS + Phaser intents (Niko, 2026-12-09, ECC C10).

**When:** a user-reported "button does nothing / wrong result" that unit tests don't show;
after a refactor of shared state (context, store, reducer, game state). **Not** in every
review. **Scope:** one screen or feature at a time; name it first.

## Steps
1. **Map the state:** every store/context/reducer and `useState` the area uses; for each
   setter or action, which fields it writes **and which it resets as a side effect**.
2. **Per touchpoint** (button, toggle, form submit, key handler): trace the handler's calls
   in order and fill one block:
   ```
   TOUCHPOINT: "<label>" in <Component>:<line>
     call 1: <fn>() → writes {…}
     call 2: <fn>() → writes {…}, resets {…}   ← conflict?
     EXPECTED: what the label promises
     ACTUAL:   final state after all calls (and after effects that react to it)
     VERDICT:  OK | BUG — <one line>
   ```
3. **Check the six patterns:**
   - **Sequential undo:** a later call resets what an earlier call set.
   - **Async race:** two promises set the same state; the result depends on order
     (also: response of an old request overwrites a newer one → abort/ignore stale).
   - **Stale closure:** handler or interval reads an old value → functional updater / ref.
   - **Missing transition:** label says "Save/Delete/Send" but the API call is missing,
     wrong or its error is swallowed.
   - **Dead path:** a condition that is always false at that moment guards the real work.
   - **Effect interference:** a `useEffect` watching the state resets it right after.
4. **Verify** each BUG in the running app (dev server) before reporting; a pattern alone is
   only a suspicion.

## Report
Table: touchpoint · pattern · file:line · evidence (what you clicked, what you saw) ·
fix. BUGs are HIGH findings (block per test-agent step 2). Suspicions without
reproduction are listed separately as "not reproduced".
