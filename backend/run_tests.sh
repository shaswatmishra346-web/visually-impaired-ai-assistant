#!/bin/bash
# Test runner script for backend

set -e

echo "=== Assistive AI Platform - Backend Tests ==="
echo

# Install test dependencies if not already installed
echo "Installing test dependencies..."
pip install -q pytest pytest-asyncio pytest-mock ruff mypy

echo
echo "=== Running Linting ==="
ruff check app/ tests/

echo
echo "=== Running Type Checking ==="
mypy app/ --ignore-missing-imports

echo
echo "=== Running Unit Tests ==="
pytest tests/ -v --tb=short

echo
echo "=== All checks passed! ==="