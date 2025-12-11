DOCKER_COMPOSE_CMD ?= docker compose --env-file .env.test -f compose.yaml

include .env.test

.PHONY: all install lint format test

help:
	@echo "Makefile targets: Install all what you need to perform unit/integration tests."
	@echo "Make sure you installed following tools:"
	@echo "- git"
	@echo "- docker"
	@echo "- uv"
	@echo ""
	@echo "Dev Commands:"
	@echo " * lint: run linters (ruff & mypy)"
	@echo " * format: run formatters (ruff)"
# 	@echo " * test: run tests (pytest)"
	@echo " * all: run install, lint/format, test, docker build&run"
	@echo ""
	@echo "Docker operations:"
	@echo "* docker-build: build docker image from Dockerfile.dev file"
	@echo "* docker-run: run the docker container with default CMD"
	@echo "* docker: build and run the docker image/container"
	@echo "* docker-prune: WARNING! Remove all unused containers, networks, images (both dangling and unused), and optionally, volumes."
	@echo ""
	@echo "Docker Compose operations:"
	@echo "* services-up: start (Docker Compose) services defined in compose.yaml"
	@echo "* services-down: stop (Docker Compose) services defined in compose.yaml"
	@echo "* services-restart: stop and start (i.e restart) services defined in compose.yaml"
	@echo ""
	@echo "Requirement management:"
	@echo "* install: use uv and pyproject.toml to install all dependencies in virtualenv"
	@echo "* sync: sync the project's dependencies with the environment."
	@echo "* compile: Compile the requirements.txt file using the pyproject.toml."


confirm:
	@echo -n "Are you sure you want to continue? [y/N] " && read ans && [ $${ans:-N} = y ]

deps:

grpc:
	@chmod +x ./gen-rpc.sh
	@./gen-rpc.sh

install: deps
	chmod +x ./scripts/install.sh
	./scripts/install.sh

sync: deps
	uv sync --group dev

compile: deps
	uv pip compile pyproject.toml -o requirements.txt

lint: lint-checker
format: lint-formatter

lint-checker: deps
	chmod +x ./scripts/lint-checker.sh
	./scripts/lint-checker.sh

lint-formatter: deps
	chmod +x ./scripts/lint-formatter.sh
	./scripts/lint-formatter.sh

test:
	@uv run pytest

services-up:
	$(DOCKER_COMPOSE_CMD) up -d

services-down:
	$(DOCKER_COMPOSE_CMD) down -v --remove-orphans

services-restart: services-down services-up

# all: install lint test docker
all: install lint

clean:
	uv cache clean
	rm -rf .venv
	rm -rf .*_cache
	rm -rf htmlcov
	rm -rf wheels
	rm -rf junit-report.xml
	rm -rf .coverage
