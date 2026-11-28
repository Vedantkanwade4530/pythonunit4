"""Functional + exception tests.  Run:  python -m unittest discover -v"""
import os
import tempfile
import unittest

from academic import (AcademicSystem, CsvStorage, InvalidMarksError, InvalidAttendanceError,
                      RecordNotFoundError, DuplicateRecordError, StorageError, AcademicError,
                      Person, Student, UndergraduateStudent, PostgraduateStudent,
                      StandardGrading, StrictGrading, GradingPolicy)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.sys = AcademicSystem(CsvStorage(self.dir))
        self.sys.add_subject("MA101", "Mathematics")
        self.sys.add_subject("PH101", "Physics", 50)
        self.sys.add_student("S1", "Asha Patil", "CS")
        self.sys.add_student("S2", "Ravi Kumar", "IT", "PG")

    def tearDown(self):
        self.tmp.cleanup()


class FunctionalTests(Base):
    def test_FT01_add_and_search(self):
        self.assertEqual(self.sys.search_student("S1").name, "Asha Patil")

    def test_FT02_search_by_name_partial(self):
        self.assertEqual([s.roll_no for s in self.sys.search_by_name("kumar")], ["S2"])

    def test_FT03_update(self):
        self.sys.update_student("S1", name="Asha P", department="AI")
        s = self.sys.search_student("S1")
        self.assertEqual((s.name, s.department), ("Asha P", "AI"))

    def test_FT04_delete(self):
        self.sys.delete_student("S1")
        with self.assertRaises(RecordNotFoundError):
            self.sys.search_student("S1")

    def test_FT05_average_uses_percentages(self):
        self.sys.enter_marks("S1", "MA101", 80)      # 80%
        self.sys.enter_marks("S1", "PH101", 40)      # 40/50 = 80%
        self.assertEqual(self.sys.calculate_average("S1"), 80.0)

    def test_FT06_grade_ug(self):
        self.sys.enter_marks("S1", "MA101", 85)
        self.assertEqual(self.sys.generate_grade("S1"), "A+")

    def test_FT07_grade_boundaries(self):
        g = StandardGrading()
        cases = {100: "O", 90: "O", 89.99: "A+", 80: "A+", 70: "A", 60: "B", 50: "C", 40: "D", 39.99: "F"}
        for pct, letter in cases.items():
            self.assertEqual(g.grade(pct), letter, pct)

    def test_FT08_polymorphic_grading(self):
        self.sys.enter_marks("S1", "MA101", 45)
        self.sys.enter_marks("S2", "MA101", 45)
        self.assertEqual(self.sys.generate_grade("S1"), "D")   # UG pass mark 40
        self.assertEqual(self.sys.generate_grade("S2"), "F")   # PG pass mark 50

    def test_FT09_attendance_percentage(self):
        for d, st in [("2026-11-01", "P"), ("2026-11-02", "P"), ("2026-11-03", "A"), ("2026-11-04", "P")]:
            self.sys.record_attendance("S1", d, st)
        self.assertEqual(self.sys.search_student("S1").attendance_percentage(), 75.0)

    def test_FT10_reattendance_overwrites(self):
        self.sys.record_attendance("S1", "2026-11-01", "A")
        self.sys.record_attendance("S1", "2026-11-01", "P")
        self.assertEqual(len(self.sys.search_student("S1").attendance), 1)
        self.assertEqual(self.sys.search_student("S1").attendance_percentage(), 100.0)

    def test_FT11_reports_contain_data(self):
        self.sys.enter_marks("S1", "MA101", 72)
        self.sys.record_attendance("S1", "2026-11-01", "A")
        text = self.sys.display_report("S1")
        for needle in ("Marks Report", "MA101", "72", "Attendance Report", "shortage", "2026-11-01"):
            self.assertIn(needle, text)

    def test_FT12_no_marks_average_zero(self):
        self.assertEqual(self.sys.calculate_average("S1"), 0.0)

    def test_FT13_save_and_reload_round_trip(self):
        self.sys.enter_marks("S2", "PH101", 33.5)
        self.sys.record_attendance("S2", "2026-11-02", "P")
        self.sys.save()
        again = AcademicSystem(CsvStorage(self.dir))
        s = again.search_student("S2")
        self.assertEqual(s.level, "PG")
        self.assertEqual(s.marks, {"PH101": 33.5})
        self.assertEqual(s.attendance[0].status, "P")
        self.assertEqual(again.get_subject("PH101").max_marks, 50)

    def test_FT14_export_text_report(self):
        path = os.path.join(self.dir, "r.txt")
        self.sys.export_report("S1", path)
        with open(path, encoding="utf-8") as fh:
            self.assertIn("Marks Report", fh.read())

    def test_FT15_files_created(self):
        self.sys.save()
        for f in ("students", "subjects", "marks", "attendance"):
            self.assertTrue(os.path.exists(os.path.join(self.dir, f + ".csv")))


