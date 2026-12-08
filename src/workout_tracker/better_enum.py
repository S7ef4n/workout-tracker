"""String enums with value-based membership checks."""

from enum import EnumMeta, StrEnum


class MetaEnum(EnumMeta):
    """MetaEnum class with contains method."""

    # Keep the existing keyword name for callers of this method.
    def __contains__(cls, item: object) -> bool:  # ty: ignore[lost-keyword-for-regular-parameter]
        """Checks whether enum contains given item.

        Args:
            item (object): Item to check.

        Returns:
            bool: True if item in enum and False otherwise.
        """
        try:
            cls(item)
        except ValueError:
            return False
        return True


class BetterStrEnum(StrEnum, metaclass=MetaEnum):
    """Better StrEnum class with contains method."""
