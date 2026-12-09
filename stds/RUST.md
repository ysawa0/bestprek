# Rust Coding Standards

Apply every rule below to Rust diffs reviewed by `/code-review`.

## Hard

- **Propagate errors.** Return `Result`/`Option` with `?` and contextual errors in production paths; reserve `.expect("invariant")` for proven invariants and test code.
- **Minimal, justified `unsafe`.** Keep `unsafe` blocks as small as possible and state the exact invariants upheld in a `// SAFETY:` comment.
- **Unrepresentable invalid states.** Encode domain states and lifecycles with enums, newtypes, and typestates instead of loosely coupled booleans or sentinel values.
- **Safe indexing and arithmetic.** Use `.get()`, pattern matching, and checked or saturating arithmetic on untrusted or boundary inputs instead of unchecked indexing or overflowing math.
- **Non-blocking async.** Offload blocking I/O and CPU-heavy work inside `async fn` via `spawn_blocking`, set timeouts on external I/O, and cancel or join spawned tasks on shutdown.
- **Short lock scopes.** Drop mutex and rwlock guards before `.await` points or external I/O to prevent deadlocks and contention.
- **Minimal visibility.** Keep items private by default, widening to `pub(crate)` before `pub`; pass state explicitly instead of using mutable globals.
- **Zero dead code.** Delete unused items, branches, compat shims, and commented-out code.
- **Lockfile parity.** Every dependency change in `Cargo.toml` updates `Cargo.lock`.
- **Regression tests.** Bug fixes include a test that fails before the fix and passes after; keep tests isolated from wall-clock time, unseeded randomness, execution order, and live networks (unless marked integration).

## Judgement

- **Borrow in parameters.** Accept `&str`, `&[T]`, `&Path`, or `impl AsRef<...>` rather than `&String`, `&Vec<T>`, or `&PathBuf` when ownership is not needed.
- **Deliberate clones.** Borrow or pass references instead of calling `.clone()` unless ownership transfer is required.
- **Idiomatic trait impls.** Derive `Debug`, `Clone`, `PartialEq`, and `Eq` where natural; implement `From`/`TryFrom`, `Display`, and `Error` consistently.
- **Config structs or builders.** Group >3 parameters or boolean flags into a config struct or builder.
- **Contract doc comments.** Add `///` docs (including `# Errors` and `# Panics`) on public APIs whose contract is not obvious from the signature.
- **Behavior-focused tests.** Assert observable outputs, error variants, and boundary inputs (empty, zero, overflow, invalid UTF-8) rather than internal helpers.
