# Language-Agnostic Integration Tests

This directory contains integration tests that validate HTTP responses from the server, regardless of the implementation language. These tests enable safe refactoring by ensuring the server's behavior remains consistent.

## Overview

The integration tests work by:
1. Making HTTP requests to the running server (GET and POST)
2. Comparing the responses with "golden files" (baseline snapshots)
3. Normalizing dynamic values (like "Time taken") before comparison
4. Reporting any differences

## Directory Structure

```
tests/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── capture_baseline.py    # Script to capture baseline responses
├── integration_test.py    # Main integration test script
└── golden/                # Baseline HTML responses
    ├── get_response.html  # Expected GET response
    └── post_response.html # Expected POST response (time normalized)
```

## Setup

### Install Dependencies

From the project root:

```bash
make install
```

This will create a virtual environment and install all dependencies (codecarbon + requests for integration tests).

Alternatively, you can install manually:

```bash
pip install -r tests/requirements.txt
```

## Usage

### 1. Capture Baseline (First Time Setup)

Before running tests, you need to capture the baseline responses from your current working server:

```bash
# Start the server
cd project/python
make run

# In another terminal, capture baseline
make capture-baseline
```

This creates the golden files that future tests will compare against.

### 2. Run Integration Tests

```bash
# Ensure server is running
cd project/python
make run

# In another terminal, run tests (from project root)
make integration-test
```

Or run directly with Python:

```bash
python tests/integration_test.py
```

## Workflow: Refactoring with Tests

### Scenario: Refactoring Python to Java

1. **Capture baseline from working Python version:**
   ```bash
   cd project/python && make run
   make capture-baseline  # From project root
   ```

2. **Implement Java version**

3. **Test Java version against baseline:**
   ```bash
   # Start Java server on same port (127.0.0.1:8080)
   cd project/java && ./run.sh

   # Run integration tests (from project root)
   make integration-test
   ```

4. **If tests pass:** ✓ Refactoring successful! Behavior is identical.

5. **If tests fail:** Review diff output to see what changed.

### Updating Baseline After Intentional Changes

If you've intentionally changed the HTML output:

1. Verify the new output is correct
2. Update the baseline:
   ```bash
   make capture-baseline
   ```
3. Commit the new golden files to version control

## How It Works

### Dynamic Value Normalization

The POST request returns computation time, which varies between runs:

```html
<p><strong>Time taken:</strong> 1.234 seconds</p>
```

The test scripts normalize this to:

```html
<p><strong>Time taken:</strong> {{TIME}} seconds</p>
```

This allows comparison to focus on structure and content, not timing.

### Regex Pattern

```python
TIME_PATTERN = r'Time taken: [\d.]+ seconds'
TIME_PLACEHOLDER = 'Time taken: {{TIME}} seconds'
```

## Exit Codes

### capture_baseline.py
- `0` - Baseline captured successfully
- `1` - Server error or request failed

### integration_test.py
- `0` - All tests passed
- `1` - One or more tests failed
- `2` - Server not available or setup error

## Extending the Tests

### Adding New Endpoints

1. Add capture logic to `capture_baseline.py`:
   ```python
   def capture_new_endpoint():
       response = requests.get(f"{BASE_URL}/new-endpoint")
       # ... save to golden file
   ```

2. Add test logic to `integration_test.py`:
   ```python
   def test_new_endpoint():
       # ... make request and compare
   ```

### Adding More Dynamic Values

If you need to normalize other dynamic values (timestamps, IDs, etc.):

1. Define the pattern:
   ```python
   TIMESTAMP_PATTERN = r'Generated: \d{4}-\d{2}-\d{2}'
   TIMESTAMP_PLACEHOLDER = 'Generated: {{TIMESTAMP}}'
   ```

2. Update `normalize_time()` function:
   ```python
   def normalize_dynamic_values(html: str) -> str:
       html = re.sub(TIME_PATTERN, TIME_PLACEHOLDER, html)
       html = re.sub(TIMESTAMP_PATTERN, TIMESTAMP_PLACEHOLDER, html)
       return html
   ```

## Troubleshooting

### "Server not available"

Ensure the server is running on `http://127.0.0.1:8080`:

```bash
cd project/python
make run
```

### "Golden file not found"

Run the baseline capture script first:

```bash
python tests/capture_baseline.py
```

### Tests fail after refactoring

1. Check the diff output to see what changed
2. Verify the changes are intentional
3. If intentional, update baseline with `capture_baseline.py`
4. If unintentional, fix the implementation

### Import error for requests

Install dependencies:

```bash
pip install -r tests/requirements.txt
```

## CI/CD Integration

These tests can be integrated into CI/CD pipelines:

```bash
# Example CI script
#!/bin/bash
set -e

# Start server in background
cd project/python
make run &
SERVER_PID=$!

# Wait for server to be ready
sleep 2

# Run integration tests
cd ../..
python tests/integration_test.py

# Cleanup
kill $SERVER_PID
```

## Best Practices

1. **Commit golden files to version control** - They document expected behavior
2. **Run tests before and after refactoring** - Ensures behavioral consistency
3. **Review diffs carefully** - Unexpected changes may indicate bugs
4. **Keep tests language-agnostic** - Don't test implementation details
5. **Update baseline intentionally** - Only when output should change

## Questions?

For issues or questions, refer to the main project documentation or contact the maintainers.
