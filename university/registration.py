"""Registration (association class), its enumerations and the business-rule error."""
from __future__ import annotations

from datetime import date
from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .academics import Section
    from .people import Student


class RegistrationError(Exception):
    """Raised when a business rule blocks an operation."""


class LetterGrade(Enum):
    """Letter grades; the value is the grade point used in the GPA."""
    A = 4.0
    B = 3.0
    C = 2.0
    D = 1.0
    F = 0.0

    @classmethod
    def from_score(cls, score: float) -> "LetterGrade":
        if score >= 90:
            return cls.A
        if score >= 80:
            return cls.B
        if score >= 70:
            return cls.C
        if score >= 60:
            return cls.D
        return cls.F


class RegistrationStatus(Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    WITHDRAWN = "withdrawn"


class Registration:
    """Links one student to one section and stores the data of that link."""

    def __init__(self, student: "Student", section: "Section") -> None:
        self.student = student
        self.section = section
        self.registered_on = date.today()
        self.status = RegistrationStatus.ACTIVE
        self._score: Optional[float] = None

    @property
    def score(self) -> Optional[float]:
        return self._score

    @property
    def grade(self) -> Optional[LetterGrade]:
        return None if self._score is None else LetterGrade.from_score(self._score)

    @property
    def is_passed(self) -> bool:
        return (self.status is RegistrationStatus.COMPLETED
                and self.grade is not LetterGrade.F)

    def complete(self, score: float) -> None:
        """Store the mark. Called by Lecturer.submit_mark, which checks permission."""
        if self.status is RegistrationStatus.WITHDRAWN:
            raise RegistrationError("cannot mark a withdrawn registration")
        if not 0 <= score <= 100:
            raise RegistrationError("score must be between 0 and 100")
        self._score = score
        self.status = RegistrationStatus.COMPLETED

    def __str__(self) -> str:
        grade = self.grade.name if self.grade else "-"
        return f"{self.section} | {self.status.value} | grade: {grade}"
