#!/usr/bin/env python3
"""
Script to measure energy and carbon footprint of server application using CodeCarbon
"""

import os
import signal
import subprocess
import sys
import time

from codecarbon import OfflineEmissionsTracker

NUMBER_OF_REQS = 5


class MeasurementError(Exception):
    """Exception raised when measurement fails"""

    def __init__(self, message, exit_code=None):
        super().__init__(message)
        self.exit_code = exit_code


class MeasurementResult:
    """Class to hold measurement results"""

    def __init__(self, energy, time, co2, country=None, carbon_intensity=None):
        self.energy = energy
        self.time = time
        self.co2 = co2
        self.country = country
        self.carbon_intensity = carbon_intensity

    def __repr__(self):
        return f"MeasurementResult(energy={self.energy:.0f}J, time={self.time:.2f}s, co2={self.co2:.3f}gCO2, country={self.country}, intensity={self.carbon_intensity:.1f}gCO2/kWh)"


def wait_for_server_ready(max_attempts=30, delay=0.5):
    """Wait for server to be ready by attempting health checks with HTTP 200 validation"""
    print(f"  Waiting for server to be ready (expecting HTTP 200)...")
    for attempt in range(max_attempts):
        try:
            result = subprocess.run(
                ["curl", "-s", "-o", "/dev/null", "-w",
                    "%{http_code}", "http://127.0.0.1:8080"],
                capture_output=True,
                text=True,
                timeout=2
            )
            # Check if curl succeeded and returned HTTP 200
            if result.returncode == 0:
                http_code = result.stdout.strip()
                if http_code == "200":
                    print(
                        f"  Server is ready with HTTP 200 (attempt {attempt + 1}/{max_attempts})")
                    return True
                else:
                    print(
                        f"  Server responded with HTTP {http_code} (attempt {attempt + 1}/{max_attempts})")
        except (subprocess.TimeoutExpired, Exception):
            pass
        time.sleep(delay)
    return False


