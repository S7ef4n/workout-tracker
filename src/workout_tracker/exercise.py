"""Exercise definitions and serialization."""

from __future__ import annotations

import string
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import timedelta
from typing import Required, Self, TypedDict, overload

import pytimeparse

from workout_tracker.measurement import Distance, Measurement, MeasurementData, Weight


class ExerciseData(TypedDict, total=False):
    """Stored exercise data with numeric durations and structured measurements."""

    name: Required[str]
    reps: int
    weight: MeasurementData
    duration_us: int
    distance: MeasurementData
    height: MeasurementData
    sub_exercises: list[ExerciseData]


def _read_measurement[M: Measurement](
    value: object, measurement_type: type[M]
) -> M | None:
    if value is None:
        return None
    if isinstance(value, str):
        return measurement_type.from_str(value)
    if isinstance(value, Mapping):
        return measurement_type.from_dict(value)
    raise TypeError("Expected a measurement object or a measurement string.")


def _read_duration(data: Mapping[str, object]) -> timedelta | None:
    microseconds = data.get("duration_us")
    text = data.get("duration")
    if microseconds is not None:
        if text is not None:
            raise ValueError("Provide either duration_us or duration.")
        if not isinstance(microseconds, int) or isinstance(microseconds, bool):
            raise TypeError("duration_us must be an integer.")
        return timedelta(microseconds=microseconds)
    if text is None:
        return None
    if not isinstance(text, str):
        raise TypeError("duration must be a string.")
    seconds = pytimeparse.parse(text)
    if seconds is None:
        raise ValueError(f"Invalid duration: {text!r}.")
    return timedelta(seconds=seconds)


def to_str(obj: object) -> str:
    """Convert an object to a string, using an empty string for falsey values.

    Args:
        obj (object): Object to convert.

    Returns:
        str: Resulting string.
    """
    return str(obj or "")


@dataclass(frozen=True)
class Exercise:
    """An exercise prescription or a complex of exercise prescriptions."""

    name: str
    reps: int | None = None
    weight: Weight | None = None
    duration: timedelta | None = None
    distance: Distance | None = None
    height: Distance | None = None
    sub_exercises: tuple[Exercise, ...] | None = None

    @overload
    def __init__(
        self,
        name: str,
        reps: int | None = None,
        weight: Weight | None = None,
        duration: timedelta | None = None,
        distance: Distance | None = None,
        height: Distance | None = None,
        sub_exercises: Sequence[Exercise] | None = None,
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
        sub_exercises: Sequence[Exercise],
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
        sub_exercises: Sequence[Exercise],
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
        sub_exercises: Sequence[Exercise] | None = None,
    ) -> None:
        """Initialize an exercise, deriving the name for a complex."""
        children = None if sub_exercises is None else tuple(sub_exercises)
        if children is not None:
            if not children:
                raise ValueError("A complex needs at least one sub-exercise.")
            if any(
                field is not None
                for child in children
                for field in (
                    child.weight,
                    child.distance,
                    child.height,
                    child.duration,
                    child.sub_exercises,
                )
            ):
                raise ValueError(
                    "Weight, distance, height and duration can only be set for the "
                    "entire complex, and complexes cannot be nested."
                )
            name = " + ".join(str(child) for child in children)
        elif not isinstance(name, str):
            raise TypeError("name must be a string when sub_exercises is None")
        else:
            name = string.capwords(name.strip())

        object.__setattr__(self, "name", name)
        object.__setattr__(self, "reps", reps)
        object.__setattr__(self, "weight", weight)
        object.__setattr__(self, "duration", duration)
        object.__setattr__(self, "distance", distance)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "sub_exercises", children)
        self.__post_init__()

    def __post_init__(self) -> None:
        """Validate the prescription's counts, duration, and dimensions."""
        if self.reps is not None and (
            not isinstance(self.reps, int) or isinstance(self.reps, bool)
        ):
            raise TypeError("reps must be an integer.")
        for field, value, expected in (
            ("weight", self.weight, Weight),
            ("duration", self.duration, timedelta),
            ("distance", self.distance, Distance),
            ("height", self.height, Distance),
        ):
            if value is not None and not isinstance(value, expected):
                raise TypeError(f"{field} must be a {expected.__name__}.")
        reps = 0 if self.reps is None else self.reps
        duration = timedelta() if self.duration is None else self.duration
        distance = 0 if self.distance is None else self.distance.value
        if reps < 0 or duration < timedelta() or distance < 0:
            raise ValueError("Reps, duration and distance must be nonnegative.")
        if self.height is not None and self.height.value < 0:
            raise ValueError("Height must be nonnegative.")
        if not (reps or duration or distance):
            raise ValueError(
                "Reps, duration or distance needs to be set to a positive value."
            )

    @classmethod
    def complex(
        cls,
        sub_exercises: Sequence[Exercise],
        *,
        reps: int | None = None,
        weight: Weight | None = None,
        duration: timedelta | None = None,
        distance: Distance | None = None,
        height: Distance | None = None,
    ) -> Self:
        """Build a complex with a name derived from its component exercises."""
        return cls(
            name=None,
            reps=reps,
            weight=weight,
            duration=duration,
            distance=distance,
            height=height,
            sub_exercises=sub_exercises,
        )

    @classmethod
    def from_dict(cls, exercise_dict: Mapping[str, object]) -> Self:
        """Read stored exercise data, including legacy text fields."""
        if not isinstance(exercise_dict, Mapping):
            raise TypeError("Expected an exercise object.")
        reps = exercise_dict.get("reps")
        if reps is not None and (not isinstance(reps, int) or isinstance(reps, bool)):
            raise TypeError("reps must be an integer.")
        raw_children = exercise_dict.get("sub_exercises")
        children: list[Exercise] | None = None
        if raw_children is not None:
            if not isinstance(raw_children, Sequence) or isinstance(
                raw_children, (str, bytes)
            ):
                raise TypeError("sub_exercises must be a sequence of exercise objects.")
            children = [cls.from_dict(child) for child in raw_children]
        # A complex always gets its name from its children, even in legacy data.
        name = exercise_dict.get("name") if children is None else ""
        if not isinstance(name, str):
            raise TypeError("name must be a string when sub_exercises is None")
        return cls(
            name=name,
            reps=reps,
            weight=_read_measurement(exercise_dict.get("weight"), Weight),
            duration=_read_duration(exercise_dict),
            distance=_read_measurement(exercise_dict.get("distance"), Distance),
            height=_read_measurement(exercise_dict.get("height"), Distance),
            sub_exercises=children,
        )

    def to_dict(self) -> ExerciseData:
        """Return JSON-compatible data, preserving all explicitly set fields."""
        data: ExerciseData = {"name": self.name}
        if self.reps is not None:
            data["reps"] = self.reps
        if self.weight is not None:
            data["weight"] = self.weight.to_dict()
        if self.duration is not None:
            data["duration_us"] = self.duration // timedelta(microseconds=1)
        if self.distance is not None:
            data["distance"] = self.distance.to_dict()
        if self.height is not None:
            data["height"] = self.height.to_dict()
        if self.sub_exercises is not None:
            data["sub_exercises"] = [child.to_dict() for child in self.sub_exercises]
        return data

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
