"""Exercise definitions and serialization."""

from __future__ import annotations

import string
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from typing import Any, Self, cast, overload

import pytimeparse

from workout_tracker.measurement import Distance, Weight


def to_str(obj: object) -> str:
    """Convert an object to a string, using an empty string for falsey values.

    Args:
        obj (object): Object to convert.

    Returns:
        str: Resulting string.
    """
    return str(obj or "")


@dataclass
class Exercise:
    """Dataclass to store exercises."""

    name: str
    reps: int | None = None
    weight: Weight | None = None
    duration: timedelta | None = None
    distance: Distance | None = None
    height: Distance | None = None
    sub_exercises: list[Exercise] | None = None

    @overload
    def __init__(
        self,
        name: str,
        reps: int | None = None,
        weight: Weight | None = None,
        duration: timedelta | None = None,
        distance: Distance | None = None,
        height: Distance | None = None,
        sub_exercises: list[Exercise] | None = None,
    ) -> None: ...

    @overload
    def __init__(
        self,
        name: None,
        reps: int | None = None,
        weight: Weight | None = None,
        duration: timedelta | None = None,
        distance: Distance | None = None,
        height: Distance | None = None,
        *,
        sub_exercises: list[Exercise],
    ) -> None: ...

    @overload
    def __init__(
        self,
        name: None,
        reps: int | None,
        weight: Weight | None,
        duration: timedelta | None,
        distance: Distance | None,
        height: Distance | None,
        sub_exercises: list[Exercise],
        /,
    ) -> None: ...

    def __init__(
        self,
        name: str | None,
        reps: int | None = None,
        weight: Weight | None = None,
        duration: timedelta | None = None,
        distance: Distance | None = None,
        height: Distance | None = None,
        sub_exercises: list[Exercise] | None = None,
    ) -> None:
        """Initialize an exercise, deriving the name for a complex."""
        self.name = cast("str", name)  # Normalized by __post_init__.
        self.reps = reps
        self.weight = weight
        self.duration = duration
        self.distance = distance
        self.height = height
        self.sub_exercises = sub_exercises
        self.__post_init__()

    def __post_init__(self) -> None:
        """Validate the exercise and normalize its name.

        Raises:
            TypeError: If an exercise without sub-exercises has no name.
            ValueError: If no reps, duration, or distance are set, or a complex
                has a sub-exercise with its own weight, distance, height,
                duration, or sub-exercises.
        """
        if not any([self.reps, self.duration, self.distance]):
            raise ValueError("Reps, duration or distance needs to be set.")

        if self.sub_exercises is not None:
            self.name = " + ".join([str(ex) for ex in self.sub_exercises])
            cond = (
                any(ex.weight for ex in self.sub_exercises)
                | any(ex.distance for ex in self.sub_exercises)
                | any(ex.height for ex in self.sub_exercises)
                | any(ex.duration for ex in self.sub_exercises)
                | any(ex.sub_exercises for ex in self.sub_exercises)
            )
            if cond:
                raise ValueError(
                    "Weight, distance, height and duration can "
                    + "only be set for the entire complex."
                )
        else:
            if self.name is None:
                raise TypeError("name must be a string when sub_exercises is None")
            self.name = string.capwords(self.name.strip())

    @classmethod
    def from_dict(cls, exercise_dict: dict[str, Any]) -> Self:
        """Initializes an exercise instance from a given dictionary.

        Args:
            exercise_dict (dict[str, Any]): Dictionary describing the exercise.

        Returns:
            Self: Initialized Exercise instance.
        """
        default_exercise_dict: defaultdict[str, Any] = defaultdict(
            lambda: None, exercise_dict
        )
        if default_exercise_dict["weight"] is not None:
            default_exercise_dict["weight"] = Weight.from_str(
                default_exercise_dict["weight"]
            )
        if default_exercise_dict["duration"] is not None:
            seconds = pytimeparse.parse(default_exercise_dict["duration"])
            # Keep timedelta's TypeError when pytimeparse returns None.
            default_exercise_dict["duration"] = timedelta(
                seconds=cast("float", seconds)
            )
        if default_exercise_dict["distance"] is not None:
            default_exercise_dict["distance"] = Distance.from_str(
                default_exercise_dict["distance"]
            )
        if default_exercise_dict["height"] is not None:
            default_exercise_dict["height"] = Distance.from_str(
                default_exercise_dict["height"]
            )
        sub_exercises: list[Exercise] | None = None
        if default_exercise_dict["sub_exercises"] is not None:
            sub_exercises = [
                cls.from_dict(d) for d in default_exercise_dict["sub_exercises"]
            ]

        return cls(
            name=exercise_dict["name"],
            reps=default_exercise_dict["reps"],
            weight=default_exercise_dict["weight"],
            duration=default_exercise_dict["duration"],
            distance=default_exercise_dict["distance"],
            height=default_exercise_dict["height"],
            sub_exercises=sub_exercises,
        )

    def to_dict(self) -> dict[str, Any]:
        """Parse exercise description to a dictionary.

        Returns:
            dict[str, Any]: Dictionary containing the exercise description.
        """
        sub_dicts = None
        if self.sub_exercises is not None:
            sub_dicts = [sub_exercise.to_dict() for sub_exercise in self.sub_exercises]

        return_dict = {
            "name": self.name,
            "reps": self.reps,
            "weight": to_str(self.weight),
            "duration": to_str(self.duration),
            "distance": to_str(self.distance),
            "height": to_str(self.height),
            "sub_exercises": sub_dicts,
        }
        return {key: value for key, value in return_dict.items() if value}

    def __str__(self) -> str:
        """Represents exercise as string.

        Returns:
            str: Exercise as string.
        """
        return " ".join(
            filter(
                None,
                [
                    to_str(self.duration),
                    to_str(self.reps),
                    to_str(self.distance),
                    self.name,
                    to_str(self.weight),
                    to_str(self.height),
                ],
            )
        )
