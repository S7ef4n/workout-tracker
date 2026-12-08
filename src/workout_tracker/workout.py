"""Workout formats and their shared base class."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import timedelta

from workout_tracker.exercise import Exercise


@dataclass(frozen=True)
class Workout:
    """Base type for workout prescriptions."""


@dataclass(frozen=True)
class Amrap(Workout):
    """A repeatable AMRAP workout with optional warm-up and finish."""

    duration: timedelta
    exercises: Sequence[Exercise]
    buy_in: Workout | None = None
    repeats: int = 1
    rest: timedelta | None = None
    buy_out: Workout | None = None

    def __post_init__(self) -> None:
        """Validate the workout and take ownership of its exercises."""
        if self.duration <= timedelta():
            raise ValueError("AMRAP duration must be positive.")
        if not isinstance(self.repeats, int) or isinstance(self.repeats, bool):
            raise TypeError("AMRAP repeats must be an integer.")
        if self.repeats < 1:
            raise ValueError("AMRAP repeats must be positive.")
        if self.rest is not None and self.rest < timedelta():
            raise ValueError("AMRAP rest must be nonnegative.")

        exercises = tuple(self.exercises)
        if not exercises:
            raise ValueError("An AMRAP needs at least one exercise.")
        if any(not isinstance(exercise, Exercise) for exercise in exercises):
            raise TypeError("AMRAP exercises must be Exercise objects.")
        object.__setattr__(self, "exercises", exercises)
