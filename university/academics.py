"""Faculty, Program, Course and Section."""
from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from .registration import RegistrationStatus

if TYPE_CHECKING:
    from .people import Lecturer, Student
    from .registration import Registration


class DegreeLevel(Enum):
    BACHELOR = "Bachelor"
    MASTER = "Master"
    DOCTORATE = "Doctorate"


class Faculty:
    def __init__(self, name: str) -> None:
        self.name = name
        self._programs: List[Program] = []

    @property
    def programs(self) -> List["Program"]:
        return list(self._programs)

    def open_program(self, name: str, level: DegreeLevel, required_credits: int) -> "Program":
        """Composition: the faculty creates and owns its programs."""
        program = Program(name, level, required_credits)
        self._programs.append(program)
        return program

    def __str__(self) -> str:
        return f"Faculty of {self.name}"


class Program:
    def __init__(self, name: str, level: DegreeLevel, required_credits: int) -> None:
        self.name = name
        self.level = level
        self.required_credits = required_credits
        self._courses: List[Course] = []
        self._students: List["Student"] = []  # maintained by Student.join_program

    @property
    def courses(self) -> List["Course"]:
        return list(self._courses)

    @property
    def students(self) -> List["Student"]:
        return list(self._students)

    def add_course(self, course: "Course") -> None:
        """Aggregation: the course exists independently of the program."""
        if course not in self._courses:
            self._courses.append(course)

    def __str__(self) -> str:
        return f"{self.name} ({self.level.value})"


class Course:
    def __init__(self, code: str, title: str, credits: int) -> None:
        self.code = code
        self.title = title
        self.credits = credits
        self._prerequisites: List[Course] = []
        self._sections: List[Section] = []

    @property
    def prerequisites(self) -> List["Course"]:
        return list(self._prerequisites)

    @property
    def sections(self) -> List["Section"]:
        return list(self._sections)

    def add_prerequisite(self, course: "Course") -> None:
        if course is self:
            raise ValueError("a course cannot be its own prerequisite")
        if course not in self._prerequisites:
            self._prerequisites.append(course)

    def __str__(self) -> str:
        return f"{self.code} {self.title}"


class Section:
    def __init__(self, course: Course, term: str, capacity: int) -> None:
        self.course = course
        self.term = term
        self.capacity = capacity
        self.lecturer: Optional["Lecturer"] = None
        self._registrations: List["Registration"] = []  # maintained by Student.register
        course._sections.append(self)

    @property
    def registrations(self) -> List["Registration"]:
        return list(self._registrations)

    @property
    def is_full(self) -> bool:
        taken = [r for r in self._registrations if r.status is not RegistrationStatus.WITHDRAWN]
        return len(taken) >= self.capacity

    def assign_lecturer(self, lecturer: "Lecturer") -> None:
        """Bidirectional association: updates both ends."""
        if self.lecturer is lecturer:
            return
        if self.lecturer is not None:
            self.lecturer._sections.remove(self)
        self.lecturer = lecturer
        lecturer._sections.append(self)

    def __str__(self) -> str:
        return f"{self.course} [{self.term}]"