class OOPTests(Base):
    def test_abstract_classes_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Person("x")
        with self.assertRaises(TypeError):
            GradingPolicy()

    def test_inheritance(self):
        self.assertIsInstance(self.sys.search_student("S1"), UndergraduateStudent)
        self.assertIsInstance(self.sys.search_student("S2"), PostgraduateStudent)
        self.assertTrue(issubclass(PostgraduateStudent, Student))

    def test_encapsulation_marks_copy(self):
        s = self.sys.search_student("S1")
        s.marks["MA101"] = 100                     # mutates a copy only
        self.assertEqual(s.marks, {})
        with self.assertRaises(AttributeError):
            s.roll_no = "X"                        # read-only property

    def test_polymorphic_describe(self):
        self.assertTrue(self.sys.search_student("S1").describe().startswith("UG"))
        self.assertTrue(self.sys.search_student("S2").describe().startswith("PG"))


class ExceptionTests(Base):
    def test_ET01_marks_negative(self):
        with self.assertRaises(InvalidMarksError):
            self.sys.enter_marks("S1", "MA101", -1)

    def test_ET02_marks_above_max(self):
        with self.assertRaises(InvalidMarksError):
            self.sys.enter_marks("S1", "MA101", 101)
        with self.assertRaises(InvalidMarksError):
            self.sys.enter_marks("S1", "PH101", 51)    # subject max is 50

    def test_ET03_marks_not_numeric(self):
        for bad in ("abc", "", None, "nan"):
            with self.assertRaises(InvalidMarksError, msg=repr(bad)):
                self.sys.enter_marks("S1", "MA101", bad)

    def test_ET04_boundary_marks_accepted(self):
        self.sys.enter_marks("S1", "MA101", 0)
        self.sys.enter_marks("S1", "MA101", 100)
        self.assertEqual(self.sys.search_student("S1").marks["MA101"], 100)

    def test_ET05_missing_student(self):
        for call in (lambda: self.sys.search_student("NOPE"),
                     lambda: self.sys.delete_student("NOPE"),
                     lambda: self.sys.enter_marks("NOPE", "MA101", 50),
                     lambda: self.sys.display_report("NOPE")):
            with self.assertRaises(RecordNotFoundError):
                call()

    def test_ET06_missing_subject(self):
        with self.assertRaises(RecordNotFoundError):
            self.sys.enter_marks("S1", "ZZ999", 50)

    def test_ET07_duplicates(self):
        with self.assertRaises(DuplicateRecordError):
            self.sys.add_student("S1", "Other", "CS")
        with self.assertRaises(DuplicateRecordError):
            self.sys.add_subject("ma101", "Maths again")

    def test_ET08_invalid_attendance(self):
        with self.assertRaises(InvalidAttendanceError):
            self.sys.record_attendance("S1", "2026-11-01", "X")
        with self.assertRaises(InvalidAttendanceError):
            self.sys.record_attendance("S1", "01/11/2026", "P")
        with self.assertRaises(InvalidAttendanceError):
            self.sys.record_attendance("S1", "2026-02-30", "P")

    def test_ET09_empty_name_or_roll(self):
        with self.assertRaises(ValueError):
            self.sys.add_student("S9", "   ", "CS")
        with self.assertRaises(ValueError):
            self.sys.add_student("  ", "Name", "CS")

    def test_ET10_bad_level(self):
        with self.assertRaises(ValueError):
            self.sys.add_student("S9", "Name", "CS", "XX")

    def test_ET11_grade_without_marks(self):
        with self.assertRaises(RecordNotFoundError):
            self.sys.generate_grade("S1")

    def test_ET12_all_errors_share_base_class(self):
        with self.assertRaises(AcademicError):
            self.sys.enter_marks("S1", "MA101", "bad")


class FileErrorTests(unittest.TestCase):
    def test_FE01_first_run_no_files_is_ok(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(AcademicSystem(CsvStorage(d)).list_students(), [])

    def test_FE02_corrupt_header(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "students.csv"), "w").write("a,b,c\n1,2,3\n")
            with self.assertRaises(StorageError):
                AcademicSystem(CsvStorage(d))

    def test_FE03_marks_for_unknown_student(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "marks.csv"), "w").write("roll_no,subject,marks\nZ,MA101,50\n")
            with self.assertRaises(StorageError):
                AcademicSystem(CsvStorage(d))

    def test_FE04_out_of_range_marks_in_file(self):
        with tempfile.TemporaryDirectory() as d:
            s = AcademicSystem(CsvStorage(d))
            s.add_subject("MA101", "Maths"); s.add_student("S1", "A", "CS"); s.save()
            with open(os.path.join(d, "marks.csv"), "a") as fh:
                fh.write("S1,MA101,500\n")
            with self.assertRaises(StorageError):
                AcademicSystem(CsvStorage(d))

    def test_FE05_unwritable_location(self):
        with tempfile.TemporaryDirectory() as d:
            blocker = os.path.join(d, "file")
            open(blocker, "w").close()                     # a file where a directory is needed
            s = AcademicSystem(CsvStorage(os.path.join(blocker, "sub")), autoload=False)
            with self.assertRaises(StorageError):
                s.save()

    def test_FE06_binary_garbage(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "students.csv"), "wb").write(b"\xff\xfe\x00\x80\x81")
            with self.assertRaises(StorageError):
                AcademicSystem(CsvStorage(d))

    def test_FE07_export_to_bad_path(self):
        with tempfile.TemporaryDirectory() as d:
            s = AcademicSystem(CsvStorage(d)); s.add_student("S1", "A", "CS")
            with self.assertRaises(StorageError):
                s.export_report("S1", os.path.join(d, "nodir", "r.txt"))


if __name__ == "__main__":
    unittest.main()
