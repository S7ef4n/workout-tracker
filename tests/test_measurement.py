from copy import deepcopy
from dataclasses import FrozenInstanceError, replace

import pytest

from workout_tracker.measurement import (
    Distance,
    DistanceUnit,
    Unit,
    UnknownUnitError,
    Weight,
    WeightUnit,
    get_value_and_unit,
)


@pytest.fixture
def unit_4_si() -> Unit:
    return Unit(name="test", in_si=4)


@pytest.fixture
def dist_2_ft() -> Distance:
    return Distance(2, unit=DistanceUnit.FT)


@pytest.fixture
def weight_2_pood() -> Weight:
    return Weight(2, unit=WeightUnit.POOD)


@pytest.mark.parametrize(
    ("text", "exp_value", "exp_str"),
    [
        ("150lb", 150, "lb"),
        ("2 pood", 2, "pood"),
        ("mile 1.6", 1.6, "mile"),
        ("ft3.2", 3.2, "ft"),
        (" -2.5 kg ", -2.5, "kg"),
        (".5 kg", 0.5, "kg"),
        ("+1e-07 kg", 1e-7, "kg"),
        ("kg-2.5E+2", -250, "kg"),
        ("\u0662\u0665 kg", 25, "kg"),
        ("kg-.\u0665e+\u0662", -50, "kg"),
    ],
)
def test_get_value_and_unit(text: str, exp_value: float, exp_str: str) -> None:
    value, unit = get_value_and_unit(string=text)
    assert value == exp_value
    assert unit == exp_str
    assert (unit in DistanceUnit) or (unit in WeightUnit)


@pytest.mark.parametrize("text", ["100 lb 2", "10 kg m", "5!!!kg", "5,kg"])
def test_get_value_and_unit_raises(text: str) -> None:
    with pytest.raises(ValueError, match="Input text needs to contain exactly one"):
        _, _ = get_value_and_unit(text)


def test_get_value_and_unit_unknown_unit() -> None:
    with pytest.raises(UnknownUnitError):
        _, _ = get_value_and_unit("200 NotAUnit")


def test_get_value_and_unit_rejects_overflow() -> None:
    with pytest.raises(ValueError, match="must be finite"):
        get_value_and_unit("1e999 kg")


@pytest.mark.parametrize(
    ("measurement", "expected_si"),
    [(Distance(3, "ft"), 0.9144), (Weight(3, "lb"), 1.36077711)],
)
def test_si_conversion_preserves_equality(
    measurement: Distance | Weight, expected_si: float
) -> None:
    assert measurement.si_value == expected_si
    assert measurement.unit.to_si(measurement.value) == expected_si
    converted = type(measurement)(measurement.si_value, measurement.si_unit)
    assert converted == measurement
    assert hash(converted) == hash(measurement)


@pytest.mark.parametrize("measurement", [Distance(3, "ft"), Weight(3, "lb")])
def test_replace_measurement_value(measurement: Distance | Weight) -> None:
    updated = replace(measurement, value=4)
    assert updated == type(measurement)(4, measurement.unit.name)
    assert updated.unit == measurement.unit
    assert measurement.value == 3


class TestUnit:
    def test_init(self) -> None:
        unit = Unit(name="kg", in_si=1)
        assert isinstance(unit, Unit)

    def test_to_si(self, unit_4_si: Unit) -> None:
        assert unit_4_si.to_si(1) == 4
        assert unit_4_si.to_si(1.3) == 5.2

    def test_from_si(self, unit_4_si: Unit) -> None:
        assert unit_4_si.from_si(1) == 0.25
        assert unit_4_si.from_si(4.4) == 1.1


class TestDistance:
    def test_init(self) -> None:
        dist = Distance(1.3, unit="m")
        assert dist.value == 1.3
        assert isinstance(dist.unit, Unit)

    def test_init_raises(self) -> None:
        with pytest.raises(UnknownUnitError):
            _ = Distance(1.3, unit="wrong")

    def test_rejects_value_that_overflows_in_si(self) -> None:
        with pytest.raises(ValueError, match="must be finite in SI units"):
            Distance(1e308, "km")

    def test_rejects_unit_with_incorrect_factor(self) -> None:
        with pytest.raises(ValueError, match="does not match registered unit"):
            Distance(1, Unit("ft", 1))

    def test_from_str(self) -> None:
        dist = Distance.from_str("2 mile")
        assert isinstance(dist, Distance)
        assert dist.si_unit == DistanceUnit.M
        assert dist.value == 2
        assert isinstance(dist.unit, Unit)
        assert dist.unit.name == DistanceUnit.MILE

    def test_str_(self, dist_2_ft: Distance) -> None:
        assert str(dist_2_ft) == "2 ft"

    def test_si_value(self, dist_2_ft: Distance) -> None:
        assert dist_2_ft.si_value == 0.6096

    def test_eq(self, dist_2_ft: Distance) -> None:
        assert dist_2_ft == deepcopy(dist_2_ft)
        assert dist_2_ft == Distance(value=0.6096, unit=DistanceUnit.M)
        assert dist_2_ft != Distance(value=2, unit=DistanceUnit.M)
        assert dist_2_ft != Distance(value=3, unit=DistanceUnit.FT)
        assert dist_2_ft != Weight(value=2, unit=WeightUnit.KG)

    def test_exact_unit_equivalence(self) -> None:
        feet = Distance(3, "ft")
        meters = Distance(0.9144, "m")
        assert feet == meters
        assert hash(feet) == hash(meters)
        assert feet != Distance(0.9144000000000001, "m")

    def test_rejects_measurement_strings_inside_structured_values(self) -> None:
        with pytest.raises(TypeError, match="Measurement value must be a number"):
            Distance.from_dict({"value": "3", "unit": "ft"})

    def test_measurement_is_immutable(self, dist_2_ft: Distance) -> None:
        value_field = "value"
        with pytest.raises(FrozenInstanceError):
            setattr(dist_2_ft, value_field, 3)


class TestWeight:
    def test_init(self) -> None:
        weight = Weight(1.8, unit="kg")
        assert weight.value == 1.8
        assert isinstance(weight.unit, Unit)

    def test_from_str(self) -> None:
        dist = Weight.from_str("3.5 lb")
        assert isinstance(dist, Weight)
        assert dist.si_unit == WeightUnit.KG
        assert dist.value == 3.5
        assert isinstance(dist.unit, Unit)
        assert dist.unit.name == WeightUnit.LB

    def test_init_raises(self) -> None:
        with pytest.raises(UnknownUnitError):
            _ = Weight(42, unit="wrong")

    @pytest.mark.parametrize("value", [float("inf"), float("-inf"), float("nan")])
    def test_rejects_nonfinite_values(self, value: float) -> None:
        with pytest.raises(ValueError, match="must be finite"):
            Weight(value, "kg")

    def test_str_(self, weight_2_pood: Weight) -> None:
        assert str(weight_2_pood) == "2 pood"

    def test_si_value(self, weight_2_pood: Weight) -> None:
        assert weight_2_pood.si_value == 32

    def test_eq(self, weight_2_pood: Weight) -> None:
        assert weight_2_pood == deepcopy(weight_2_pood)
        assert weight_2_pood == Weight(value=32, unit=WeightUnit.KG)
        assert weight_2_pood != Weight(value=2, unit=WeightUnit.KG)
        assert weight_2_pood != Weight(value=3, unit=WeightUnit.POOD)
        assert weight_2_pood != Distance(value=2, unit=DistanceUnit.FT)
