# Go Coding Standards

Apply every rule below to Go diffs reviewed by `/code-review`.

## Hard

- **Value interfaces.** Pass and store interfaces as values (`io.Reader`) rather than pointers (`*io.Reader`).
- **Interface assertions.** Verify intended interface satisfaction at compile time with `var _ Interface = (*Impl)(nil)`.
- **Unexported value mutexes.** Store `sync.Mutex` and `sync.RWMutex` as unexported value fields (`mu sync.Mutex`) so lock methods stay off exported structs.
- **Boundary copies.** Copy incoming slices and maps before storing them and copy internal slices and maps before returning them to isolate internal state from caller mutations.
- **Deferred cleanup.** Pair resource acquisition (locks, files, response bodies, cancel funcs) immediately with `defer`; extract a helper when acquiring resources inside a loop.
- **Channel capacity.** Keep channels unbuffered (`0`) or buffered to `1`; larger buffers require an inline comment justifying the bound.
- **Non-zero enums.** Start `iota` enums at `1` (`iota + 1`) unless zero is a valid, intentional default.
- **Typed time.** Use `time.Time` for instants and `time.Duration` for intervals across internal APIs and structs; convert to raw numeric units only at serialization boundaries.
- **Single error handling.** Handle each error once — either wrap and return it (`%w` when callers inspect it, `%v` to hide internals) or log/recover it, never both.
- **`errors.Is` and `errors.As`.** Match sentinel and typed errors with `errors.Is`/`errors.As` instead of `==`, type assertions, or string matching; export error types or sentinels only when callers branch on them.
- **Return errors.** Propagate failures as `error` values in production paths; reserve `panic` for unreachable invariants or test helpers.
- **Dependency injection over globals.** Pass dependencies via structs or parameters instead of mutating package-level variables.
- **Explicit struct composition.** Use named fields or unexported types on exported structs so embedded internal methods stay off the public API.
- **Explicit initialization.** Construct state via explicit constructors or `main()`; reserve `init()` strictly for deterministic, side-effect-free registration with zero I/O or goroutines.
- **Explicit struct tags.** Tag every exported field on serialized structs (`json:"..."`, `yaml:"..."`) so wire formats survive refactors.
- **Bounded goroutines.** Give every spawned goroutine an explicit exit signal (`context.Context` or closed channel) and a wait handle (`sync.WaitGroup` or `errgroup`) so callers can stop and join it.
- **Keyed struct literals.** Initialize structs with explicit field names and omit zero-value fields unless clarifying intent.
- **Regression tests.** Bug fixes include a test that fails before the fix and passes after; keep tests isolated from wall-clock time, unseeded randomness, execution order, and live networks (unless integration-tagged).

## Judgement

- **Receiver consistency.** Use pointer receivers if any method mutates the receiver or holds a mutex or non-copyable field; use value receivers for small immutable values.
- **Typed atomics.** Prefer stdlib typed atomics (`atomic.Bool`, `atomic.Int64`, `atomic.Pointer[T]`) over raw `atomic.Load*`/`Store*` calls on primitives.
- **Thin `main`.** Delegate CLI work to a `run(...) error` helper so `main()` exits in one place and logic remains testable.
- **Allocation hygiene.** Preallocate slices and maps (`make(..., 0, n)` / `make(map[K]V, n)`) when capacity is known; prefer `strconv` over `fmt` and avoid repeated `[]byte(s)` conversions in hot loops.
- **Nil empty slices.** Declare empty slices with `var s []T` instead of `[]T{}` unless JSON or serialization specifically requires `[]` over `null`.
- **Named options.** Replace ambiguous boolean or numeric parameter lists with a config struct, functional options, or named constants.
- **Table-driven tests.** Use table-driven subtests (`t.Run`) for multi-case coverage with uniform assertions inside the loop body.
