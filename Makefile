.PHONY: help install install-dev test clean build-exe run-cli run-server

# Default data directory (can be overridden: make run-cli DATA=./my-data)
DATA ?= ./Data

help:
	@echo "Available commands:"
	@echo "  make install        - Install all dependencies"
	@echo "  make install-dev    - Install development dependencies"
	@echo "  make test           - Run all tests"
	@echo "  make clean          - Remove cache and temporary files"
	@echo "  make build-exe      - Build standalone executable (requires PyInstaller)"
	@echo "  make run-cli        - Run CLI interface (default: DATA=./Data)"
	@echo "  make run-server     - Run web API server (default: DATA=./Data)"
	@echo ""
	@echo "Custom data directory:"
	@echo "  make run-cli DATA=./my-data"
	@echo "  make run-server DATA=./my-data"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install pytest-cov


test:
	pytest -v

test-coverage:
	pytest --cov=bin tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -f completer_cache.pkl
	rm -rf logs/
	rm -rf build/ dist/ *.egg-info

build-exe:
	@echo "Building standalone executable..."
	pip install pyinstaller
	pyinstaller --onefile --name sentence-autocomplete cli.py

run-cli:
	python cli.py --data $(DATA)

run-server:
	python react-component/api_server.py --data $(DATA)

deploy: clean install test
	@echo "Project is ready for deployment!"
