"""REST API for the Student class. Also serves the GUI at http://127.0.0.1:5000/

Data is kept in memory, so it resets every time the program restarts.
"""
from itertools import count

from flask import Flask, jsonify, request

from university import Student

TEXT_FIELDS = ("first_name", "last_name", "email")


def validate(data, creating):
    """Return (clean_data, errors) for a request body."""
    if not isinstance(data, dict):
        return {}, ["a JSON object is required"]
    clean, errors = {}, []
    for field in TEXT_FIELDS + (("student_no",) if creating else ()):
        value = data.get(field)
        if isinstance(value, str) and value.strip():
            clean[field] = value.strip()
        else:
            errors.append(f"{field} is required and must be text")
    if "email" in clean and "@" not in clean["email"]:
        errors.append("email is not valid")
    if "student_no" in clean and not (clean["student_no"].isascii() and clean["student_no"].isdigit()):
        errors.append("student_no must contain only digits")
    year = data.get("enrollment_year")
    if type(year) is int and 1900 <= year <= 2100:
        clean["enrollment_year"] = year
    else:
        errors.append("enrollment_year must be a whole number between 1900 and 2100")
    return clean, errors


def to_dict(student):
    """Convert a Student object to data that can be sent as JSON."""
    return {
        "student_no": student.student_no,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.email,
        "enrollment_year": student.enrollment_year,
        "role": student.role(),
        "gpa": round(student.gpa(), 2),
        "earned_credits": student.earned_credits(),
    }


def create_app():
    app = Flask(__name__)
    students = {}          # student_no -> Student
    next_id = count(1)

    def add(data):
        student = Student(f"S-{next(next_id)}", data["first_name"], data["last_name"],
                          data["email"], data["student_no"], data["enrollment_year"])
        students[student.student_no] = student
        return student

    def not_found():
        return jsonify(errors=["student not found"]), 404

    # Two sample students so the list is not empty at start.
    add({"student_no": "20260001", "first_name": "Can", "last_name": "Ozturk",
         "email": "can@uni.edu", "enrollment_year": 2026})
    add({"student_no": "20260002", "first_name": "Deniz", "last_name": "Er",
         "email": "deniz@uni.edu", "enrollment_year": 2026})

    @app.get("/")
    def gui():
        return app.send_static_file("index.html")

    @app.get("/students")
    def list_students():
        return jsonify([to_dict(s) for s in students.values()])

    @app.get("/students/<student_no>")
    def get_student(student_no):
        student = students.get(student_no)
        return jsonify(to_dict(student)) if student else not_found()

    @app.post("/students")
    def create_student():
        data, errors = validate(request.get_json(silent=True), creating=True)
        if errors:
            return jsonify(errors=errors), 400
        if data["student_no"] in students:
            return jsonify(errors=["student_no already exists"]), 409
        return jsonify(to_dict(add(data))), 201

    @app.put("/students/<student_no>")
    def update_student(student_no):
        student = students.get(student_no)
        if student is None:
            return not_found()
        data, errors = validate(request.get_json(silent=True), creating=False)
        if errors:
            return jsonify(errors=errors), 400
        for field, value in data.items():
            setattr(student, field, value)
        return jsonify(to_dict(student))

    @app.delete("/students/<student_no>")
    def delete_student(student_no):
        if students.pop(student_no, None) is None:
            return not_found()
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
