# Workout Tracker

Python models for exercises, AMRAP workouts, distances, and weights.

## Development

Use Python 3.14 and uv 0.13.1 or later. The `.python-version` file selects
the Python version and `uv.lock` records the resolved dependencies.

```sh
uv python install
make deps
make hooks
make check
```

`make check` runs the pre-commit checks, tests with branch coverage, and a
distribution build. GitHub Actions runs the same command.

| Task | Command |
| --- | --- |
| Apply Ruff fixes and formatting | `make format` |
| Check lint rules | `make lint` |
| Check types with ty | `make typecheck` |
| Run tests | `make test` |
| Build a wheel and source distribution | `make build` |
| Audit locked dependencies | `make audit` |

Use `uv add`, `uv add --dev`, or `uv remove` to change dependencies and
commit the updated `uv.lock` with `pyproject.toml`. The dependency audit
requires network access.
