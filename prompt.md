# Python → Rust Translation Contract

**Goal**: Translate Python project to Rust with **zero behaviour changes**.

## Directories
- Python: `project/python/` (has Makefile with test/run targets)
- Rust: `project/rust/` (needs Makefile with: test, build, clippy, run - where run expects build done)
- Integration tests: Root `Makefile`

## Success Criteria
1. Compiles without errors or warnings
2. All translated unit tests pass
3. Integration tests pass (`make integration-test` from root)

## Critical Requirements

**Algorithm Preservation**
- **Preserve algorithms exactly** - same logic flow, same steps, same order
- **No optimizations** - do not improve performance or use "better" algorithms
- Exact same inputs, outputs, side effects, edge cases, error cases
- Match even quirks and oddities in the original code

**HTML Preservation**
- Do not change the HTML embedded, the resulting HTML will be strictly compared by `make integration-test`

**API Compatibility**
- Same routes, HTTP methods, status codes, JSON shape, headers
- Integration tests run unchanged against Rust server

**Testing**
- Translate all unit tests following Rust conventions
- All tests must pass before proceeding
- Integration tests validate complete behaviour match

## Technical Freedom

**You have full autonomy to choose:**
- Dependencies and crates (use standard, popular, industry-default choices)
- Project structure (workspace, modules, organization)
- Build system setup (Cargo setup, Makefile targets)
- Rust idioms and patterns (as long as behavior is identical)

**Just ensure the translated code:**
- Behaves identically to Python version
- Passes all tests (unit + integration)
- Compiles cleanly without warnings

## Execution

Analyze the Python project, plan your approach, set up the Rust project, and translate systematically. Track progress with TodoWrite. Test incrementally.
