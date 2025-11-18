# Python Performance Optimization Demo

A Flask-based web application demonstrating CPU-intensive computations and comparing different Python performance optimization approaches.

## Overview

This project implements computationally expensive operations (prime number calculation and matrix multiplication) and provides a web interface to benchmark their performance. It supports multiple optimization strategies including Cython, Nuitka, Numba, and PyPy.

## Features

- **Web Interface**: Flask app with interactive computation triggers
- **Prime Calculation**: Computes primes up to 1,000,000
- **Matrix Operations**: 200x200 matrix multiplication
- **Multiple Optimizations**: Test with Cython, Nuitka, Numba, and PyPy
- **Test Suite**: Unit and integration tests included

## Requirements

- Python 3.10+
- Poetry for dependency management

## Installation

```bash
poetry install
```

To install build dependencies for optimization tools:

```bash
poetry install --with build
```

## Usage

### Run the Flask Application

```bash
make run
# or
poetry run python main.py
```

Visit `http://127.0.0.1:8080` and click "Run Heavy Computation" to trigger the benchmark.

### Build with Optimizations

```bash
# Compile with Cython
make cython

# Compile with Nuitka
make nuitka

# Run with Numba JIT
make numba

# Run with PyPy
make pypy

# Build all variants
make all
```

### Testing

```bash
# Run all tests
make test

# Run unit tests only
make test-unit

# Run integration tests only
make test-integration
```

### Clean Build Artifacts

```bash
make clean
```

## Project Structure

```
.
├── main.py              # Flask app with computation logic
├── test_main.py         # Unit and integration tests
├── test_service.py      # Black box service tests
├── pyproject.toml       # Poetry dependencies
├── Makefile             # Build and test automation
└── test.sh              # Test runner script
```

## Performance Optimizations

This project allows you to compare:

- **Standard Python**: Baseline performance
- **Cython**: Compiles Python to C for improved speed
- **Nuitka**: Compiles Python to standalone executables
- **Numba**: JIT compilation for numerical operations
- **PyPy**: Alternative Python interpreter with JIT

## License

See project license file for details.
