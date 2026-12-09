# Python Coding Standards

Apply every rule below to Python diffs reviewed by `/code-review`.

## Hard

- **Pure imports.** Modules define symbols only; I/O, subprocesses, and mutable state live inside functions and `main()` under `if __name__ == "__main__":`.
- **Structured boundaries.** Cross-module data uses `@dataclass(slots=True, frozen=True)`, `TypedDict`, `NamedTuple`, or `Enum`; parse external inputs (CLI, JSON, YAML, env, subprocess output) into typed domain objects at the edge.
- **Private encapsulation.** Prefix module-internal symbols with `_`; non-test modules import only public symbols.
- **Immutable arguments.** Return new values instead of mutating caller-owned containers unless the function name explicitly signals in-place mutation.
- **Fail fast.** Raise specific built-in or `*Error` exceptions (subclasses of `Exception`, named without module stutter such as `grade.ParseError`) on invalid state rather than coercing or swallowing failures.
- **Specific catches.** Catch narrow exception types; reserve broad `Exception` for top-level isolation boundaries (CLI `main`, worker/harness boundary) or re-raising with `raise ... from err`.
- **Explicit `None` checks.** Test `is None` / `is not None` whenever `0`, `0.0`, `""`, or `False` is a valid distinct value.
- **Pure `@property`.** Keep properties O(1) and side-effect-free; use methods for I/O, subprocesses, or heavy computation.
- **Simple comprehensions.** Limit comprehensions to one `for` clause and a pure expression; use explicit `for` loops for nested iteration or side effects.
- **Bounded I/O.** Every external HTTP call, socket, subprocess, or lock wait specifies an explicit timeout (or documents why unbounded is required).
- **Non-blocking async.** Offload synchronous I/O inside `async def` to async APIs or `asyncio.to_thread`.
- **Safe paths.** Validate that resolved external paths stay under the intended root before reading or writing.
- **Zero dead code.** Delete unused helpers, parameters, branches, compat shims, and commented-out code.
- **Lockfile parity.** Every dependency change in `pyproject.toml` updates `uv.lock`.
- **Regression tests.** Bug fixes include a test that fails before the fix and passes after; keep tests isolated from wall-clock time, unseeded randomness, execution order, and live networks (unless marked E2E).

## Judgement

- **Abstract inputs, concrete returns.** Accept `collections.abc` (`Sequence`, `Mapping`, `Iterable`) for read-only parameters; return concrete types.
- **Keyword-only flags.** Use `*` to make boolean flags and >3-parameter functions keyword-only at call sites.
- **Contract docstrings.** Write Google-style docstrings (`Args`, `Returns`, `Raises`) on public APIs whose contract is not obvious from the signature; omit them on trivial helpers.
- **Behavior-focused tests.** Assert observable outputs, files, exit codes, and error contracts across boundary and failure inputs; use `@pytest.mark.parametrize` for matrices.
