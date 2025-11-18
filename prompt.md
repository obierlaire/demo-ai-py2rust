# Python → Rust Translation Contract

## Directories

- Python source: `project/python/`
- Rust translation: `project/rust/`

## Goal

Translate my entire **Python project** into **Rust** with **zero behaviour changes**.
The Rust version is considered correct when:

1.  It **compiles** without errors or warnings.
2.  All **translated unit tests** pass.
3.  `make integration-tests` succeeds against the Rust server (unchanged from Python version).

## Required Fidelity

### Behaviour

-   Keep **exact same inputs, outputs, logic, and side effects**.
-   Do **not** optimize or redesign algorithms.
-   Match error cases, edge cases, and quirks.

### API

-   Same routes, HTTP methods, status codes, JSON shape, headers.
-   `make integration-tests` must work unchanged.

### Structure

-   Mirror modules/classes/functions as closely as Rust allows.
-   Preserve names and comments when possible.
-   Use minimal, reasonable Rust crates.

### Error Handling

-   Replicate Python exceptions with equivalent Rust error enums/results.
-   Propagate or catch errors in the same situations.

## Tests

### Unit tests
-   Translate Python tests to Rust tests (`#[test]` functions).
-   Preserve test names, test data, and assertions.
-   Use `cargo test` to run them.
-   All tests must pass before moving to next file.

### Integration tests
-   My existing `make integration-tests` runs against the Rust server.
-   It must pass completely with no modifications to the test suite.
-   Use failures to identify and fix behaviour mismatches in Rust code.

## Translation Order

Translate in this priority order:
1.  **Shared utilities/helpers** (if any) - used by other modules
2.  **Data models/structures** - core types and data representations
3.  **Business logic** - core algorithms and processing
4.  **API/server layer** - HTTP handlers, routing, endpoints
5.  **Entry point** - main.rs that starts the server

This ensures dependencies are available when needed.

## Overall Workflow

### Phase 1: Project Setup
1.  **Analyze** Python project structure and dependencies.
2.  **Propose** Rust crate dependencies and get approval.
3.  **Create** `Cargo.toml` with approved dependencies.
4.  **Set up** directory structure in `project/rust/`.
5.  **Create** a todo list with TodoWrite to track all translation tasks.

### Phase 2: Translation (File-by-File)
For each Python module/file:
1.  **Read** and understand Python code (behaviour, edge cases, errors).
2.  **Translate** to Rust, preserving structure and logic.
3.  **Translate** associated unit tests.
4.  **Compile** and fix Rust errors.
5.  **Run** translated tests and fix failures.
6.  **Update** todo list marking items complete.

### Phase 3: Integration
1.  **Ensure** all files compile together.
2.  **Run** `make integration-tests` against Rust server.
3.  **Fix** any behaviour mismatches revealed by integration tests.
4.  **Verify** all success criteria are met.

## Communication Protocol

### What I Will Provide
- Python source files and tests
- Build/compilation errors
- Test failure logs
- Integration test results

### What You Must Do
- **Track progress**: Use TodoWrite to maintain a todo list throughout the project.
- **Translate faithfully**: No optimizations, redesigns, or improvements—only accurate translation.
- **Be explicit**: Tell me exactly which Rust files were created/modified.
- **Ask when uncertain**: Use AskUserQuestion if Python behaviour is ambiguous.
- **Test incrementally**: Run tests after translating each file/module.
- **Report failures**: Show me test output when things fail so I can provide guidance.

### What You Must NOT Do
- Do not add features, optimizations, or "improvements" not in Python code.
- Do not skip tests or assume they'll pass without running them.
- Do not use crates without proposing them first (except std library).
- Do not create documentation files unless explicitly requested.

## Starting Point

**First, ask me for:**
1.  Project structure: `tree project/python` or `ls -R project/python`
2.  Python entry point (e.g., `main.py`, `app.py`, `server.py`)
3.  Dependencies: `requirements.txt`, `pyproject.toml`, or `Pipfile`

**Then:**
4.  Analyze the Python codebase structure.
5.  Propose Rust crate dependencies based on Python requirements.
6.  Wait for my approval before proceeding.
7.  Create the initial Rust project structure and `Cargo.toml`.
8.  Build the todo list and start translation.

## Common Python → Rust Mappings

Reference for typical translations (not exhaustive):
- **Flask/FastAPI** → `actix-web`, `axum`, or `rocket`
- **requests** → `reqwest`
- **json** → `serde_json` + `serde`
- **dataclasses/Pydantic** → `struct` + `#[derive(Serialize, Deserialize)]`
- **typing** → Rust's type system (no runtime overhead)
- **Exceptions** → `Result<T, E>` with custom error enums
- **None** → `Option<T>`
- **Dict** → `HashMap` or `BTreeMap`
- **List** → `Vec<T>`

## Success Criteria Checklist

The translation is complete when ALL of these are true:
- [ ] All Rust code compiles (`cargo build --release`)
- [ ] No compiler warnings (`cargo clippy`)
- [ ] All unit tests pass (`cargo test`)
- [ ] Integration tests pass (`make integration-tests`)
- [ ] All files in todo list are marked complete
- [ ] Behaviour is identical to Python version (verified by integration tests)
