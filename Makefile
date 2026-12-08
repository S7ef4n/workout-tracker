.DEFAULT_GOAL := help
UV ?= uv
export UV

.PHONY: help deps hooks format lint typecheck test pre_commit build check audit package_name package_folder package_version

help:
	@printf '%s\n' \
	  'make deps       Install the locked development environment' \
	  'make hooks      Install commit and push hooks' \
	  'make format     Apply Ruff fixes and formatting' \
	  'make lint       Check Python lint rules' \
	  'make typecheck  Check types with ty' \
	  'make test       Run tests with branch coverage' \
	  'make pre_commit Run all hooks on all tracked files' \
	  'make build      Build a wheel and source distribution' \
	  'make check      Run the same quality checks as CI' \
	  'make audit      Audit locked dependencies (network required)'

deps:
	"$$UV" sync --locked

hooks:
	"$$UV" run --locked pre-commit install

format:
	"$$UV" run --locked ruff check --fix .
	"$$UV" run --locked ruff format .

lint:
	"$$UV" run --locked ruff check .

typecheck:
	"$$UV" run --locked ty check --error-on-warning

test:
	"$$UV" run --locked pytest tests

pre_commit:
	"$$UV" run --locked pre-commit run --all-files --show-diff-on-failure

build:
	"$$UV" build --no-sources

check: pre_commit test build

audit:
	"$$UV" export --quiet --locked --all-groups --no-emit-project --output-file .audit-requirements.txt
	"$$UV" run --locked pip-audit --strict --require-hashes --disable-pip -r .audit-requirements.txt

package_name:
	@"$$UV" run --no-project python -c \
	  'from pathlib import Path; import tomllib; print(tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]["name"])'

package_folder:
	@"$$UV" version | cut -d ' ' -f 1 | tr '-' '_'

package_version:
	@"$$UV" version --short
