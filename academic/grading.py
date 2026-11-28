"""Grading strategies - abstraction + polymorphism.

Each policy implements grade() and pass_mark(); the system calls them without
knowing which concrete policy is in use.
"""
from abc import ABC, abstractmethod


class GradingPolicy(ABC):
    name = "abstract"

    @abstractmethod
    def grade(self, percentage: float) -> str:
        """Return a letter grade for a percentage."""

    @abstractmethod
    def pass_mark(self) -> float:
        """Minimum percentage needed to pass."""

    def is_pass(self, percentage: float) -> bool:
        return percentage >= self.pass_mark()


class StandardGrading(GradingPolicy):
    name = "Standard"
    _BANDS = [(90, "O"), (80, "A+"), (70, "A"), (60, "B"), (50, "C"), (40, "D")]

    def grade(self, percentage: float) -> str:
        for limit, letter in self._BANDS:
            if percentage >= limit:
                return letter
        return "F"

    def pass_mark(self) -> float:
        return 40.0


class StrictGrading(GradingPolicy):
    """Used for postgraduate students: higher pass mark, tighter bands."""
    name = "Strict"
    _BANDS = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]

    def grade(self, percentage: float) -> str:
        for limit, letter in self._BANDS:
            if percentage >= limit:
                return letter
        return "F"

    def pass_mark(self) -> float:
        return 50.0
