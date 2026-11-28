# Student Academic Management System (OOP)

An object-oriented, menu-driven console application that manages students, marks,
attendance and academic reports. It is the OOP rewrite of a procedural student
management program.

## Features
- Student management: add, search (by roll no or name), update, delete, list (UG / PG students)
- Marks management: enter marks per subject (validated against each subject's maximum),
  average percentage, letter grade, pass / fail
- Attendance management: record Present / Absent per date, percentage, shortage warning (< 75%)
- Reports: marks report, attendance report, combined report, export to a text file
- Persistence: CSV files (`students.csv`, `subjects.csv`, `marks.csv`, `attendance.csv`) in `./data`
- Custom exceptions for invalid marks, missing records, duplicates, bad attendance and file errors

## OOP concepts used
| Concept | Where |
|---|---|
| Classes / objects / constructors | `Student`, `Subject`, `Examination`, `AttendanceRecord`, `AcademicSystem` ... |
| Encapsulation | private `__roll_no`, `__marks`, `__attendance`; validated `name` property; `marks` returns a copy |
| Inheritance | `Student -> UndergraduateStudent / PostgraduateStudent`, `Person -> Student` |
| Abstraction | abstract `Person`, `GradingPolicy`, `Report`, `Storage` (`abc.ABC`) |
| Polymorphism | `grading_policy()`, `describe()`, `Report.body()`, `Storage.save()/load()` |

## Run
Requires Python 3.8+ (standard library only).

    python main.py                       # start the application
    python -m unittest discover -v       # run the 38 automated tests
    python docs/make_diagrams.py         # regenerate diagrams (needs Graphviz `dot`)

## Project layout
    academic/            exceptions.py  grading.py  models.py  reports.py  storage.py  system.py
    main.py              console menu
    tests/               test_academic.py
    data/                sample CSV data
    docs/                pseudocode.txt, diagrams/, user test transcript
    Student_Academic_Management_System_Report.docx   full documentation

## Publish to GitHub
    git init
    git add .
    git commit -m "Student Academic Management System - OOP implementation"
    git branch -M main
    git remote add origin https://github.com/<your-username>/student-academic-management-system.git
    git push -u origin main
