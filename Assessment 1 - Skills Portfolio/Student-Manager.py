import os
import tkinter as tk
from tkinter import ttk, messagebox

DARK = "#0C2C47"
MID = "#2D5652"
LIGHT = "#97D3CD"
SOFT = "#D3E3DC"
PALE = "#E4F2EA"
BG = "#EFEAE6"
YELLOW = "#E2A54D"
SIDE_HOVER = "#17405F"
WHITE = "#FFFFFF"
INK = "#10283B"
MUTED = "#6B7F86"
DANGER = "#B3261E"
OK = "#1E7B45"

FONT = "Segoe UI"
SERIF = "Georgia"
MAX_COURSE, MAX_EXAM = 20, 100
MAX_TOTAL = 3 * MAX_COURSE + MAX_EXAM


class Student:
    def __init__(self, code, name, c1, c2, c3, exam):
        self.code, self.name = int(code), name.strip()
        self.c1, self.c2, self.c3, self.exam = int(c1), int(c2), int(c3), int(exam)

    @property
    def coursework(self):
        return self.c1 + self.c2 + self.c3

    @property
    def total(self):
        return self.coursework + self.exam

    @property
    def percentage(self):
        return self.total / MAX_TOTAL * 100

    @property
    def grade(self):
        p = self.percentage
        if p >= 70:
            return "A"
        if p >= 60:
            return "B"
        if p >= 50:
            return "C"
        if p >= 40:
            return "D"
        return "F"

    def to_line(self):
        return f"{self.code},{self.name},{self.c1},{self.c2},{self.c3},{self.exam}"


def find_data_file():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "studentMarks.txt"),
              os.path.join(here, "resources", "studentMarks.txt"),
              os.path.join(os.getcwd(), "studentMarks.txt"),
              os.path.join(os.getcwd(), "resources", "studentMarks.txt")):
        if os.path.exists(p):
            return p
    return os.path.join(here, "studentMarks.txt")


def load_students(path):
    students = []
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    for ln in lines[1:]:  # first line is the count
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) != 6:
            continue
        try:
            students.append(Student(*parts))
        except ValueError:
            continue
    return students


def save_students(path, students):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            f.write(s.to_line() + "\n")


def validate_form(v, students, ignore_code=None):
    """Return (Student, None) or (None, error message)."""
    name = v["name"].strip()
    if not name:
        return None, "Please enter the student's name."
    if "," in name:
        return None, "The name cannot contain a comma."
    try:
        code = int(v["code"])
    except ValueError:
        return None, "Student number must be a whole number."
    if not 1000 <= code <= 9999:
        return None, "Student number must be between 1000 and 9999."
    if any(s.code == code and s.code != ignore_code for s in students):
        return None, f"Student number {code} already exists."
    marks = []
    for key, label, hi in (("c1", "Course mark 1", MAX_COURSE), ("c2", "Course mark 2", MAX_COURSE),
                           ("c3", "Course mark 3", MAX_COURSE), ("exam", "Exam mark", MAX_EXAM)):
        try:
            m = int(v[key])
        except ValueError:
            return None, f"{label} must be a whole number."
        if not 0 <= m <= hi:
            return None, f"{label} must be between 0 and {hi}."
        marks.append(m)
    return Student(code, name, *marks), None