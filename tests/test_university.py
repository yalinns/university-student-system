import unittest

from university import (Course, DegreeLevel, Faculty, Lecturer, LetterGrade, Person,
                        RegistrationError, RegistrationStatus, Section, Student)


def student(n=1):
    return Student(f"S-{n}", "Can", "Ozturk", "can@uni.edu", f"2026000{n}", 2026)


class UniversityTest(unittest.TestCase):
    def setUp(self):
        self.lecturer = Lecturer("L-1", "Selin", "Aydin", "s@uni.edu", "Dr.")
        self.c1 = Course("CS101", "Programming I", 6)
        self.c2 = Course("CS102", "Programming II", 6)
        self.c2.add_prerequisite(self.c1)
        self.s1 = Section(self.c1, "2026-Fall", 1)
        self.s2 = Section(self.c2, "2027-Spring", 30)
        for s in (self.s1, self.s2):
            s.assign_lecturer(self.lecturer)
        self.can = student()

    def test_person_is_abstract(self):
        with self.assertRaises(TypeError):
            Person("P-1", "A", "B", "a@uni.edu")

    def test_grade_boundaries(self):
        for score, grade in [(90, "A"), (89, "B"), (80, "B"), (70, "C"), (60, "D"), (59, "F")]:
            self.assertEqual(LetterGrade.from_score(score).name, grade)

    def test_duplicate_and_passed_course_blocked(self):
        r = self.can.register(self.s1)
        with self.assertRaises(RegistrationError):
            self.can.register(self.s1)
        self.lecturer.submit_mark(r, 90)
        with self.assertRaises(RegistrationError):
            self.can.register(Section(self.c1, "2027-Fall", 10))

    def test_failed_course_can_be_retaken(self):
        self.lecturer.submit_mark(self.can.register(self.s1), 40)
        self.can.register(Section(self.c1, "2027-Fall", 10))

    def test_prerequisite(self):
        with self.assertRaises(RegistrationError):
            self.can.register(self.s2)

    def test_capacity_and_withdraw(self):
        r = self.can.register(self.s1)
        with self.assertRaises(RegistrationError):
            student(2).register(self.s1)
        self.assertTrue(self.can.withdraw(self.s1))
        self.assertFalse(self.can.withdraw(self.s1))
        self.assertIs(r.status, RegistrationStatus.WITHDRAWN)
        student(2).register(self.s1)

    def test_credit_limit(self):
        for i in range(4):
            self.can.register(Section(Course(f"X{i}", "X", 6), "2026-Fall", 5))
        with self.assertRaises(RegistrationError):
            self.can.register(Section(Course("X9", "X", 1), "2026-Fall", 5))

    def test_marks(self):
        r = self.can.register(self.s1)
        with self.assertRaises(RegistrationError):
            Lecturer("L-2", "A", "B", "a@uni.edu", "Dr.").submit_mark(r, 70)
        with self.assertRaises(RegistrationError):
            self.lecturer.submit_mark(r, 101)

    def test_gpa_and_graduation(self):
        program = Faculty("Engineering").open_program("CE", DegreeLevel.BACHELOR, 12)
        program.add_course(self.c1)
        program.add_course(self.c2)
        self.can.join_program(program)
        self.assertEqual(self.can.gpa(), 0.0)
        self.lecturer.submit_mark(self.can.register(self.s1), 92)
        self.assertFalse(self.can.can_graduate())
        self.lecturer.submit_mark(self.can.register(self.s2), 84)
        self.assertEqual(self.can.gpa(), 3.5)
        self.assertTrue(self.can.can_graduate())
        self.assertEqual(program.students, [self.can])


if __name__ == "__main__":
    unittest.main()
