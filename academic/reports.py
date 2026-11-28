"""Report classes - polymorphic generate() over a student."""
from abc import ABC, abstractmethod


class Report(ABC):
    title = "Report"

    @abstractmethod
    def body(self, student, subjects: dict) -> list:
        """Return the report lines (without header)."""

    def generate(self, student, subjects: dict) -> str:
        header = [f"=== {self.title} ===", student.describe()]
        return "\n".join(header + self.body(student, subjects))


class MarksReport(Report):
    title = "Marks Report"

    def body(self, student, subjects):
        marks = student.marks
        if not marks:
            return ["No marks recorded."]
        policy = student.grading_policy()
        lines = [f"{'Code':<8}{'Subject':<22}{'Marks':>8}{'Max':>6}{'%':>8}  Grade"]
        pct_list = []
        for code in sorted(marks):
            subj = subjects[code]
            pct = marks[code] * 100 / subj.max_marks
            pct_list.append(pct)
            lines.append(f"{code:<8}{subj.name[:21]:<22}{marks[code]:>8g}{subj.max_marks:>6g}"
                         f"{pct:>8.2f}  {policy.grade(pct)}")
        avg = sum(pct_list) / len(pct_list)
        result = "PASS" if all(policy.is_pass(p) for p in pct_list) else "FAIL"
        lines.append(f"Average: {avg:.2f}%   Overall grade: {policy.grade(avg)}   "
                     f"Result: {result} (policy: {policy.name}, pass mark {policy.pass_mark():g}%)")
        return lines


class AttendanceReport(Report):
    title = "Attendance Report"
    SHORTAGE_LIMIT = 75.0

    def body(self, student, subjects):
        records = student.attendance
        if not records:
            return ["No attendance recorded."]
        present = sum(1 for r in records if r.status == "P")
        pct = student.attendance_percentage()
        lines = [f"Days recorded: {len(records)}   Present: {present}   "
                 f"Absent: {len(records) - present}",
                 f"Attendance: {pct:.2f}%"]
        if pct < self.SHORTAGE_LIMIT:
            lines.append(f"WARNING: below {self.SHORTAGE_LIMIT:g}% - attendance shortage")
        lines.append("Absent on: " + (", ".join(r.day.isoformat() for r in records
                                               if r.status == "A") or "none"))
        return lines
