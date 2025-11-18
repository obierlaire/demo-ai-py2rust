.PHONY: install clean help venv capture-baseline integration-test

# Python interpreter to use
PYTHON := python3

# Virtual environment directory
VENV := venv

# Pip in virtual environment
PIP := $(VENV)/bin/pip

# Python in virtual environment
VENV_PYTHON := $(VENV)/bin/python

help: ## Show this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

venv: ## Create virtual environment
	@if [ ! -d "$(VENV)" ]; then \
		echo "Creating virtual environment..."; \
		$(PYTHON) -m venv $(VENV); \
		echo "Virtual environment created at $(VENV)"; \
	else \
		echo "Virtual environment already exists at $(VENV)"; \
	fi

install: venv ## Install dependencies for measure_carbon.py and integration tests
	@echo "Installing dependencies..."
	$(PIP) install --upgrade pip
	$(PIP) install codecarbon
	$(PIP) install -r tests/requirements.txt
	@echo ""
	@echo "Installation complete!"
	@echo "To use the script, activate the virtual environment:"
	@echo "  source $(VENV)/bin/activate"
	@echo "Then run: ./measure_carbon.py <project_path>"

clean: ## Remove virtual environment and cache files
	@echo "Cleaning up..."
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Clean complete!"

capture-baseline: ## Capture baseline golden files for integration tests
	@echo "Capturing baseline responses..."
	@echo "Note: Server must be running at http://127.0.0.1:8080"
	$(VENV_PYTHON) tests/capture_baseline.py

integration-test: ## Run language-agnostic integration tests
	@echo "Running integration tests..."
	@echo "Note: Server must be running at http://127.0.0.1:8080"
	$(VENV_PYTHON) tests/integration_test.py
