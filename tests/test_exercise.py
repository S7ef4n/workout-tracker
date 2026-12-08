from dataclasses import FrozenInstanceError
from datetime import timedelta
from json import dumps, loads

import pytest
from hypothesis import given, settings
from hypothesis.strategies import (
    builds,
    floats,
    from_regex,
    integers,
    sampled_from,
    timedeltas,
)

from workout_tracker.exercise import Exercise, to_str
from workout_tracker.measurement import (
    Distance,
    DistanceUnit,
    Weight,
    WeightUnit,
)


def test_to_str() -> None:
    assert to_str(None) == ""
    assert to_str("some string") == "some string"
    assert to_str(23) == "23"


class TestExercise:
    def test_init(self) -> None:
        exercise = Exercise(
            name="back squat", reps=5, weight=Weight(value=100, unit="kg")
        )
        assert exercise.name == "Back Squat"

    def test_init_raises(self) -> None:
        with pytest.raises(
            ValueError, match="Reps, duration or distance needs to be set"
        ):
            _ = Exercise(
                name="back squat",
                height=Distance(value=10, unit=DistanceUnit.CM),
                weight=Weight(value=100, unit="kg"),
            )

    def test_init_recursive(self) -> None:
        exercise = Exercise(
            name="Clean & Jerk",
            reps=5,
            weight=Weight(value=50, unit="lb"),
            sub_exercises=[
                Exercise(name="Clean", reps=3),
                Exercise(name="Jerk", reps=1),
            ],
        )
        assert exercise.name == "3 Clean + 1 Jerk"

    def test_init_recursive_raises(self) -> None:
        with pytest.raises(ValueError, match="can only be set for the entire complex"):
            _ = Exercise(
                name=None,
                reps=3,
                weight=Weight(value=50, unit="lb"),
                sub_exercises=[
                    Exercise(
                        name="Snatch",
                        reps=3,
                        weight=Weight(value=10, unit="kg"),
                    ),
                    Exercise(
                        name="Box Jump",
                        reps=1,
                        height=Distance(value=24, unit="in"),
                    ),
                ],
            )

    def test_from_dict(self) -> None:
        ex_dict = {"name": "Box Jump", "reps": 20, "height": "24 in"}
        exercise = Exercise.from_dict(exercise_dict=ex_dict)
        assert exercise.name == "Box Jump"
        assert exercise.reps == 20
        assert exercise.height == Distance(value=24, unit=DistanceUnit.INCH)

        ex_dict = {"name": "Handstand Hold", "duration": "01:30"}
        exercise = Exercise.from_dict(exercise_dict=ex_dict)
        assert exercise.name == "Handstand Hold"
        assert exercise.duration == timedelta(seconds=90)

    def test_from_dict_requires_name_without_sub_exercises(self) -> None:
        with pytest.raises(TypeError, match="name must be a string"):
            Exercise.from_dict({"name": None, "reps": 1})

    @pytest.mark.parametrize(
        "exercise",
        [
            Exercise(name="Box Jump", reps=5, height=Distance(24, DistanceUnit.INCH)),
            Exercise(name="Clean", reps=5, weight=Weight(100, WeightUnit.KG)),
            Exercise(name="Row", reps=5, distance=Distance(500, DistanceUnit.M)),
            Exercise(name="Handstand Hold", duration=timedelta(seconds=30)),
        ],
    )
    def test_to_dict(self, exercise: Exercise) -> None:
        out_dict = exercise.to_dict()
        assert None not in out_dict.values()

    def test_to_dict_multiple(self) -> None:
        exercise = Exercise(
            name=None,
            reps=5,
            weight=Weight(value=50, unit="lb"),
            sub_exercises=[
                Exercise(name="Clean", reps=3),
                Exercise(name="Jerk", reps=1),
            ],
        )
        out_dict = exercise.to_dict()
        assert set(out_dict.keys()) == {
            "name",
            "reps",
            "weight",
            "sub_exercises",
        }
        assert out_dict["name"] == "3 Clean + 1 Jerk"
        assert out_dict["reps"] == 5
        assert out_dict["weight"] == {"value": 50, "unit": "lb"}
        clean_dict = {"name": "Clean", "reps": 3}
        jerk_dict = {"name": "Jerk", "reps": 1}
        assert clean_dict in out_dict["sub_exercises"]
        assert jerk_dict in out_dict["sub_exercises"]
        assert len(out_dict["sub_exercises"]) == 2

    def test_to_and_from_dict_multiple(self) -> None:
        exercise = Exercise(
            name=None,
            reps=5,
            weight=Weight(value=50, unit="lb"),
            sub_exercises=[
                Exercise(name="Clean", reps=3),
                Exercise(name="Jerk", reps=1),
            ],
        )
        out_dict = exercise.to_dict()
        re_read_exercise = Exercise.from_dict(exercise_dict=out_dict)
        assert exercise == re_read_exercise

    def test_reads_legacy_complex(self) -> None:
        exercise = Exercise.from_dict(
            {
                "name": "Old label",
                "duration": "01:30",
                "weight": "50 lb",
                "sub_exercises": [{"name": "clean", "reps": 3}],
            }
        )
        assert exercise == Exercise.complex(
            [Exercise("Clean", reps=3)],
            duration=timedelta(seconds=90),
            weight=Weight(50, "lb"),
        )

    def test_complex_copies_children_and_is_immutable(self) -> None:
        clean = Exercise("clean", reps=3)
        children = [clean]
        exercise = Exercise.complex(children, reps=2)
        children.append(Exercise("row", distance=Distance(50, "m")))
        name_field = "name"
        with pytest.raises(FrozenInstanceError):
            setattr(clean, name_field, "Jerk")
        assert exercise.sub_exercises == (clean,)
        assert exercise.name == "3 Clean"
        assert Exercise.from_dict(exercise.to_dict()) == exercise

    def test_rejects_empty_complex(self) -> None:
        with pytest.raises(ValueError, match="at least one sub-exercise"):
            Exercise.complex([], reps=1)

    def test_rejects_nested_complex(self) -> None:
        child = Exercise.complex([Exercise("clean", reps=3)], reps=1)
        with pytest.raises(ValueError, match="complexes cannot be nested"):
            Exercise.complex([child], reps=1)

    @pytest.mark.parametrize(
        "data",
        [
            {"name": "row", "reps": -1},
            {"name": "row", "reps": 1, "duration": "-1h"},
            {"name": "row", "reps": 1, "duration_us": -1},
            {"name": "row", "reps": 1, "distance": "-1 m"},
            {"name": "row", "reps": 1, "height": "-1 m"},
            {"name": "row", "distance": "0 m"},
            {"name": "row", "reps": 1, "duration": "nonsense"},
        ],
    )
    def test_rejects_invalid_values(self, data: dict[str, object]) -> None:
        with pytest.raises(
            ValueError, match=r"nonnegative|positive value|Invalid duration"
        ):
            Exercise.from_dict(data)

    def test_rejects_text_reps(self) -> None:
        with pytest.raises(TypeError, match="reps must be an integer"):
            Exercise.from_dict({"name": "squat", "reps": "five"})

    def test_round_trip_preserves_zeros_and_small_measurements(self) -> None:
        exercise = Exercise(
            "row",
            reps=0,
            duration=timedelta(),
            weight=Weight(-1e-7, "kg"),
            distance=Distance(1e-8, "m"),
            height=Distance(0, "cm"),
        )
        data = exercise.to_dict()
        assert data["duration_us"] == 0
        assert data["reps"] == 0
        assert data["height"] == {"value": 0, "unit": "cm"}
        assert Exercise.from_dict(loads(dumps(data))) == exercise

    def test_round_trip_preserves_long_duration_to_the_microsecond(self) -> None:
        exercise = Exercise("hold", duration=timedelta(days=400_000, microseconds=1))
        assert Exercise.from_dict(loads(dumps(exercise.to_dict()))) == exercise

    def test_rejects_conflicting_duration_fields(self) -> None:
        with pytest.raises(ValueError, match="either duration_us or duration"):
            Exercise.from_dict({"name": "hold", "duration_us": 0, "duration": "01:30"})

    @given(
        string=from_regex(r"([A-Za-z]+\s+)+"),
        reps=integers(min_value=1, max_value=1_000),
        duration=timedeltas(min_value=timedelta(), max_value=timedelta(days=7)),
        weight=builds(
            Weight,
            value=floats(min_value=-100, max_value=100),
            unit=sampled_from(WeightUnit),
        ),
        distance=builds(
            Distance,
            value=floats(min_value=0, max_value=1_000),
            unit=sampled_from(DistanceUnit),
        ),
        height=builds(
            Distance,
            value=floats(min_value=0, max_value=10),
            unit=sampled_from(DistanceUnit),
        ),
    )
    @settings(max_examples=50)
    def test_to_and_from_dict(
        self,
        string: str,
        reps: int,
        duration: timedelta,
        weight: Weight,
        distance: Distance,
        height: Distance,
    ) -> None:
        exercise = Exercise(
            name=string,
            reps=reps,
            weight=weight,
            duration=duration,
            distance=distance,
            height=height,
        )
        out_dict = exercise.to_dict()
        re_read_exercise = Exercise.from_dict(exercise_dict=out_dict)
        assert exercise == re_read_exercise

    @pytest.mark.parametrize(
        ("exercise", "string"),
        [
            (
                Exercise(
                    name="Box Jump",
                    reps=5,
                    height=Distance(24, DistanceUnit.INCH),
                ),
                "5 Box Jump 24 in",
            ),
            (
                Exercise(
                    name="Back Squat",
                    reps=5,
                    weight=Weight(100, WeightUnit.KG),
                ),
                "5 Back Squat 100 kg",
            ),
            (
                Exercise(name="Run", reps=5, distance=Distance(500, DistanceUnit.M)),
                "5 500 m Run",
            ),
            (
                Exercise(name="Handstand Hold", duration=timedelta(seconds=30)),
                "0:00:30 Handstand Hold",
            ),
        ],
    )
    def test_str(self, exercise: Exercise, string: str) -> None:
        assert str(exercise) == string
