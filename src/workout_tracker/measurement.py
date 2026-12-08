"""Parsing and unit conversion for distance and weight measurements."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from collections.abc import Container, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from fractions import Fraction
from math import isfinite
from typing import ClassVar, Self, TypedDict

_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_UNIT = r"[^\W\d_]+"
_MEASUREMENT = re.compile(
    rf"\s*(?:(?P<value_first>{_NUMBER})\s*(?P<unit_last>{_UNIT})"
    rf"|(?P<unit_first>{_UNIT})\s*(?P<value_last>{_NUMBER}))\s*"
)


def get_value_and_unit(string: str) -> tuple[float, str]:
    """Parse a finite number and a unit in either order.

    Args:
        string (str): String from which to extract value and unit.

    Raises:
        ValueError: If the input is malformed or the number is not finite.
        UnknownUnitError: If the unit is unknown.

    Returns:
        tuple[float, str]: Value and unit.
    """
    match = _MEASUREMENT.fullmatch(string)
    if match is None:
        raise ValueError("Input text needs to contain exactly one number and one unit.")

    unit = match.expand(r"\g<unit_last>\g<unit_first>")
    if unit not in DistanceUnit and unit not in WeightUnit:
        raise UnknownUnitError(f"The input unit of {unit} is unknown.")

    value = float(match.expand(r"\g<value_first>\g<value_last>"))
    if not isfinite(value):
        raise ValueError("Measurement value must be finite.")
    return value, unit


class UnknownUnitError(Exception):
    """Error raised when unit is unknown."""


UNIT_CONVERSIONS = {
    "km": 1000,
    "m": 1,
    "cm": 0.01,
    "mile": 1609.344,
    "yard": 0.9144,
    "ft": 0.3048,
    "in": 0.0254,
    "kg": 1,
    "lb": 0.45359237,
    "pood": 16,
}


class DistanceUnit(StrEnum):
    """Class to store all valid distance units."""

    KM = "km"
    M = "m"
    CM = "cm"
    MILE = "mile"
    YARD = "yard"
    FT = "ft"
    INCH = "in"


class WeightUnit(StrEnum):
    """Class to store all valid weight units."""

    KG = "kg"
    LB = "lb"
    POOD = "pood"


class MeasurementData(TypedDict):
    """Stored measurement value and unit symbol."""

    value: float
    unit: str


@dataclass(frozen=True)
class Unit:
    """Handles a measurement unit."""

    name: str
    in_si: float

    def from_si(self, value: float) -> float:
        """Convert from SI units to this unit.

        Args:
            value (float): Value in SI units.

        Returns:
            float: Value in this unit.
        """
        return value / self.in_si

    def to_si(self, value: float) -> float:
        """Convert from this unit to SI units.

        Args:
            value (float): Value in this unit.

        Returns:
            float: Value in SI units.
        """
        # Multiply the decimal values exactly, then round once to a float.
        try:
            return float(Fraction(str(value)) * Fraction(str(self.in_si)))
        except OverflowError, ValueError:
            return value * self.in_si


@dataclass(frozen=True, eq=False, init=False)
class Measurement(ABC):
    """A finite measurement with a value and unit."""

    value: float
    unit: Unit
    _si_value: float = field(init=False, repr=False)
    si_unit: ClassVar[DistanceUnit | WeightUnit]

    @abstractmethod
    def __init__(
        self,
        value: float,
        unit: str | Unit,
        *,
        allowed_units: Container[str] = UNIT_CONVERSIONS,
    ) -> None:
        """Store a measurement with its registered unit and normalized SI value."""
        name = unit.name if isinstance(unit, Unit) else unit
        if name not in allowed_units:
            raise UnknownUnitError(f"The input unit of {name} is unknown.")
        registered_unit = Unit(name=str(name), in_si=UNIT_CONVERSIONS[name])
        if isinstance(unit, Unit) and unit != registered_unit:
            raise ValueError(
                f"Conversion factor does not match registered unit {name}."
            )
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("Measurement value must be a number.")
        if not isfinite(value):
            raise ValueError("Measurement value must be finite.")
        si_value = registered_unit.to_si(value)
        if not isfinite(si_value):
            raise ValueError("Measurement value must be finite in SI units.")

        object.__setattr__(self, "value", value)
        object.__setattr__(self, "unit", registered_unit)
        object.__setattr__(self, "_si_value", si_value)

    def __str__(self) -> str:
        """Represents measurement as string in given unit.

        Returns:
            str: Measurement and unit
        """
        return str(self.value) + " " + self.unit.name

    def __eq__(self, other: object) -> bool:
        """Compare measurements of the same class in SI units.

        Args:
            other (object): Object to compare self to.

        Returns:
            bool: Whether measurements are equal.
        """
        if not isinstance(other, self.__class__):
            return NotImplemented

        return self.si_unit == other.si_unit and self.si_value == other.si_value

    def __hash__(self) -> int:
        """Hash equivalent measurements consistently with equality."""
        return hash((self.si_unit, self.si_value))

    @property
    def si_value(self) -> float:
        """Return the floating-point conversion to SI units.

        Returns:
            float: Measurement value in SI units.
        """
        return self._si_value

    @classmethod
    def from_str(cls, string: str) -> Self:
        """Generates an instance of the values given in a string.

        Args:
            string (str): String consisting of a number and a word denoting
                the value and unit of the measurement.

        Returns:
            Self: Initialized self class
        """
        value, unit_str = get_value_and_unit(string=string)
        return cls(value=value, unit=unit_str)

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> Self:
        """Read a stored measurement and validate its value and unit."""
        value = data.get("value")
        unit = data.get("unit")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("Measurement value must be a number.")
        if not isinstance(unit, str):
            raise TypeError("Measurement unit must be a string.")
        return cls(value=value, unit=unit)

    def to_dict(self) -> MeasurementData:
        """Return the numeric value and its unit for storage."""
        return {"value": self.value, "unit": self.unit.name}


@dataclass(frozen=True, eq=False, init=False)
class Distance(Measurement):
    """Class to handle distance measurement together with its unit."""

    si_unit = DistanceUnit.M

    def __init__(self, value: float, unit: str | Unit) -> None:
        """Class to handle distance measurement together with its unit.

        Args:
            value (float): Value of the distance measurement.
            unit (str | Unit): Unit symbol or registered distance unit.

        Raises:
            UnknownUnitError: If given distance unit is unknown.
        """
        super().__init__(value=value, unit=unit, allowed_units=DistanceUnit)


@dataclass(frozen=True, eq=False, init=False)
class Weight(Measurement):
    """Class to handle weight measurement together with its unit."""

    si_unit = WeightUnit.KG

    def __init__(self, value: float, unit: str | Unit) -> None:
        """Class to handle weight measurement together with its unit.

        Args:
            value (float): Value of the weight measurement.
            unit (str | Unit): Unit symbol or registered weight unit.

        Raises:
            UnknownUnitError: Is raised if weight unit is not known.
        """
        super().__init__(value=value, unit=unit, allowed_units=WeightUnit)
