#!/usr/bin/env python3
"""
Language-Agnostic Integration Tests

This script validates that the server's HTTP responses match the expected
golden files. It's designed to be language-agnostic, meaning you can refactor
the server implementation (Python → Java, etc.) and these tests will still pass
as long as the HTML output remains the same.

Usage:
    1. Start the server to test
    2. Run: python tests/integration_test.py

Exit codes:
    0 - All tests passed
    1 - One or more tests failed
    2 - Server not available or setup error
"""

import re
import sys
from difflib import unified_diff
from pathlib import Path

try:
    import requests
except ImportError:
    print("Error: 'requests' library not found.")
    print("Install it with: pip install -r tests/requirements.txt")
    sys.exit(2)


BASE_URL = "http://127.0.0.1:8080"
GOLDEN_DIR = Path(__file__).parent / "golden"
TIME_PATTERN = r'Time taken: [\d.]+ seconds'
TIME_PLACEHOLDER = 'Time taken: {{TIME}} seconds'

# Test results tracking
tests_passed = 0
tests_failed = 0


def normalize_time(html_content: str) -> str:
    """Replace actual time values with placeholder for comparison."""
    return re.sub(TIME_PATTERN, TIME_PLACEHOLDER, html_content)


def normalize_whitespace(content: str) -> str:
    """
    Normalize whitespace for lenient comparison.
    - Strips leading/trailing whitespace from each line
    - Removes empty lines
    - Normalizes line endings
    """
    lines = content.splitlines()
    normalized_lines = [line.strip() for line in lines if line.strip()]
    return '\n'.join(normalized_lines)


def print_diff(expected: str, actual: str, test_name: str):
    """Print unified diff between expected and actual content."""
    expected_lines = expected.splitlines(keepends=True)
    actual_lines = actual.splitlines(keepends=True)

    diff = unified_diff(
        expected_lines,
        actual_lines,
        fromfile=f'expected ({test_name})',
        tofile=f'actual ({test_name})',
        lineterm=''
    )

    print("\n" + "=" * 60)
    print("DIFF OUTPUT:")
    print("=" * 60)
    for line in diff:
        print(line)
    print("=" * 60)


def test_get_request():
    """Test GET request to homepage."""
    global tests_passed, tests_failed

    test_name = "GET /"
    print(f"\nRunning test: {test_name}")
    print("-" * 60)

    # Load expected response
    golden_file = GOLDEN_DIR / "get_response.html"
    if not golden_file.exists():
        print(f"✗ FAILED: Golden file not found: {golden_file}")
        print("  Run 'python tests/capture_baseline.py' first to create baseline.")
        tests_failed += 1
        return

    expected_html = golden_file.read_text(encoding='utf-8')

    # Make request
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"✗ FAILED: Request error: {e}")
        tests_failed += 1
        return

    actual_html = response.text

    # Normalize whitespace for lenient comparison
    normalized_expected = normalize_whitespace(expected_html)
    normalized_actual = normalize_whitespace(actual_html)

    # Compare
    if normalized_expected == normalized_actual:
        print(f"✓ PASSED")
        print(f"  Status: {response.status_code}")
        print(f"  Response size: {len(actual_html)} bytes")
        tests_passed += 1
    else:
        print(f"✗ FAILED: Response does not match golden file")
        print(f"  Expected size: {len(expected_html)} bytes")
        print(f"  Actual size: {len(actual_html)} bytes")
        print_diff(normalized_expected, normalized_actual, test_name)
        tests_failed += 1


def test_post_request():
    """Test POST request with computation."""
    global tests_passed, tests_failed

    test_name = "POST /"
    print(f"\nRunning test: {test_name}")
    print("-" * 60)

    # Load expected response
    golden_file = GOLDEN_DIR / "post_response.html"
    if not golden_file.exists():
        print(f"✗ FAILED: Golden file not found: {golden_file}")
        print("  Run 'python tests/capture_baseline.py' first to create baseline.")
        tests_failed += 1
        return

    expected_html = golden_file.read_text(encoding='utf-8')

    # Make request
    try:
        response = requests.post(f"{BASE_URL}/", timeout=30)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"✗ FAILED: Request error: {e}")
        tests_failed += 1
        return

    actual_html = response.text

    # Extract actual time before normalizing (for informational output)
    time_match = re.search(TIME_PATTERN, actual_html)
    actual_time = time_match.group(0) if time_match else "N/A"

    # Normalize time and whitespace for comparison
    normalized_actual = normalize_time(actual_html)
    normalized_actual = normalize_whitespace(normalized_actual)
    normalized_expected = normalize_whitespace(expected_html)

    # Compare
    if normalized_expected == normalized_actual:
        print(f"✓ PASSED")
        print(f"  Status: {response.status_code}")
        print(f"  Response size: {len(actual_html)} bytes")
        print(f"  Computation time: {actual_time} (normalized for comparison)")
        tests_passed += 1
    else:
        print(f"✗ FAILED: Response does not match golden file")
        print(f"  Expected size: {len(expected_html)} bytes")
        print(f"  Actual size: {len(normalized_actual)} bytes")
        print(f"  Computation time: {actual_time}")
        print_diff(normalized_expected, normalized_actual, test_name)
        tests_failed += 1


def check_server_availability():
    """Check if server is running and accessible."""
    print("Checking server availability...")
    try:
        response = requests.get(BASE_URL, timeout=5)
        print(f"✓ Server is running at {BASE_URL}")
        print(f"  Status: {response.status_code}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Server not available: {e}")
        print("\nPlease start the server first:")
        print("  cd project/python && make run")
        return False


def check_golden_files():
    """Verify that golden files exist."""
    get_file = GOLDEN_DIR / "get_response.html"
    post_file = GOLDEN_DIR / "post_response.html"

    if not get_file.exists() or not post_file.exists():
        print(f"\n✗ Golden files not found in {GOLDEN_DIR}")
        print("\nPlease run the baseline capture script first:")
        print("  python tests/capture_baseline.py")
        return False

    print(f"✓ Golden files found in {GOLDEN_DIR}")
    return True


def main():
    """Main entry point."""
    print("=" * 60)
    print("Language-Agnostic Integration Tests")
    print("=" * 60)
    print(f"Target server: {BASE_URL}")
    print(f"Golden files: {GOLDEN_DIR}")
    print()

    # Pre-flight checks
    if not check_server_availability():
        sys.exit(2)

    if not check_golden_files():
        sys.exit(2)

    print()
    print("=" * 60)
    print("Running Tests")
    print("=" * 60)

    # Run tests
    test_get_request()
    test_post_request()

    # Print summary
    print()
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}")
    print(f"Tests failed: {tests_failed}")
    print(f"Total tests:  {tests_passed + tests_failed}")
    print("=" * 60)

    if tests_failed == 0:
        print("✓ All tests passed!")
        sys.exit(0)
    else:
        print("✗ Some tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
