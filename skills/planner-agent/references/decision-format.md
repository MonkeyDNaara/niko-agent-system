# Decision format

Show the current state first (what you checked, 2–4 bullets), then:

```
### Decisions
1. **<Topic>**
   - **A (recommended):** <option> — <why, in one line>
   - B: <option> — <trade-off>
   - C: <option> (optional)
2. …
```

Rules
- Recommended option is always first and labeled "A (recommended)".
- Every option names its trade-off; the recommendation names the reason.
- Group small related choices into one decision; keep it to ~3–8 decisions.
- End with: "Your picks for 1–N?" — Niko answers like "1. A, 2. B".
- Open questions without options (e.g. "which fields does X need?") go in the same
  numbered list.
- After each round show `Geklärt` (numbers + picks) and `Offen`. New round until
  `Offen` is empty — only then plan (SKILL.md phase 1 → 2).
- Recording the answers (issue `## Decisions`, plan page) happens only after Niko
  confirmed the plan (phase 3).
