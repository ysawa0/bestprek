# TypeScript Coding Standards

Apply every rule below to TypeScript and JavaScript diffs reviewed by `/code-review`.

## Hard

- **Validate at boundaries.** Parse external inputs (HTTP bodies, JSON, env vars, CLI args, DOM/storage) through a schema or type guard into typed domain values rather than asserting `as T`.
- **Concrete types over `any`.** Use specific types, generics, or discriminated unions; reserve `any` strictly for untyped third-party interop with an inline comment explaining why.
- **Exhaustive state modeling.** Model multi-state flows with discriminated unions and `never` exhaustiveness checks instead of loosely coupled optional fields or booleans.
- **Bounded async work.** Handle every promise rejection explicitly, attach timeouts or `AbortSignal` to external I/O, and await or cancel background tasks rather than firing and forgetting promises.
- **Pure modules.** Keep module top levels free of I/O, timers, and mutable globals; prefer named exports over default exports and keep barrel `index.ts` files free of runtime logic.
- **Immutable arguments.** Return new objects and arrays instead of mutating caller-owned inputs unless the function name explicitly signals in-place mutation.
- **Explicit nullish checks.** Check `== null` or `=== undefined` explicitly whenever `0`, `""`, `NaN`, or `false` is a valid distinct value.
- **Deterministic teardown.** Pair every event listener, timer, subscription, stream, or handle with matching cleanup (`Symbol.dispose`, `AbortController`, `finally`, or framework finalizer).
- **Zero dead code.** Delete unused helpers, props, exports, branches, compat shims, and commented-out code.
- **Lockfile parity.** Every dependency change in `package.json` updates the matching lockfile (`pnpm-lock.yaml` / `package-lock.json`).
- **Regression tests.** Bug fixes include a test that fails before the fix and passes after; keep tests isolated from wall-clock time, unseeded randomness, execution order, and live networks (unless marked E2E).

## Judgement

- **Read-only contracts.** Mark non-mutated parameters and data models `readonly` / `ReadonlyArray<T>`.
- **Options objects.** Group >3 parameters or boolean flags into a named options object.
- **Contract JSDoc.** Document non-obvious invariants, edge cases, and thrown errors on public APIs; omit JSDoc that only repeats TypeScript types.
- **Behavior-focused tests.** Assert observable outputs, rendered states, and error contracts across boundary and failure inputs rather than internal call sequences.