def run_single_measurement(iteration, project_path, num_iterations):
    """Run a single measurement iteration"""
    print(f"Iteration {iteration + 1}/{num_iterations}...")

    server_process = None
    tracker = None

    try:
        # Start the server with "make run" (BEFORE tracking)
        # Let stdout/stderr go to terminal for real-time visibility
        print(f"  Starting server with 'make run' in {project_path}...")
        server_process = subprocess.Popen(
            ["make", "cython"],
            cwd=project_path,
            stdout=None,  # Let stdout go to terminal
            stderr=None,  # Let stderr go to terminal
            text=True
        )

        # Wait for server to be ready with health checks
        if not wait_for_server_ready():
            # Check if server crashed
            if server_process.poll() is not None:
                error_msg = f"Server failed to start (exit code: {server_process.returncode})"
                error_msg += "\nCheck the output above for error details"
                print(f"ERROR: {error_msg}")
                raise MeasurementError(error_msg, server_process.returncode)
            else:
                error_msg = "Server did not respond to health checks within timeout"
                error_msg += "\nServer process is still running but not responding"
                print(f"ERROR: {error_msg}")
                raise MeasurementError(error_msg)

        # Server is ready, now start tracking
        print(f"  Starting energy measurement...")
        tracker = OfflineEmissionsTracker(
            project_name=f"make-run-benchmark-iter-{iteration}",
            country_iso_code='DEU',
            log_level='WARNING',
        )

        start_time = time.time()
        tracker.start()

        # Run N curl commands while tracking (fail fast on any error)
        print(
            f"  Running {NUMBER_OF_REQS} curl requests (measuring energy)...")
        for i in range(NUMBER_OF_REQS):
            try:
                result = subprocess.run(
                    ["curl", "-XPOST", "-w",
                        "\n%{http_code}", "-s", "http://127.0.0.1:8080"],
                    capture_output=True,
                    text=True,
                    timeout=10  # Wait up to 10 seconds for response
                )

                # Check if curl command succeeded
                if result.returncode != 0:
                    error_msg = f"Curl {i+1}/{NUMBER_OF_REQS} failed with exit code {result.returncode}"
                    if result.stderr:
                        error_msg += f"\nStderr: {result.stderr}"
                    print(f"ERROR: {error_msg}")
                    raise MeasurementError(error_msg, result.returncode)

                # Extract HTTP status code (last line of output)
                output_lines = result.stdout.strip().split('\n')
                http_code = output_lines[-1] if output_lines else ""

                # Verify HTTP 200 response
                if http_code != "200":
                    error_msg = f"Curl {i+1}/{NUMBER_OF_REQS} returned HTTP {http_code}, expected 200"
                    if len(output_lines) > 1:
                        response_body = '\n'.join(output_lines[:-1])
                        # First 200 chars
                        error_msg += f"\nResponse body: {response_body[:200]}"
                    print(f"ERROR: {error_msg}")
                    raise MeasurementError(error_msg)

            except subprocess.TimeoutExpired:
                error_msg = f"Curl {i+1}/{NUMBER_OF_REQS} timed out after 10 seconds"
                print(f"ERROR: {error_msg}")
                raise MeasurementError(error_msg)
            except MeasurementError:
                raise  # Re-raise MeasurementError as-is
            except Exception as e:
                error_msg = f"Curl {i+1}/{NUMBER_OF_REQS} error: {e}"
                print(f"ERROR: {error_msg}")
                raise MeasurementError(error_msg)

        print(
            f"  All {NUMBER_OF_REQS} curl requests completed successfully with HTTP 200")

        # Stop tracking BEFORE stopping server
        co2_kg = tracker.stop()  # Returns CO2 in kg
        end_time = time.time()
        execution_time = end_time - start_time

        # Get all data from tracker
        data = tracker.final_emissions_data

        country = data.country_name          # e.g., "Germany"
        energy_kwh = data.energy_consumed       # kWh
        co2_kg = data.emissions             # kg CO2eq

        # Carbon intensity used by CodeCarbon for this run:
        intensity_kg_per_kwh = co2_kg / \
            energy_kwh if energy_kwh else float("nan")

        energy_joules = energy_kwh * 3.6e6  # Convert kWh to J
        co2_grams = co2_kg * 1000  # Convert kg to grams
        intensity_g_per_kwh = intensity_kg_per_kwh * 1000  # Convert to g/kWh

        print(
            f"  Energy: {energy_joules:.0f} J | Time: {execution_time:.2f}s | CO2: {co2_grams:.3f} gCO2 | Country: {country} | Intensity: {intensity_g_per_kwh:.1f} gCO2/kWh")

        return MeasurementResult(energy=energy_joules, time=execution_time, co2=co2_grams, country=country, carbon_intensity=intensity_g_per_kwh)

    except subprocess.SubprocessError as e:
        error_msg = f"Subprocess error: {e}"
        print(f"ERROR: {error_msg}")
        raise MeasurementError(error_msg)
    except MeasurementError:
        # Re-raise MeasurementError as-is
        raise
    except Exception as e:
        error_msg = f"Unexpected error: {e}"
        print(f"ERROR: {error_msg}")
        raise MeasurementError(error_msg)

    finally:
        # Stop the server process (AFTER tracking has stopped)
        if server_process and server_process.poll() is None:
            print(f"  Stopping server...")
            try:
                server_process.terminate()
                # Wait for graceful shutdown
                try:
                    server_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    # Force kill if it doesn't terminate gracefully
                    server_process.kill()
                    server_process.wait()
            except Exception as e:
                print(f"  Warning: Error stopping server: {e}")


