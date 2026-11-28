const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, ImageRun, PageBreak, PageOrientation, LevelFormat, BorderStyle,
  Footer, PageNumber, TableOfContents,
} = require("docx");

const ROOT = path.join(__dirname, "..");
const DIAG = path.join(__dirname, "diagrams");
const sizes = JSON.parse(fs.readFileSync(path.join(DIAG, "sizes.json")));
const FONT = "Calibri";
const MARGIN = 1080;
const A4W = 11906, A4H = 16838;
const PORTRAIT_W = A4W - 2 * MARGIN;        // 9746
const LAND_W = A4H - 2 * MARGIN;            // 14678

// ----------------------------------------------------------------- helpers
const p = (text, opts = {}) => new Paragraph({
  spacing: { after: 120, line: 276 }, ...opts,
  children: Array.isArray(text) ? text : [new TextRun({ text, font: FONT, size: 22, ...(opts.run || {}) })],
});
const b = (t) => new TextRun({ text: t, bold: true, font: FONT, size: 22 });
const t = (t) => new TextRun({ text: t, font: FONT, size: 22 });
const h1 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(s)] });
const h2 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(s)] });
const bullet = (text) => new Paragraph({
  numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
  children: Array.isArray(text) ? text : [t(text)],
});
const code = (line) => {
  const lead = line.match(/^ */)[0].length;
  return new Paragraph({
    spacing: { after: 0, line: 240 }, indent: { left: 200 + Math.floor(lead / 4) * 360 },
    shading: { type: ShadingType.CLEAR, fill: "F3F4F6" },
    children: [new TextRun({ text: line.trim() || " ", font: "Consolas", size: 18 })],
  });
};
const border = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
const borders = { top: border, bottom: border, left: border, right: border };

function table(widths, header, rows, fontSize = 20) {
  const total = widths.reduce((a, c) => a + c, 0);
  const cell = (text, w, head) => new TableCell({
    width: { size: w, type: WidthType.DXA }, borders,
    shading: head ? { type: ShadingType.CLEAR, fill: "1F3864" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(text).split("\n").map((line) => new Paragraph({
      spacing: { after: 0 },
      children: [new TextRun({ text: line, font: FONT, size: fontSize, bold: head, color: head ? "FFFFFF" : undefined })],
    })),
  });
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [
      new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, widths[i], true)) }),
      ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false)) })),
    ],
  });
}

function image(name, maxW, maxH) {
  const [w, h] = sizes[name];
  const s = Math.min(maxW / w, maxH / h);
  return new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { after: 120 },
    children: [new ImageRun({
      type: "png", data: fs.readFileSync(path.join(DIAG, name + ".png")),
      transformation: { width: Math.round(w * s), height: Math.round(h * s) },
      altText: { title: name, description: name.replace(/_/g, " "), name },
    })],
  });
}
const caption = (s) => p([new TextRun({ text: s, italics: true, font: FONT, size: 20, color: "595959" })], { alignment: AlignmentType.CENTER });
const spacer = () => p("");

