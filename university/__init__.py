"""University student system: Python mapping of the class diagram."""
from .academics import Course, DegreeLevel, Faculty, Program, Section
from .people import ContactInfo, Lecturer, Person, Student
from .registration import LetterGrade, Registration, RegistrationError, RegistrationStatus

__all__ = [
    "ContactInfo", "Course", "DegreeLevel", "Faculty", "Lecturer", "LetterGrade",
    "Person", "Program", "Registration", "RegistrationError", "RegistrationStatus",
    "Section", "Student",
]
