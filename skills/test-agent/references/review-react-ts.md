# Review checklist: React + TypeScript (Keldrith frontend, MorgenMachIch, portfolio frontend)

Adapted from affaan-m/ECC (MIT): agents `react-reviewer` and `typescript-reviewer`.
Use together with [code-review.md](code-review.md). Run the project's own checks from the dev
profile first (`npm run check`, `npm run typecheck`, `npx eslint .`); failing checks are
reported, not reviewed around.

## Config sanity (once per repo, MEDIUM if missing)
- `eslint-plugin-react-hooks` with `rules-of-hooks` and `exhaustive-deps` enabled.
- `eslint-plugin-jsx-a11y` (or similar) for accessibility rules.
- `tsconfig` `strict: true`; a diff that weakens strictness is HIGH.

## CRITICAL
- `dangerouslySetInnerHTML` / `innerHTML` with input that isn't sanitized (DOMPurify).
- `href` / `src` from user data without scheme check (`javascript:`, `data:`).
- Secret in the client bundle: `VITE_*`, `NEXT_PUBLIC_*` holding a private key or token.
- Session tokens in `localStorage` / `sessionStorage` (any XSS can read them).
- Next.js Server Action / route handler without input validation (zod) or auth check.
- `eval`, `new Function`, building SQL from strings.
- Conditional hook call (in `if`, loop, after early return) or hook outside a component.
- Mutating state directly (`state.push(x)`, `obj.a = 1; setObj(obj)`).

## HIGH — hooks and state
- Missing dependency in `useEffect` / `useMemo` / `useCallback`; every
  `eslint-disable … exhaustive-deps` needs a comment why.
- Effect used for derived state (`useEffect(() => setX(f(y)), [y])`) → compute in render.
- Effect without cleanup: listeners, intervals, subscriptions, `fetch` without
  `AbortController`, Phaser game / EventBus listeners not destroyed on unmount.
- Stale closure in an async handler or interval → functional updater or ref.
- `key={index}` in a list that can reorder / insert / delete.
- Same data in two states, or state copied from a prop without `key` to reset it.
- Chains of effects that set state that triggers the next effect.

## HIGH — TypeScript
- `any` without a reason (prefer `unknown` + narrowing), `as` casts that silence errors,
  `value!` without a guard before it.
- Floating promises: `async` call without `await` / `.catch`, `array.forEach(async …)`.
- `JSON.parse` / external data used without validation at the boundary (API response,
  `localStorage`, URL params) → schema (zod) or a type guard.
- Swallowed errors (see silent failures in code-review.md).
- Missing error boundary around a data-fetching or lazy-loaded subtree.

## HIGH — accessibility
- `<div onClick>` instead of `<button>` / `<a>` (not keyboard reachable).
- Input without `<label htmlFor>` or `aria-label`.
- `<img>` without `alt` (decorative: `alt=""`).
- `target="_blank"` without `rel="noopener noreferrer"`.
- Error or state shown only by colour.

## MEDIUM
- Component > ~200 lines → extract subcomponent or custom hook.
- Prop drilling over 3 levels → composition or context.
- `useMemo` / `useCallback` without a reason (premature) or inline objects passed to a
  `React.memo` child (defeats it).
- Heavy work in render (sorting, parsing) without `useMemo`; long lists without
  virtualization.
- High-frequency values in a context (every consumer re-renders).
- Form without `<form>` / `name` attributes; hand-rolled validation for a complex form.
- Sequential `await` in a loop where `Promise.all` is safe.
- Large imports that break tree-shaking; route-level code that should be lazy-loaded.
- `console.log`, magic numbers, deep `a?.b?.c` without `?? fallback`.

## Next.js only (MorgenMachIch)
- Server-only module (DB client, secrets) imported into a `"use client"` file.
- `"use client"` higher in the tree than needed (it propagates down).
- Server Component passing a full DB record (hashes, tokens) to a Client Component.
- Read `node_modules/next/dist/docs/` before judging an API — never review from memory.

## Tests (Vitest + React Testing Library)
- Query by role / label (`getByRole`), not by class or test id, where possible.
- `userEvent` over `fireEvent`; `findBy…` / `waitFor` for async UI, no fixed sleeps.
- Network mocked at the boundary (MSW or a mocked fetch), not by mocking the component.
- Pure logic (e.g. `src/game/world/`, `game/fight/`) tested as pure functions without React.
