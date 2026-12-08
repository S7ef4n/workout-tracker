# Workout Tracker

Python models for exercises, AMRAP workouts, distances, and weights.

## Exercise data

`Exercise.to_dict()` writes JSON-compatible data with measurements stored as numeric values and unit symbols and durations stored as integer microseconds.
`Exercise.from_dict()` also reads the earlier measurement and duration strings, such as `"50 lb"` and `"01:30"`.
An explicitly set zero is kept in stored data.

```json
{"name": "Row", "distance": {"value": 500, "unit": "m"}, "duration_us": 90000000}
```

Exercises require positive reps, duration, or distance.
Those fields and height cannot be negative.
Measurements support finite signed values, so a weight can represent assistance.
Conversion and equality use the same SI value, rounded once to a finite float.
Use `Exercise.complex([...], reps=...)` to build a nonempty complex with a name derived from its component exercises.

Exercise and AMRAP prescriptions are immutable.
They copy their component sequences, so editing the original list has no effect on the prescription.
An AMRAP needs at least one exercise, a positive duration and repeat count, and nonnegative rest when supplied.

## Development

Put each sentence on its own line in Markdown so diffs show changes sentence by sentence.

Use Python 3.14 and uv 0.13.1 or later.
The `.python-version` file selects the Python version and `uv.lock` records the resolved dependencies.

```sh
uv python install
make deps
make hooks
make check
```

`make check` runs the pre-commit checks, tests with branch coverage, and a distribution build.
GitHub Actions runs the same command.

| Task | Command |
| --- | --- |
| Apply Ruff fixes and formatting | `make format` |
| Check lint rules | `make lint` |
| Check types with ty | `make typecheck` |
| Run tests | `make test` |
| Build a wheel and source distribution | `make build` |
| Audit locked dependencies | `make audit` |

Use `uv add`, `uv add --dev`, or `uv remove` to change dependencies and commit the updated `uv.lock` with `pyproject.toml`.
The dependency audit requires network access.
