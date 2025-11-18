import unittest
import json
from main import app, calculate_primes_up_to, matrix_multiply
import requests
from multiprocessing import Process
import time
import re


def run_flask_server():
    """Function to run the Flask server for testing."""
    app.run(host='127.0.0.1', port=8080)


class TestComputationalFunctions(unittest.TestCase):
    """Unit tests for computational functions."""

    def test_calculate_primes_small(self):
        """Test prime calculation with small numbers."""
        primes = calculate_primes_up_to(10)
        self.assertEqual(primes, [2, 3, 5, 7])

    def test_calculate_primes_larger(self):
        """Test prime calculation with larger numbers."""
        primes = calculate_primes_up_to(20)
        self.assertEqual(primes, [2, 3, 5, 7, 11, 13, 17, 19])

    def test_matrix_multiply_2x2(self):
        """Test matrix multiplication with 2x2 matrices."""
        result = matrix_multiply(2)
        expected = [[0, 1],
                    [0, 2]]
        self.assertEqual(result, expected)

    def test_matrix_multiply_3x3(self):
        """Test matrix multiplication with 3x3 matrices."""
        result = matrix_multiply(3)
        expected = [[0, 5, 10],
                    [0, 8, 16],
                    [0, 11, 22]]
        self.assertEqual(result, expected)
        total_sum = sum(sum(row) for row in result)
        self.assertEqual(total_sum, 72)


class TestWebInterface(unittest.TestCase):
    """Integration tests for web interface."""

    @classmethod
    def setUpClass(cls):
        """Start Flask server in a separate process."""
        # Use the standalone function instead of lambda
        cls.server = Process(target=run_flask_server)
        cls.server.start()
        # Give the server a moment to start up
        time.sleep(2)

        # Check if server is actually running
        max_retries = 5
        for i in range(max_retries):
            try:
                requests.get('http://127.0.0.1:8080/')
                break
            except requests.ConnectionError:
                if i == max_retries - 1:
                    raise
                time.sleep(1)

    @classmethod
    def tearDownClass(cls):
        """Shut down the Flask server."""
        if hasattr(cls, 'server'):
            cls.server.terminate()
            cls.server.join(timeout=1)
            if cls.server.is_alive():
                cls.server.kill()  # Force kill if still alive

    def setUp(self):
        """Ensure server is running before each test."""
        try:
            requests.get('http://127.0.0.1:8080/')
        except requests.ConnectionError:
            self.skipTest("Server is not running")

    def test_get_homepage(self):
        """Test GET request to homepage with detailed structure validation."""
        response = requests.get('http://127.0.0.1:8080/')
        self.assertEqual(response.status_code, 200)

        content = response.text

        # Check main content
        self.assertIn('Performance Demonstration', content)
        self.assertIn('Run Heavy Computation', content)

        # Validate HTML structure
        required_elements = [
            '<!DOCTYPE html>',
            '<html lang="en">',
            '<meta charset="UTF-8">',
            '<meta name="viewport"',
            '<title>Performance Demo</title>',
            '<h1>Performance Demonstration</h1>',
            '<form action="/" method="post">',
            '<button type="submit">Run Heavy Computation</button>'
        ]
        for element in required_elements:
            self.assertIn(element, content, f"Missing element: {element}")

        # Validate CSS styles
        required_styles = [
            'font-family: Arial, sans-serif',
            'max-width: 800px',
            'margin: 0 auto',
            'padding: 20px'
        ]
        for style in required_styles:
            self.assertIn(style, content, f"Missing style: {style}")

    def test_post_computation(self):
        """Test POST request for computation with exact value validation."""
        response = requests.post('http://127.0.0.1:8080/')
        self.assertEqual(response.status_code, 200)
        content = response.text

        # Check if computation results are present
        self.assertIn('Results:', content)
        self.assertIn('Time taken:', content)
        self.assertIn('Number of primes found:', content)
        self.assertIn('Last few primes:', content)
        self.assertIn('Matrix multiplication sum:', content)

        # Validate EXACT prime number calculations
        prime_count = re.search(r'Number of primes found: (\d+)', content)
        self.assertIsNotNone(prime_count, "Prime count not found in response")
        count = int(prime_count.group(1))
        self.assertEqual(count, 78498, "Incorrect number of primes found")

        # Validate EXACT matrix multiplication for 200x200 matrices
        matrix_sum = re.search(r'Matrix multiplication sum: (\d+)', content)
        self.assertIsNotNone(matrix_sum, "Matrix multiplication sum not found")
        sum_value = int(matrix_sum.group(1))
        expected_sum = 18414465000000
        self.assertEqual(sum_value, expected_sum,
                         f"Incorrect matrix multiplication sum. Expected {expected_sum}, got {sum_value}")

        # Validate timing information
        time_match = re.search(r'Time taken: ([\d.]+) seconds', content)
        self.assertIsNotNone(time_match, "Time taken not found in response")
        time_taken = float(time_match.group(1))
        self.assertGreater(
            time_taken, 0.01, "Computation time suspiciously short")

        # Validate EXACT last primes
        primes_match = re.search(r'Last few primes: \[([\d, ]+)\]', content)
        self.assertIsNotNone(primes_match, "Last primes not found in response")
        last_primes = eval(f"[{primes_match.group(1)}]")
        expected_last_primes = [999953, 999959, 999961, 999979, 999983]
        self.assertEqual(last_primes, expected_last_primes,
                         "Incorrect last prime numbers")

    def test_error_handling(self):
        """Test service handles invalid requests appropriately."""
        # Test non-existent endpoint
        response = requests.get('http://127.0.0.1:8080/nonexistent')
        self.assertEqual(response.status_code, 404,
                         "Should return 404 for non-existent paths")


if __name__ == '__main__':
    unittest.main()
