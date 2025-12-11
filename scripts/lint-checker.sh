#!/bin/bash

set -e

# source ./.env.test

# Using the pyproject.toml's [tool.ruff.lint] config, this replaces:
# - black --diff src tests
# - flake8 src tests
# - isort --check src tests
uvx ruff check src/ tests/
uvx ruff format --diff  src/ tests/
