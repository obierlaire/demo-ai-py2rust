#!/usr/bin/env python3
"""
Baseline Capture Script

This script captures the current HTML responses from the server
and saves them as golden files for future comparison.

Usage:
    1. Start the server: cd project/python && make run
    2. Run this script: python tests/capture_baseline.py
"""

import re
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("Error: 'requests' library not found.")
    print("Install it with: pip install requests")
    sys.exit(1)


BASE_URL = "http://127.0.0.1:8080"
GOLDEN_DIR = Path(__file__).parent / "golden"
TIME_PATTERN = r'Time taken: [\d.]+ seconds'
TIME_PLACEHOLDER = 'Time taken: {{TIME}} seconds'


def normalize_time(html_content: str) -> str:
    """Replace actual time values with placeholder for comparison."""
    return re.sub(TIME_PATTERN, TIME_PLACEHOLDER, html_content)


def capture_get_response():
    """Capture GET request to homepage."""
    print("Capturing GET / response...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        response.raise_for_status()

        html_content = response.text
        output_file = GOLDEN_DIR / "get_response.html"
        output_file.write_text(html_content, encoding='utf-8')

        print(f"✓ GET response saved to {output_file}")
        print(f"  Status: {response.status_code}")
        print(f"  Size: {len(html_content)} bytes")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to capture GET response: {e}")
        sys.exit(1)


def capture_post_response():
    """Capture POST request with computation."""
    print("\nCapturing POST / response...")
    try:
        response = requests.post(f"{BASE_URL}/", timeout=30)
        response.raise_for_status()

        html_content = response.text

        # Extract the actual time for informational purposes
        time_match = re.search(TIME_PATTERN, html_content)
        actual_time = time_match.group(0) if time_match else "N/A"

        # Normalize time for golden file
        normalized_content = normalize_time(html_content)
        output_file = GOLDEN_DIR / "post_response.html"
        output_file.write_text(normalized_content, encoding='utf-8')

        print(f"✓ POST response saved to {output_file}")
        print(f"  Status: {response.status_code}")
        print(f"  Size: {len(html_content)} bytes")
        print(f"  Actual time: {actual_time} (normalized in golden file)")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to capture POST response: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    print("=" * 60)
    print("Baseline Capture Script")
    print("=" * 60)
    print(f"Target server: {BASE_URL}")
    print(f"Golden files directory: {GOLDEN_DIR}")
    print()

    # Ensure golden directory exists
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)

    # Check server availability
    print("Checking server availability...")
    try:
        response = requests.get(BASE_URL, timeout=5)
        print(f"✓ Server is running (Status: {response.status_code})")
        print()
    except requests.exceptions.RequestException as e:
        print(f"✗ Server not available: {e}")
        print("\nPlease start the server first:")
        print("  cd project/python && make run")
        sys.exit(1)

    # Capture responses
    capture_get_response()
    capture_post_response()

    print()
    print("=" * 60)
    print("✓ Baseline capture completed successfully!")
    print("=" * 60)
    print("\nGolden files created:")
    print(f"  - {GOLDEN_DIR / 'get_response.html'}")
    print(f"  - {GOLDEN_DIR / 'post_response.html'}")
    print("\nThese files will be used as reference for integration tests.")


if __name__ == "__main__":
    main()