def run_server_with_carbon_tracking(project_path):
    """Run the server and track its carbon emissions"""

    # Validate project path
    if not os.path.isdir(project_path):
        print(f"ERROR: Project path does not exist: {project_path}")
        sys.exit(1)

    makefile_path = os.path.join(project_path, "Makefile")
    if not os.path.isfile(makefile_path):
        print(f"ERROR: Makefile not found in: {project_path}")
        sys.exit(1)

    # System optimization - set high priority for this process
    try:
        os.nice(-10)  # Higher priority (requires privileges)
    except PermissionError:
        pass  # Continue without higher priority if not allowed

    # Try to set CPU governor to performance mode for consistency
    try:
        subprocess.run(["cpupower", "frequency-set", "-g", "performance"],
                       capture_output=True, check=False)
    except FileNotFoundError:
        pass  # Continue if cpupower not available

    print(f"Project path: {project_path}")

    # System stabilization
    print("Stabilizing system...")
    time.sleep(2)

    # Run multiple measurements for statistical reliability
    energy_measurements = []
    times = []
    co2_measurements = []
    num_iterations = 3
    country = None
    carbon_intensity = None

    print(f"Running {num_iterations} measurement iterations...")

    for iteration in range(num_iterations):
        try:
            result = run_single_measurement(
                iteration, project_path, num_iterations)
            energy_measurements.append(result.energy)
            times.append(result.time)
            co2_measurements.append(result.co2)
            # Store country and intensity from first measurement
            if iteration == 0:
                country = result.country
                carbon_intensity = result.carbon_intensity
        except MeasurementError as e:
            print(
                f"\nMeasurement failed on iteration {iteration + 1}/{num_iterations}")
            print(f"Error: {e}")
            print("\nExiting due to failure (fail-fast mode)")
            sys.exit(e.exit_code if e.exit_code is not None else 1)

    # Calculate statistics from all measurements
    energy_measurements.sort()
    times.sort()
    co2_measurements.sort()

    # Energy statistics
    median_joules = energy_measurements[len(energy_measurements) // 2]
    mean_joules = sum(energy_measurements) / len(energy_measurements)
    min_joules = min(energy_measurements)
    max_joules = max(energy_measurements)
    std_dev_energy = (
        sum((x - mean_joules) ** 2 for x in energy_measurements) / len(energy_measurements)) ** 0.5
    variation_pct_energy = (max_joules - min_joules) / mean_joules * 100

    # Time statistics
    median_time = times[len(times) // 2]
    mean_time = sum(times) / len(times)
    min_time = min(times)
    max_time = max(times)

    # CO2 statistics
    median_co2 = co2_measurements[len(co2_measurements) // 2]
    mean_co2 = sum(co2_measurements) / len(co2_measurements)
    min_co2 = min(co2_measurements)
    max_co2 = max(co2_measurements)

    print("\n" + "="*70)
    print(f"BENCHMARK RESULTS ({num_iterations} ITERATIONS)")
    print("="*70)

    # Energy results
    print("ENERGY:")
    print(f"  Measurements (J): {[int(x) for x in energy_measurements]}")
    print(f"  Median:    {median_joules:.0f} J  ({median_joules/3600:.3f} Wh)")
    print(f"  Mean:      {mean_joules:.0f} J  ({mean_joules/3600:.3f} Wh)")
    print(f"  Min-Max:   {min_joules:.0f} - {max_joules:.0f} J")
    print(
        f"  Std dev:   {std_dev_energy:.1f} J ({std_dev_energy/mean_joules*100:.1f}%)")
    print(
        f"  Range:     {max_joules - min_joules:.0f} J ({variation_pct_energy:.1f}%)")

    # Time results
    print("\nTIME:")
    print(f"  Measurements (s): {[f'{t:.2f}' for t in times]}")
    print(f"  Median:    {median_time:.2f} s")
    print(f"  Mean:      {mean_time:.2f} s")
    print(f"  Min-Max:   {min_time:.2f} - {max_time:.2f} s")

    # CO2 results
    print("\nCO2 EMISSIONS:")
    print(f"  Measurements (gCO2): {[f'{c:.3f}' for c in co2_measurements]}")
    print(f"  Median:    {median_co2:.3f} gCO2")
    print(f"  Mean:      {mean_co2:.3f} gCO2")
    print(f"  Min-Max:   {min_co2:.3f} - {max_co2:.3f} gCO2")

    print(f"\nLOCATION & CARBON INTENSITY:")
    print(f"  Country:   {country}")
    print(f"  Carbon Intensity: {carbon_intensity:.1f} gCO2/kWh")

    print("="*70)

    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: measure_carbon.py <project_path>")
        print("  project_path: Path where to run 'make run'")
        sys.exit(1)

    project_path = sys.argv[1]
    sys.exit(run_server_with_carbon_tracking(project_path))
