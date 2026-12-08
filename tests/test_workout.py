from dataclasses import FrozenInstanceError, dataclass
from datetime import timedelta

import pytest

from workout_tracker.exercise import Exercise
from workout_tracker.workout import Amrap, Workout


def test_amrap_copies_exercises_and_is_immutable() -> None:
    squat = Exercise("squat", reps=5)
    exercises = [squat]
    duration = timedelta(minutes=5)
    amrap = Amrap(duration, exercises, repeats=2, rest=timedelta())
    exercises.clear()
    assert amrap.exercises == (squat,)
    assert amrap.duration == duration
    assert amrap.repeats == 2
    assert amrap.rest == timedelta()
    repeats_field = "repeats"
    with pytest.raises(FrozenInstanceError):
        setattr(amrap, repeats_field, 3)


def test_workout_can_have_mutable_dataclass_subclasses() -> None:
    @dataclass
    class Emom(Workout):
        intervals: int

    emom = Emom(intervals=5)
    emom.intervals = 6
    assert emom.intervals == 6


@pytest.mark.parametrize(
    ("duration", "repeats", "rest", "message"),
    [
        (timedelta(), 1, None, "duration must be positive"),
        (timedelta(seconds=-1), 1, None, "duration must be positive"),
        (timedelta(minutes=5), 0, None, "repeats must be positive"),
        (timedelta(minutes=5), 1, timedelta(seconds=-1), "rest must be nonnegative"),
    ],
)
def test_amrap_requires_valid_timing(
    duration: timedelta, repeats: int, rest: timedelta | None, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        Amrap(duration, [Exercise("squat", reps=5)], repeats=repeats, rest=rest)


def test_amrap_requires_exercises() -> None:
    with pytest.raises(ValueError, match="at least one exercise"):
        Amrap(timedelta(minutes=5), [])


def test_amrap_repeats_rejects_boolean() -> None:
    with pytest.raises(TypeError, match="repeats must be an integer"):
        Amrap(timedelta(minutes=5), [Exercise("squat", reps=5)], repeats=True)
