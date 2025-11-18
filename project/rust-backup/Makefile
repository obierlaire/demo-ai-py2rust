.PHONY: test build clippy run clean

# Run tests
test:
	@echo "Running tests..."
	cargo test

# Build the project in release mode
build:
	@echo "Building project..."
	cargo build --release

# Run clippy linter
clippy:
	@echo "Running clippy..."
	cargo clippy -- -D warnings

# Run the server (expects build to be done)
run:
	@echo "Running the server..."
	./target/release/prime

# Clean build artifacts
clean:
	@echo "Cleaning..."
	cargo clean
