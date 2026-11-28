"""AcademicSystem - the facade that ties students, subjects, marks, attendance
and storage together."""
from .exceptions import RecordNotFoundError, DuplicateRecordError
from .models import Subject, make_student
from .reports import MarksReport, AttendanceReport
from .storage import CsvStorage, Storage


class AcademicSystem:
    def __init__(self, storage: Storage = None, autoload: bool = True):
        self.storage = storage or CsvStorage("data")
        self._students = {}
        self._subjects = {}
        if autoload:
            self.load()

    # ------------------------------------------------------- persistence
    def load(self):
        self._students, self._subjects = self.storage.load()

    def save(self):
        self.storage.save(self._students, self._subjects)

    # ---------------------------------------------------------- subjects
    def add_subject(self, code, name, max_marks=100) -> Subject:
        subj = Subject(code, name, max_marks)
        if subj.code in self._subjects:
            raise DuplicateRecordError(f"Subject {subj.code} already exists")
        self._subjects[subj.code] = subj
        return subj

    def get_subject(self, code) -> Subject:
        try:
            return self._subjects[code.strip().upper()]
        except KeyError:
            raise RecordNotFoundError(f"Subject {code} not found")

    def list_subjects(self):
        return sorted(self._subjects.values(), key=lambda s: s.code)

    # ---------------------------------------------------------- students
    def add_student(self, roll_no, name, department, level="UG"):
        student = make_student(roll_no, name, department, level)
        if student.roll_no in self._students:
            raise DuplicateRecordError(f"Roll number {student.roll_no} already exists")
        self._students[student.roll_no] = student
        return student

    def search_student(self, roll_no):
        try:
            return self._students[str(roll_no).strip()]
        except KeyError:
            raise RecordNotFoundError(f"Student {roll_no} not found")

    def search_by_name(self, text):
        text = text.strip().lower()
        return [s for s in self._students.values() if text and text in s.name.lower()]

    def update_student(self, roll_no, name=None, department=None):
        s = self.search_student(roll_no)
        if name is not None:
            s.name = name                     # setter validates
        if department is not None and department.strip():
            s.department = department.strip()
        return s

    def delete_student(self, roll_no):
        s = self.search_student(roll_no)
        del self._students[s.roll_no]

    def list_students(self):
        return sorted(self._students.values(), key=lambda s: s.roll_no)

    # ------------------------------------------------------------- marks
    def enter_marks(self, roll_no, subject_code, marks):
        student = self.search_student(roll_no)
        student.set_marks(self.get_subject(subject_code), marks)

    def calculate_average(self, roll_no) -> float:
        """Average of the student's subject percentages (0.0 if no marks)."""
        student = self.search_student(roll_no)
        marks = student.marks
        if not marks:
            return 0.0
        pcts = [m * 100 / self._subjects[c].max_marks for c, m in marks.items()]
        return round(sum(pcts) / len(pcts), 2)

    def generate_grade(self, roll_no) -> str:
        student = self.search_student(roll_no)
        if not student.marks:
            raise RecordNotFoundError(f"No marks recorded for {roll_no}")
        return student.grading_policy().grade(self.calculate_average(roll_no))

    # -------------------------------------------------------- attendance
    def record_attendance(self, roll_no, day, status):
        return self.search_student(roll_no).mark_attendance(day, status)

    def attendance_report(self, roll_no) -> str:
        return AttendanceReport().generate(self.search_student(roll_no), self._subjects)

    # ----------------------------------------------------------- reports
    def display_report(self, roll_no) -> str:
        s = self.search_student(roll_no)
        return (MarksReport().generate(s, self._subjects) + "\n\n" +
                AttendanceReport().generate(s, self._subjects))

    def export_report(self, roll_no, path):
        self.storage.export_text(path, self.display_report(roll_no))
