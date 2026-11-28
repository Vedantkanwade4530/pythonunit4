"""Menu-driven console application for the Student Academic Management System."""
from datetime import date

from academic import AcademicSystem, AcademicError, StorageError

MENU = """
===== Student Academic Management System =====
 1. Add student          6. Enter marks
 2. Search student       7. Calculate average / grade
 3. Update student       8. Record attendance
 4. Delete student       9. Attendance report
 5. List students       10. Full report (and export)
11. Add subject         12. List subjects
 0. Save & exit
"""


def ask(prompt):
    return input(prompt).strip()


def run(system: AcademicSystem):
    actions = {
        "1": lambda: print("Added:", system.add_student(
            ask("Roll no: "), ask("Name: "), ask("Department: "),
            ask("Level (UG/PG) [UG]: ") or "UG").describe()),
        "2": lambda: print(system.search_student(ask("Roll no: ")).describe()),
        "3": lambda: print("Updated:", system.update_student(
            ask("Roll no: "), ask("New name (blank=keep): ") or None,
            ask("New department (blank=keep): ") or None).describe()),
        "4": lambda: (system.delete_student(ask("Roll no: ")), print("Deleted.")),
        "5": lambda: [print(" ", s.describe()) for s in system.list_students()],
        "6": lambda: (system.enter_marks(ask("Roll no: "), ask("Subject code: "),
                                         ask("Marks: ")), print("Marks saved.")),
        "7": lambda: _avg(system),
        "8": lambda: (system.record_attendance(
            ask("Roll no: "), ask(f"Date YYYY-MM-DD [{date.today()}]: ") or date.today(),
            ask("Status P/A: ")), print("Attendance recorded.")),
        "9": lambda: print(system.attendance_report(ask("Roll no: "))),
        "10": lambda: _report(system),
        "11": lambda: print("Added:", system.add_subject(
            ask("Code: "), ask("Name: "), float(ask("Max marks [100]: ") or 100))),
        "12": lambda: [print(" ", s) for s in system.list_subjects()],
    }
    while True:
        print(MENU)
        choice = ask("Choice: ")
        if choice == "0":
            system.save()
            print("Saved. Goodbye!")
            return
        action = actions.get(choice)
        if not action:
            print("Invalid choice.")
            continue
        try:
            action()
        except (AcademicError, ValueError) as exc:
            print(f"Error: {exc}")
        except (EOFError, KeyboardInterrupt):
            system.save()
            print("\nInput closed - data saved.")
            return


def _avg(system):
    roll = ask("Roll no: ")
    print(f"Average: {system.calculate_average(roll):.2f}%   "
          f"Grade: {system.generate_grade(roll)}")


def _report(system):
    roll = ask("Roll no: ")
    print(system.display_report(roll))
    if ask("Export to text file? (y/n): ").lower() == "y":
        path = f"report_{roll}.txt"
        system.export_report(roll, path)
        print("Exported to", path)


def main():
    try:
        system = AcademicSystem()
    except StorageError as exc:
        print(f"Could not load data: {exc}")
        print("Fix or remove the files in ./data and try again.")
        return
    run(system)


if __name__ == "__main__":
    main()
