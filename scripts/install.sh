#!/bin/bash

source .env.test

[[ ! -d .venv ]] && uv venv --python $(cat .python-version)

uv cache dir
uv pip list

# https://docs.astral.sh/uv/concepts/cache/#dependency-caching
uv sync --refresh

uv pip install -r pyproject.toml
