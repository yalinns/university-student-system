"""Person hierarchy: Person (abstract), Student, Lecturer, and ContactInfo."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, List, Optional

from .registration import Registration, RegistrationError, RegistrationStatus

if TYPE_CHECKING:
    from .academics import Course, Program, Section


@dataclass(frozen=True)
class ContactInfo:
    phone: str
    street: str
    city: str
    country: str

    def __str__(self) -> str:
        return f"{self.phone}, {self.street}, {self.city}, {self.country}"


class Person(ABC):
    def __init__(self, person_id: str, first_name: str, last_name: str, email: str) -> None:
        self._person_id = person_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self._contact: Optional[ContactInfo] = None

    @property
    def person_id(self) -> str:
        return self._person_id

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def contact(self) -> Optional[ContactInfo]:
        return self._contact

    def set_contact(self, phone: str, street: str, city: str, country: str) -> None:
        """Composition: the person creates its own ContactInfo."""
        self._contact = ContactInfo(phone, street, city, country)

    @abstractmethod
    def role(self) -> str:
        """Name of the person's role in the university."""


class Student(Person):
    MAX_CREDITS_PER_TERM = 24

    def __init__(self, person_id: str, first_name: str, last_name: str, email: str,
                 student_no: str, enrollment_year: int) -> None:
        super().__init__(person_id, first_name, last_name, email)
        self.student_no = student_no
        self.enrollment_year = enrollment_year
        self.program: Optional["Program"] = None
        self.advisor: Optional["Lecturer"] = None
        self._registrations: List[Registration] = []

    @property
    def registrations(self) -> List[Registration]:
        return list(self._registrations)

    def role(self) -> str:
        return "Student"

    def join_program(self, program: "Program") -> None:
        """Bidirectional association: updates both ends."""
        if self.program is program:
            return
        if self.program is not None:
            self.program._students.remove(self)
        self.program = program
        program._students.append(self)

    def assign_advisor(self, lecturer: "Lecturer") -> None:
        """Bidirectional association: updates both ends."""
        if self.advisor is lecturer:
            return
        if self.advisor is not None:
            self.advisor._advisees.remove(self)
        self.advisor = lecturer
        lecturer._advisees.append(self)

    def has_passed(self, course: "Course") -> bool:
        return any(r.section.course is course and r.is_passed for r in self._registrations)

    def register(self, section: "Section") -> Registration:
        """Register to a section if every business rule allows it."""
        course = section.course
        if self.has_passed(course):
            raise RegistrationError(f"{course.code} is already passed")
        if any(r.section is section and r.status is not RegistrationStatus.WITHDRAWN
               or r.section.course is course and r.status is RegistrationStatus.ACTIVE
               for r in self._registrations):
            raise RegistrationError(f"already registered to {course.code}")
        missing = [c.code for c in course.prerequisites if not self.has_passed(c)]
        if missing:
            raise RegistrationError(f"missing prerequisite(s): {', '.join(missing)}")
        if section.is_full:
            raise RegistrationError(f"{section} is full")
        term_credits = sum(r.section.course.credits for r in self._registrations
                           if r.section.term == section.term
                           and r.status is not RegistrationStatus.WITHDRAWN)
        if term_credits + course.credits > self.MAX_CREDITS_PER_TERM:
            raise RegistrationError(f"limit of {self.MAX_CREDITS_PER_TERM} credits per term exceeded")

        registration = Registration(self, section)
        self._registrations.append(registration)
        section._registrations.append(registration)
        return registration

    def withdraw(self, section: "Section") -> bool:
        """Withdraw from an active registration; False if there is none."""
        for r in self._registrations:
            if r.section is section and r.status is RegistrationStatus.ACTIVE:
                r.status = RegistrationStatus.WITHDRAWN
                return True
        return False

    def gpa(self) -> float:
        done = [r for r in self._registrations if r.status is RegistrationStatus.COMPLETED]
        credits = sum(r.section.course.credits for r in done)
        if credits == 0:
            return 0.0
        return sum(r.grade.value * r.section.course.credits for r in done) / credits

    def earned_credits(self) -> int:
        return sum(r.section.course.credits for r in self._registrations if r.is_passed)

    def can_graduate(self) -> bool:
        return (self.program is not None
                and self.earned_credits() >= self.program.required_credits
                and all(self.has_passed(c) for c in self.program.courses))

    def transcript(self) -> List[str]:
        return [str(r) for r in self._registrations]

    def __str__(self) -> str:
        return f"{self.student_no} {self.full_name}"


class Lecturer(Person):
    def __init__(self, person_id: str, first_name: str, last_name: str, email: str,
                 academic_title: str, office: str = "") -> None:
        super().__init__(person_id, first_name, last_name, email)
        self.academic_title = academic_title
        self.office = office
        self._sections: List["Section"] = []   # maintained by Section.assign_lecturer
        self._advisees: List[Student] = []     # maintained by Student.assign_advisor

    @property
    def sections(self) -> List["Section"]:
        return list(self._sections)

    @property
    def advisees(self) -> List[Student]:
        return list(self._advisees)

    def role(self) -> str:
        return "Lecturer"

    def submit_mark(self, registration: Registration, score: float) -> None:
        if registration.section.lecturer is not self:
            raise RegistrationError("only the section's lecturer can submit marks")
        registration.complete(score)

    def __str__(self) -> str:
        return f"{self.academic_title} {self.full_name}"
