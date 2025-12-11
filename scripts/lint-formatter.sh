#!/bin/bash

set -e

# source ./.env.test

# Using the pyproject.toml's [tool.ruff.lint] config, this replaces:
# - black src tests
# - isort src tests
uvx ruff check --fix .
uvx ruff format
