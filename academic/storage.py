"""File handling: CSV persistence + plain-text report export.

Writes are atomic (temp file + os.replace) so a crash cannot corrupt data.
All I/O problems are converted to StorageError.
"""
import csv
import os
import tempfile
from abc import ABC, abstractmethod

from .exceptions import StorageError, AcademicError
from .models import Subject, make_student


class Storage(ABC):
    @abstractmethod
    def save(self, students: dict, subjects: dict) -> None: ...

    @abstractmethod
    def load(self) -> tuple: ...


class CsvStorage(Storage):
    FILES = {"students": ("roll_no", "name", "department", "level"),
             "subjects": ("code", "name", "max_marks"),
             "marks": ("roll_no", "subject", "marks"),
             "attendance": ("roll_no", "date", "status")}

    def __init__(self, directory="data"):
        self.directory = directory

    def _path(self, key):
        return os.path.join(self.directory, f"{key}.csv")

    # ---------------------------------------------------------------- write
    def _write_csv(self, key, rows):
        try:
            os.makedirs(self.directory, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=self.directory, suffix=".tmp")
            with os.fdopen(fd, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(self.FILES[key])
                w.writerows(rows)
            os.replace(tmp, self._path(key))
        except OSError as exc:
            raise StorageError(f"Cannot write {self._path(key)}: {exc}") from exc

    def save(self, students, subjects):
        self._write_csv("students", [(s.roll_no, s.name, s.department, s.level)
                                     for s in students.values()])
        self._write_csv("subjects", [(s.code, s.name, f"{s.max_marks:g}")
                                     for s in subjects.values()])
        self._write_csv("marks", [(s.roll_no, code, f"{m:g}")
                                  for s in students.values() for code, m in s.marks.items()])
        self._write_csv("attendance", [(s.roll_no, r.day.isoformat(), r.status)
                                       for s in students.values() for r in s.attendance])

    # ----------------------------------------------------------------- read
    def _read_csv(self, key):
        path = self._path(key)
        if not os.path.exists(path):
            return []                       # first run: nothing stored yet
        try:
            with open(path, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                if tuple(reader.fieldnames or ()) != self.FILES[key]:
                    raise StorageError(f"{path}: unexpected header {reader.fieldnames}")
                return list(reader)
        except (OSError, UnicodeDecodeError, csv.Error) as exc:
            raise StorageError(f"Cannot read {path}: {exc}") from exc

    def load(self):
        try:
            subjects = {}
            for r in self._read_csv("subjects"):
                subj = Subject(r["code"], r["name"], float(r["max_marks"]))
                subjects[subj.code] = subj
            students = {}
            for r in self._read_csv("students"):
                s = make_student(r["roll_no"], r["name"], r["department"], r["level"])
                students[s.roll_no] = s
            for r in self._read_csv("marks"):
                students[r["roll_no"]].set_marks(subjects[r["subject"]], r["marks"])
            for r in self._read_csv("attendance"):
                students[r["roll_no"]].mark_attendance(r["date"], r["status"])
        except StorageError:
            raise
        except (KeyError, ValueError, TypeError, AcademicError) as exc:
            raise StorageError(f"Corrupt data in '{self.directory}': {exc!r}") from exc
        return students, subjects

    # ---------------------------------------------------------- text export
    @staticmethod
    def export_text(path, text):
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
        except OSError as exc:
            raise StorageError(f"Cannot write {path}: {exc}") from exc