// -------------------------------------------------------------------- data
const tests = [
  ["FT01", "Add a student, then search by roll number", "Student returned with correct name"],
  ["FT02", "Search by partial name (case-insensitive)", "Matching student(s) listed"],
  ["FT03", "Update name and department", "New values stored"],
  ["FT04", "Delete a student, then search", "RecordNotFoundError"],
  ["FT05", "Average with subjects of different maximum marks (80/100, 40/50)", "80.00%"],
  ["FT06", "Grade for an 85% UG student", "A+"],
  ["FT07", "Grade boundary values 100, 90, 89.99, 80, 70, 60, 50, 40, 39.99", "O, O, A+, A+, A, B, C, D, F"],
  ["FT08", "Same 45% for UG and PG student (polymorphism)", "UG = D, PG = F"],
  ["FT09", "Attendance 3 present of 4 days", "75.00%"],
  ["FT10", "Re-mark the same date", "One record; latest status kept"],
  ["FT11", "Combined report content", "Marks, attendance, shortage warning and absent date shown"],
  ["FT12", "Average for a student with no marks", "0.0"],
  ["FT13", "Save then reload from CSV (round trip)", "Level, marks, attendance and subject max restored"],
  ["FT14", "Export report to a text file", "File contains the report"],
  ["FT15", "Save creates the four CSV files", "students, subjects, marks, attendance CSV exist"],
  ["OOP01", "Instantiate abstract Person / GradingPolicy", "TypeError"],
  ["OOP02", "Inheritance of UG and PG classes from Student", "isinstance / issubclass true"],
  ["OOP03", "Mutate returned marks dict; assign roll_no", "Internal data unchanged; AttributeError"],
  ["OOP04", "describe() on UG and PG students", "Level-specific text"],
  ["ET01", "Marks = -1", "InvalidMarksError"],
  ["ET02", "Marks 101 (max 100) and 51 (max 50)", "InvalidMarksError"],
  ["ET03", "Marks 'abc', empty, None, 'nan'", "InvalidMarksError for each"],
  ["ET04", "Boundary marks 0 and 100", "Accepted"],
  ["ET05", "Search/delete/enter marks/report for a missing student", "RecordNotFoundError"],
  ["ET06", "Marks for an unknown subject code", "RecordNotFoundError"],
  ["ET07", "Duplicate roll number and duplicate subject code", "DuplicateRecordError"],
  ["ET08", "Status 'X'; date 01/11/2026; date 2026-02-30", "InvalidAttendanceError"],
  ["ET09", "Blank name; blank roll number", "ValueError"],
  ["ET10", "Level 'XX'", "ValueError"],
  ["ET11", "Grade requested for a student without marks", "RecordNotFoundError"],
  ["ET12", "Catch every error through the AcademicError base class", "Caught"],
  ["FE01", "First run, no data files", "Empty system, no crash"],
  ["FE02", "students.csv with the wrong header", "StorageError"],
  ["FE03", "marks.csv refers to an unknown student", "StorageError"],
  ["FE04", "marks.csv contains 500 (out of range)", "StorageError"],
  ["FE05", "Data folder cannot be created (a file is in the way)", "StorageError on save"],
  ["FE06", "Binary garbage in students.csv", "StorageError"],
  ["FE07", "Export report to a non-existent folder", "StorageError"],
];

const userTests = [
  ["UT01", "Add two subjects and two students (UG and PG)", "Confirmation printed for each", "Pass"],
  ["UT02", "Add student with an existing roll number S101", "Error: Roll number S101 already exists", "Pass"],
  ["UT03", "Enter marks 'abc' for CS101", "Error: Marks must be a number, got 'abc'", "Pass"],
  ["UT04", "Enter marks 105 for CS101", "Error: Marks must be between 0 and 100, got 105", "Pass"],
  ["UT05", "Enter valid marks 88 and 92 for S101; 48 for S102", "Marks saved", "Pass"],
  ["UT06", "Average and grade for S101 and S102", "S101: 90.00% grade O; S102 (PG): 48.00% grade F", "Pass"],
  ["UT07", "Attendance P, A, X (invalid), P for S101", "Invalid status rejected; 3 days stored", "Pass"],
  ["UT08", "Attendance report for S101", "66.67%, shortage warning, absent on 2026-11-02", "Pass"],
  ["UT09", "Search missing student S999", "Error: Student S999 not found", "Pass"],
  ["UT10", "Update S101 name, then print full report", "Name changed; both reports shown", "Pass"],
  ["UT11", "Invalid menu choice 99, then exit", "'Invalid choice.' then data saved to CSV", "Pass"],
];

const pseudo = fs.readFileSync(path.join(__dirname, "pseudocode.txt"), "utf8").split("\n");
const pseudoParas = [];
for (const line of pseudo) {
  if (line.startsWith("## ")) { pseudoParas.push(h2(line.slice(3))); }
  else if (line.trim() === "") { pseudoParas.push(new Paragraph({ spacing: { after: 60 }, children: [] })); }
  else pseudoParas.push(code(line));
}

