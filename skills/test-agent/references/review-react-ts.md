# Review checklist: React + TypeScript (Keldrith frontend, MorgenMachIch, portfolio frontend)

Adapted from affaan-m/ECC (MIT): agents `react-reviewer` and `typescript-reviewer`.
Use together with [code-review.md](code-review.md). Run the project's own checks from the dev
profile first (`npm run check`, `npm run typecheck`, `npm run lint`; bare `npx` only as `npx --no-install`); failing checks are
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
- Missing error boundary around a data-fetching or lazy-loaded subtree (boundaries don't
  catch event-handler / async errors — those need their own handling and a message).
- Raw server error text or stack trace shown to the user instead of a mapped, friendly
  message.
- Phaser (Keldrith): game errors without an own path (scene/game error events,
  `unhandledrejection`) — the React boundary around the game shell doesn't see them.

## HIGH — accessibility
- `<div onClick>` instead of `<button>` / `<a>` (not keyboard reachable).
- Input without `<label htmlFor>` or `aria-label`.
- `<img>` without `alt` (decorative: `alt=""`).
- `target="_blank"` without `rel="noopener noreferrer"`.
- Error or state shown only by colour.
- Error message not linked to its field (`aria-describedby` + `aria-invalid`) or not
  announced (`role="alert"` / live region); placeholder used as label.
- Icon-only button without `aria-label`; `aria-hidden` on a focusable element; positive
  `tabIndex`; `aria-label` on an element without a role.
- Modal / dialog without focus handling (prefer native `<dialog>` + `showModal()`); no
  Escape to close; focus not returned to the opener.
- `outline: none` without a `:focus-visible` replacement; custom widget where a native
  `<select>` / `<details>` would do.
- MEDIUM: dynamic status (saved, loaded) without live region; animation ignoring
  `prefers-reduced-motion`; skipped heading levels; contrast below 4.5:1 / 3:1.
  Rules: `wiki/concepts/web-accessibility.md`.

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

## MEDIUM — performance (Vite + React; adapted from affaan-m/ECC (MIT) `react-performance`, 2026-12-09)
- Waterfall: `await` of independent requests one after another → `Promise.all`; start a
  request early, `await` it where the value is needed; cheap checks before the `await`.
- Barrel imports (`import { X } from '@/components'`, icon libraries) that pull whole
  folders into the bundle → direct file imports. Check with `npm run build` chunk sizes.
- Heavy, rarely shown parts (charts, editors, Phaser scene, settings dialog) not behind
  `lazy()` + `Suspense`; preload on hover/focus where the click is likely.
- Effect dependency on an object/array built in render → primitive deps or `useMemo`.
- Default prop `= []` / `= {}` on a memoized child (new reference every render) → hoist
  a module-level constant.
- Component subscribed to a raw value only to compute a boolean (`items.length > 0`) or
  to read it inside a callback → derive the boolean / read via ref or functional updater.
- Same global listener (`resize`, `keydown`) added by every instance → one shared hook;
  `scroll`/`touch` listeners without `{ passive: true }`.
- `localStorage` JSON without a version key and without a size limit (breaks on schema
  change).
- Data fetching without dedup/caching where the same request runs in several components
  (consider the project's query library, e.g. TanStack Query, only via search-first).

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
