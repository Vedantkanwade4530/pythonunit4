"""Student Academic Management System (OOP version)."""
from .exceptions import (AcademicError, InvalidMarksError, InvalidAttendanceError,
                         RecordNotFoundError, DuplicateRecordError, StorageError)
from .models import (Person, Student, UndergraduateStudent, PostgraduateStudent,
                     Subject, Examination, AttendanceRecord, make_student)
from .grading import GradingPolicy, StandardGrading, StrictGrading
from .reports import Report, MarksReport, AttendanceReport
from .storage import Storage, CsvStorage
from .system import AcademicSystem

__all__ = [n for n in dir() if not n.startswith("_")]