// ----------------------------------------------------------------- content
const cover = [
  new Paragraph({ spacing: { before: 2400, after: 200 }, alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "Student Academic Management System", font: FONT, size: 56, bold: true, color: "1F3864" })] }),
  new Paragraph({ spacing: { after: 400 }, alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "Object-Oriented Software Development", font: FONT, size: 32, color: "404040" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
    children: [new TextRun({ text: "Complete Project Documentation", font: FONT, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1200 },
    children: [new TextRun({ text: "Problem Analysis  |  UML  |  Flowcharts  |  Pseudocode  |  Testing  |  Exception Handling  |  Technical Documentation", font: FONT, size: 20, color: "595959" })] }),
  table([3000, 6746], ["Item", "Detail"], [
    ["Language", "Python 3 (standard library only)"],
    ["Application", "Menu-driven console application"],
    ["Storage", "CSV files (data/) and text report export"],
    ["Test suite", "38 automated tests, all passing, plus an 11-step scripted user test"],
    ["Student name / roll no.", "______________________________"],
    ["GitHub repository", "https://github.com/<your-username>/student-academic-management-system"],
  ]),
  new Paragraph({ children: [new PageBreak()] }),
  h1("Contents"),
  ...["1. Problem Analysis Report","2. Class Design","3. UML Design (class diagram, object diagram)","4. Flowcharts (add student, search student, calculate grades, attendance tracking)","5. Pseudocode","6. Implementation Summary","7. Exception Handling Report","8. Testing Report (functional, exception and user testing)","9. Technical Documentation"].map((x) => p([t(x)], { spacing: { after: 100 } })),
  new Paragraph({ children: [new PageBreak()] }),
];

const part1 = [
  h1("1. Problem Analysis Report"),
  h2("1.1 Problem Statement"),
  p("A procedural student management program keeps data in loose lists and dictionaries and spreads related logic across many functions. Validation is duplicated, small changes ripple through the code, and the program is hard to test or extend. The task is to redesign it as an object-oriented system that is reusable, maintainable, scalable and well structured."),
  h2("1.2 Objectives"),
  bullet("Model students, subjects, examinations, marks and attendance as classes with clear responsibilities."),
  bullet("Apply encapsulation, inheritance, abstraction and polymorphism where they solve a real design problem."),
  bullet("Validate every input and report failures through a custom exception hierarchy."),
  bullet("Persist all data in text/CSV files so that nothing is lost between runs."),
  bullet("Prove correctness with functional, exception and user testing."),
  h2("1.3 What the System Must Handle"),
  table([2300, 7446], ["Area", "Requirements"], [
    ["Student records", "Add, search (roll number or name), update, delete and list students. Roll number must be unique; name and roll number cannot be blank."],
    ["Marks management", "Enter marks per subject; reject non-numeric, negative and above-maximum values; average percentage; letter grade; pass/fail."],
    ["Attendance", "Record Present/Absent per date; percentage; shortage warning below 75%; list of absent dates."],
    ["Academic reports", "Marks report, attendance report, combined student report, export to a text file."],
    ["Persistence", "Students, subjects, marks and attendance saved to and loaded from CSV files; text report export."],
    ["Robustness", "Invalid marks, missing records, duplicates, invalid attendance and file errors never crash the program."],
  ]),
  h2("1.4 Why OOP Fits"),
  p("Each real-world noun (student, subject, attendance record) becomes a class that owns its data and the rules for that data. Variations such as undergraduate and postgraduate grading rules become subclasses and strategy objects instead of if/else chains, so new behaviour is added by adding a class rather than editing existing code."),
  h2("1.5 Class Identification"),
  table([2300, 7446], ["Class", "Responsibility"], [
    ["Person (abstract)", "Common identity (validated name) and an abstract describe() method."],
    ["Student", "Roll number, department, marks and attendance. Validates and stores marks, records attendance, computes attendance percentage, supplies its grading policy."],
    ["UndergraduateStudent / PostgraduateStudent", "Specialisations that choose StandardGrading (pass 40%) or StrictGrading (pass 50%)."],
    ["Subject", "Subject code, name and maximum marks."],
    ["Examination", "Validates a mark against a subject's maximum (the single place where mark rules live)."],
    ["AttendanceRecord", "One date with status P or A; validates date format and status."],
    ["GradingPolicy (abstract), StandardGrading, StrictGrading", "Convert a percentage to a letter grade and decide pass/fail."],
    ["Report (abstract), MarksReport, AttendanceReport", "Build formatted report text for a student."],
    ["Storage (abstract), CsvStorage", "Read/write CSV files atomically; export text reports; convert I/O problems to StorageError."],
    ["AcademicSystem", "Facade used by the menu: owns the student and subject collections and coordinates every use case."],
    ["AcademicError and subclasses", "InvalidMarksError, InvalidAttendanceError, RecordNotFoundError, DuplicateRecordError, StorageError."],
  ]),
  h1("2. Class Design"),
  h2("2.1 Attributes and Methods"),
  table([2300, 3300, 4146], ["Class", "Attributes", "Key methods"], [
    ["Student", "- roll_no\n+ name (property)\n+ department\n- marks (dict)\n- attendance (dict)", "set_marks(subject, value)\nremove_marks(code)\nmark_attendance(day, status)\nattendance_percentage()\ngrading_policy()\ndescribe()"],
    ["Subject", "+ code\n+ name\n+ max_marks", "(data holder with validation in constructor)"],
    ["Examination", "+ title\n+ subject", "validate_marks(value, max_marks)"],
    ["AttendanceRecord", "+ day\n+ status", "(validates in constructor)"],
    ["GradingPolicy", "name", "grade(pct)\npass_mark()\nis_pass(pct)"],
    ["Report", "title", "body(student, subjects)\ngenerate(student, subjects)"],
    ["CsvStorage", "+ directory", "save(students, subjects)\nload()\nexport_text(path, text)"],
    ["AcademicSystem", "- _students\n- _subjects\n+ storage", "add_student()  search_student()\nupdate_student()  delete_student()\nenter_marks()  calculate_average()\ngenerate_grade()  record_attendance()\nattendance_report()  display_report()\nexport_report()  save()  load()"],
  ], 19),
  spacer(),
  h2("2.2 OOP Concepts Applied"),
  table([1900, 4000, 3846], ["Concept", "Implementation", "Benefit"], [
    ["Classes and objects", "Student, Subject, AttendanceRecord, AcademicSystem and others; each record is an object.", "Data and behaviour live together."],
    ["Constructors", "Student(roll_no, name, department) validates and initialises; Subject, AttendanceRecord and CsvStorage do the same.", "Invalid objects cannot exist."],
    ["Encapsulation", "Private __roll_no, __marks, __attendance; name property with a validating setter; marks property returns a copy; roll_no is read-only.", "Outside code cannot bypass validation."],
    ["Inheritance", "Person to Student to UndergraduateStudent/PostgraduateStudent; StandardGrading/StrictGrading; MarksReport/AttendanceReport; CsvStorage.", "Shared code written once; easy specialisation."],
    ["Abstraction", "abc.ABC classes Person, GradingPolicy, Report and Storage with @abstractmethod.", "Callers depend on an interface, not on details."],
    ["Polymorphism", "student.grading_policy().grade(pct), student.describe(), report.generate(), storage.save()/load() behave differently per concrete class.", "No type checks; new types plug in without edits."],
  ]),
  new Paragraph({ children: [new PageBreak()] }),
];

const part2 = [
  h1("3. UML Design"),
  h2("3.1 Class Diagram"),
  p("Notation: hollow triangle = inheritance; filled diamond = composition (Student owns its attendance records, the system owns its students); hollow diamond = aggregation; dashed arrow = dependency; italic names = abstract classes."),
  image("class_diagram", 970, 470),
  caption("Figure 1: UML class diagram"),
  new Paragraph({ children: [new PageBreak()] }),
  h2("3.2 Object Diagram (Object Relationships)"),
  p("A snapshot of the running system after the sample session: one AcademicSystem managing an undergraduate and a postgraduate student, two subjects and attendance records. Dashed arrows show marks held by a student per subject and the polymorphic grading policy each student returns."),
  image("object_diagram", 900, 330),
  caption("Figure 2: UML object diagram"),
  h2("3.3 Relationship Summary"),
  table([3000, 2200, 8000], ["Relationship", "Type", "Meaning"], [
    ["AcademicSystem and Student", "Composition, 1 to many", "The system creates, owns and deletes students."],
    ["AcademicSystem and Subject", "Aggregation, 0..*", "Subjects are registered in the system and referenced by code."],
    ["Student and AttendanceRecord", "Composition, 0..*", "Attendance records exist only as part of a student."],
    ["Student and GradingPolicy", "Dependency", "A student returns the policy matching its level."],
    ["AcademicSystem and Storage", "Association", "The system saves and loads through the Storage interface."],
    ["AcademicSystem and Report", "Dependency", "Reports are created on demand."],
  ]),
];

const part3 = [
  h1("4. Flowcharts"),
  p("Standard symbols: oval = start/end, parallelogram = input/output, rectangle = process, diamond = decision."),
  h2("4.1 Add Student"), image("flow_add_student", 380, 800), caption("Figure 3: Add student"),
  new Paragraph({ children: [new PageBreak()] }),
  h2("4.2 Search Student"), image("flow_search_student", 600, 520), caption("Figure 4: Search student"),
  h2("4.3 Enter Marks and Calculate Grade"), image("flow_calculate_grades", 400, 680), caption("Figure 5: Enter marks and calculate grade"),
  new Paragraph({ children: [new PageBreak()] }),
  h2("4.4 Attendance Tracking"), image("flow_attendance", 600, 700), caption("Figure 6: Attendance tracking"),
  new Paragraph({ children: [new PageBreak()] }),
  h1("5. Pseudocode"),
  p("The pseudocode below was written before implementation and the Python code follows it function by function."),
  ...pseudoParas,
  new Paragraph({ children: [new PageBreak()] }),
  h1("6. Implementation Summary"),
  h2("6.1 Project Structure"),
  table([3200, 6546], ["File", "Content"], [
    ["main.py", "Console menu; catches AcademicError/ValueError so one bad input never ends the program."],
    ["academic/models.py", "Person, Student, UndergraduateStudent, PostgraduateStudent, Subject, Examination, AttendanceRecord, make_student factory."],
    ["academic/grading.py", "GradingPolicy, StandardGrading, StrictGrading."],
    ["academic/reports.py", "Report, MarksReport, AttendanceReport."],
    ["academic/storage.py", "Storage, CsvStorage (atomic writes, validation on load)."],
    ["academic/system.py", "AcademicSystem facade with all use cases."],
    ["academic/exceptions.py", "Custom exception hierarchy."],
    ["tests/test_academic.py", "38 automated tests (unittest)."],
    ["data/", "Sample CSV data produced by the user test session."],
    ["docs/", "Pseudocode, diagrams, generators and user-test transcript."],
  ]),
  spacer(),
  h2("6.2 Grading Scheme"),
  table([2800, 3473, 3473], ["Percentage", "Undergraduate (pass 40%)", "Postgraduate (pass 50%)"], [
    ["90 and above", "O", "A+"], ["80 to 89.99", "A+", "A"], ["70 to 79.99", "A", "B"],
    ["60 to 69.99", "B", "C"], ["50 to 59.99", "C", "D"], ["40 to 49.99", "D", "F"], ["Below 40", "F", "F"],
  ]),
  p("A student passes only when every subject percentage meets the pass mark of their policy. The overall grade uses the average of subject percentages, so subjects with different maximum marks are weighted equally."),
  h2("6.3 File Formats"),
  table([2300, 3800, 3646], ["File", "Columns", "Example row"], [
    ["students.csv", "roll_no, name, department, level", "S101,Asha Patil,Computer Science,UG"],
    ["subjects.csv", "code, name, max_marks", "MA101,Mathematics,100"],
    ["marks.csv", "roll_no, subject, marks", "S101,MA101,88"],
    ["attendance.csv", "roll_no, date, status", "S101,2026-11-01,P"],
    ["report_<roll>.txt", "Plain-text combined report", "Created by menu option 10"],
  ]),
  new Paragraph({ children: [new PageBreak()] }),
];

const part4 = [
  h1("7. Exception Handling Report"),
  h2("7.1 Exception Hierarchy"),
  p("Every custom exception derives from AcademicError, so the menu can catch the whole family with one clause while tests and library users can still catch a specific error."),
  table([2900, 3000, 3846], ["Exception", "Raised when", "Handling"], [
    ["InvalidMarksError", "Marks are not numeric, are NaN, negative or above the subject maximum.", "Rejected before storage; menu prints the reason."],
    ["InvalidAttendanceError", "Status is not P/A or the date is not a real YYYY-MM-DD date.", "Rejected; no record created."],
    ["RecordNotFoundError", "Student, subject or marks do not exist.", "Menu prints 'not found'; state unchanged."],
    ["DuplicateRecordError", "Roll number or subject code already exists.", "Second record refused."],
    ["StorageError", "File missing in a required place, unreadable, wrong header, bad encoding, bad value inside a file, cannot write.", "Load failure stops start-up with a clear message; save failure reported without data loss."],
    ["ValueError (built-in)", "Blank name or roll number, unknown level, non-positive subject maximum.", "Menu prints the message."],
  ]),
  h2("7.2 Design Decisions"),
  bullet([b("Validate once, at the model. "), t("Examination.validate_marks and AttendanceRecord are the only places that decide validity, so the menu, file loading and tests cannot disagree.")]),
  bullet([b("File data is untrusted. "), t("Loading rebuilds objects through the same validated setters, so a hand-edited CSV with 500 marks or an unknown roll number fails with StorageError instead of corrupting memory.")]),
  bullet([b("Atomic saves. "), t("Each CSV is written to a temporary file and moved into place with os.replace, so an interrupted save cannot leave a half-written file.")]),
  bullet([b("First run is not an error. "), t("Missing data files mean an empty system.")]),
  bullet([b("Original errors are preserved. "), t("OSError and similar exceptions are chained (raise ... from exc) for debugging while the user sees a clean message.")]),
  bullet([b("The program never crashes on bad input. "), t("The menu loop catches AcademicError and ValueError; Ctrl+C or end of input saves data and exits.")]),
  new Paragraph({ children: [new PageBreak()] }),

  h1("8. Testing Report"),
  h2("8.1 Test Strategy"),
  table([2300, 3700, 3746], ["Type", "Goal", "Method"], [
    ["Functional testing", "Every required feature produces correct results.", "Automated unittest cases FT01 to FT15 plus OOP01 to OOP04."],
    ["Exception testing", "Invalid input and file faults are rejected safely.", "Automated cases ET01 to ET12 and FE01 to FE07, including boundary values."],
    ["User testing", "A person using the menu can finish real tasks.", "Scripted end-to-end session (11 scenarios) run through main.py."],
  ]),
  h2("8.2 Results Summary"),
  table([3200, 2200, 2200, 2146], ["Suite", "Tests", "Passed", "Failed"], [
    ["Functional (FT)", "15", "15", "0"], ["OOP concepts (OOP)", "4", "4", "0"],
    ["Exception (ET)", "12", "12", "0"], ["File errors (FE)", "7", "7", "0"],
    ["Total automated", "38", "38", "0"], ["User test scenarios (UT)", "11", "11", "0"],
  ]),
  p("Command: python -m unittest discover -v    Result: Ran 38 tests ... OK"),
  h2("8.3 Automated Test Cases"),
  table([900, 5300, 3546], ["ID", "Test", "Expected result"], tests.map((x) => [x[0], x[1], x[2]]), 19),
  spacer(),
  h2("8.4 User Test (Scripted Session)"),
  p("The full input script is in docs/user_test_input.txt and the complete console output in docs/user_test_transcript.txt."),
  table([800, 3300, 4246, 1400], ["ID", "Action", "Observed output", "Result"], userTests, 19),
  spacer(),
  h2("8.5 Sample Report Output"),
  ...[
    "=== Marks Report ===",
    "UG student Asha R Patil (S101), Computer Science",
    "Code    Subject                  Marks   Max       %  Grade",
    "CS101   Programming                 92   100   92.00  O",
    "MA101   Mathematics                 88   100   88.00  A+",
    "Average: 90.00%   Overall grade: O   Result: PASS (policy: Standard, pass mark 40%)",
    "=== Attendance Report ===",
    "Days recorded: 3   Present: 2   Absent: 1",
    "Attendance: 66.67%",
    "WARNING: below 75% - attendance shortage",
    "Absent on: 2026-11-02",
  ].map(code),
  spacer(),
  h2("8.6 Conclusion"),
  p("All 38 automated tests and all 11 user scenarios passed. Boundary values, invalid input, duplicate and missing records and corrupted files are all handled without a crash or data corruption."),
  new Paragraph({ children: [new PageBreak()] }),

  h1("9. Technical Documentation"),
  h2("9.1 Requirements and Setup"),
  bullet("Python 3.8 or later. No third-party packages are needed."),
  bullet("Optional: Graphviz (dot) to regenerate diagrams; Node.js with the docx package to rebuild this report."),
  h2("9.2 Running"),
  ...["python main.py                      # run the application", "python -m unittest discover -v      # run all tests", "python docs/make_diagrams.py        # redraw UML and flowcharts"].map(code),
  spacer(),
  h2("9.3 Menu Reference"),
  table([1000, 3300, 5446], ["No.", "Option", "Notes"], [
    ["1", "Add student", "Roll no, name, department, level UG or PG."],
    ["2", "Search student", "By roll number."],
    ["3", "Update student", "Blank input keeps the current value."],
    ["4", "Delete student", "Removes the student with marks and attendance."],
    ["5", "List students", "Sorted by roll number."],
    ["6", "Enter marks", "Subject must exist; marks 0 to subject maximum."],
    ["7", "Average / grade", "Uses the student's grading policy."],
    ["8", "Record attendance", "Date defaults to today; status P or A."],
    ["9", "Attendance report", "Shows shortage warning below 75%."],
    ["10", "Full report", "Optional export to report_<roll>.txt."],
    ["11 / 12", "Add / list subjects", "Add subjects before entering marks."],
    ["0", "Save and exit", "Writes the four CSV files."],
  ]),
  spacer(),
  h2("9.4 Programmatic Use"),
  ...[
    "from academic import AcademicSystem, CsvStorage",
    "",
    "app = AcademicSystem(CsvStorage('data'))",
    "app.add_subject('MA101', 'Mathematics')",
    "app.add_student('S1', 'Asha Patil', 'CS', 'UG')",
    "app.enter_marks('S1', 'MA101', 88)",
    "print(app.calculate_average('S1'), app.generate_grade('S1'))   # 88.0 A+",
    "app.save()",
  ].map(code),
  spacer(),
  h2("9.5 Extending the System"),
  bullet("New grading rule: subclass GradingPolicy and return it from a new Student subclass."),
  bullet("New report: subclass Report and implement body()."),
  bullet("New storage (for example SQLite or JSON): subclass Storage and pass it to AcademicSystem."),
  h2("9.6 Known Limitations"),
  bullet("One mark per subject per student (no multiple exams per subject)."),
  bullet("Single-user console application; concurrent writers are not supported."),
  bullet("Attendance is tracked per day, not per subject."),
  h2("9.7 Publishing to GitHub"),
  ...["git init", "git add .", "git commit -m \"Student Academic Management System - OOP implementation\"", "git branch -M main", "git remote add origin https://github.com/<your-username>/student-academic-management-system.git", "git push -u origin main"].map(code),
  spacer(),
  p("Create an empty repository on GitHub first, then replace <your-username> with your account name. The included README.md and .gitignore are ready to commit."),
];

// ---------------------------------------------------------------- document
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
  new TextRun({ text: "Student Academic Management System  |  Page ", font: FONT, size: 18, color: "7F7F7F" }),
  new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: "7F7F7F" }) ] })] });
const portrait = { page: { size: { width: A4W, height: A4H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } };
const landscape = { page: { size: { width: A4W, height: A4H, orientation: PageOrientation.LANDSCAPE }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } };

// Landscape tables need wider columns: rebuild the relationship table widths if used there.
const doc = new Document({
  creator: "Student Academic Management System",
  title: "Student Academic Management System - Project Documentation",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 34, bold: true, color: "1F3864" },
        paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: "2E5597" },
        paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022",
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }] },
  sections: [
    { properties: portrait, footers: { default: footer }, children: [...cover, ...part1] },
    { properties: landscape, footers: { default: footer }, children: part2 },
    { properties: portrait, footers: { default: footer }, children: [...part3, ...part4] },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(ROOT, "Student_Academic_Management_System_Report.docx");
  fs.writeFileSync(out, buf);
  console.log("written", out);
});
