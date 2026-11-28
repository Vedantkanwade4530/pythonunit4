"""Domain classes: Person (abstract), Student and subclasses, Subject,
Examination, AttendanceRecord."""
from abc import ABC, abstractmethod
from datetime import date, datetime

from .exceptions import InvalidMarksError, InvalidAttendanceError, RecordNotFoundError
from .grading import GradingPolicy, StandardGrading, StrictGrading


class Person(ABC):
    """Abstract base class (abstraction). Name is encapsulated and validated."""

    def __init__(self, name: str):
        self.name = name

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        value = (value or "").strip()
        if not value:
            raise ValueError("Name cannot be empty")
        self.__name = value

    @abstractmethod
    def describe(self) -> str:
        """One-line description; each subclass answers differently."""


class Subject:
    def __init__(self, code: str, name: str, max_marks: float = 100):
        if max_marks <= 0:
            raise ValueError("max_marks must be positive")
        self.code = code.strip().upper()
        self.name = name.strip()
        self.max_marks = float(max_marks)

    def __repr__(self):
        return f"Subject({self.code}, {self.name}, max={self.max_marks:g})"


class Examination:
    """Validates a mark against a subject's maximum."""

    def __init__(self, title: str = "Final Exam", subject: Subject = None):
        self.title = title
        self.subject = subject

    @staticmethod
    def validate_marks(value, max_marks: float = 100) -> float:
        try:
            marks = float(value)
        except (TypeError, ValueError):
            raise InvalidMarksError(f"Marks must be a number, got {value!r}")
        if marks != marks:  # NaN check
            raise InvalidMarksError("Marks cannot be NaN")
        if not 0 <= marks <= max_marks:
            raise InvalidMarksError(f"Marks must be between 0 and {max_marks:g}, got {marks:g}")
        return marks


class AttendanceRecord:
    VALID = ("P", "A")

    def __init__(self, day, status: str):
        if isinstance(day, str):
            try:
                day = datetime.strptime(day, "%Y-%m-%d").date()
            except ValueError:
                raise InvalidAttendanceError(f"Date must be YYYY-MM-DD, got {day!r}")
        if not isinstance(day, date):
            raise InvalidAttendanceError("Invalid date")
        status = (status or "").strip().upper()
        if status not in self.VALID:
            raise InvalidAttendanceError(f"Status must be 'P' or 'A', got {status!r}")
        self.day = day
        self.status = status

    def __repr__(self):
        return f"{self.day.isoformat()}:{self.status}"


class Student(Person):
    level = "UG"

    def __init__(self, roll_no: str, name: str, department: str):
        super().__init__(name)
        roll_no = (roll_no or "").strip()
        if not roll_no:
            raise ValueError("Roll number cannot be empty")
        self.__roll_no = roll_no
        self.department = (department or "").strip() or "General"
        self.__marks = {}        # subject code -> marks
        self.__attendance = {}   # date -> AttendanceRecord

    # ---- encapsulated access -------------------------------------------
    @property
    def roll_no(self) -> str:
        return self.__roll_no

    @property
    def marks(self) -> dict:
        return dict(self.__marks)           # copy: callers cannot mutate state

    @property
    def attendance(self) -> list:
        return [self.__attendance[d] for d in sorted(self.__attendance)]

    # ---- behaviour ---------------------------------------------------------
    def set_marks(self, subject: Subject, value) -> None:
        self.__marks[subject.code] = Examination.validate_marks(value, subject.max_marks)

    def remove_marks(self, code: str) -> None:
        if code.upper() not in self.__marks:
            raise RecordNotFoundError(f"No marks for subject {code}")
        del self.__marks[code.upper()]

    def mark_attendance(self, day, status) -> AttendanceRecord:
        rec = AttendanceRecord(day, status)
        self.__attendance[rec.day] = rec    # re-marking a day overwrites it
        return rec

    def attendance_percentage(self) -> float:
        total = len(self.__attendance)
        if total == 0:
            return 0.0
        present = sum(1 for r in self.__attendance.values() if r.status == "P")
        return round(present * 100 / total, 2)

    def grading_policy(self) -> GradingPolicy:
        return StandardGrading()

    def describe(self) -> str:
        return f"{self.level} student {self.name} ({self.roll_no}), {self.department}"

    def __repr__(self):
        return f"{type(self).__name__}({self.roll_no!r}, {self.name!r}, {self.department!r})"


class UndergraduateStudent(Student):
    level = "UG"

    def grading_policy(self) -> GradingPolicy:
        return StandardGrading()


class PostgraduateStudent(Student):
    level = "PG"

    def grading_policy(self) -> GradingPolicy:
        return StrictGrading()


def make_student(roll_no, name, department, level="UG") -> Student:
    """Factory used by the system and by file loading."""
    classes = {"UG": UndergraduateStudent, "PG": PostgraduateStudent}
    try:
        cls = classes[level.strip().upper()]
    except KeyError:
        raise ValueError(f"Unknown level {level!r}; use UG or PG")
    return cls(roll_no, name, department)
