"""Generates UML + flowchart PNGs (and .dot sources) with Graphviz."""
import subprocess, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrams")
os.makedirs(OUT, exist_ok=True)

def render(name, dot):
    p = os.path.join(OUT, name + ".dot")
    open(p, "w").write(dot)
    subprocess.run(["dot", "-Tpng", "-Gdpi=160", p, "-o", os.path.join(OUT, name + ".png")], check=True)

def cls(name, attrs, methods, abstract=False):
    title = f"<I>{name}</I>" if abstract else name
    a = "".join(f"{x}<BR ALIGN='LEFT'/>" for x in attrs) or " "
    m = "".join(f"{x}<BR ALIGN='LEFT'/>" for x in methods) or " "
    return (f'{name} [shape=plain label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="#FFFFFF">'
            f'<TR><TD BGCOLOR="#DCE9F7"><B>{title}</B></TD></TR><HR/><TR><TD ALIGN="LEFT">{a}</TD></TR><HR/>'
            f'<TR><TD ALIGN="LEFT">{m}</TD></TR></TABLE>>];')

# ------------------------------------------------------------ class diagram
nodes = [
 cls("Person", ["- name: str"], ["+ describe(): str"], True),
 cls("Student", ["- roll_no: str", "+ department: str", "- marks: dict", "- attendance: dict"],
     ["+ set_marks(subject, value)", "+ remove_marks(code)", "+ mark_attendance(day, status)",
      "+ attendance_percentage(): float", "+ grading_policy(): GradingPolicy", "+ describe(): str"]),
 cls("UndergraduateStudent", ["level = 'UG'"], ["+ grading_policy()"]),
 cls("PostgraduateStudent", ["level = 'PG'"], ["+ grading_policy()"]),
 cls("Subject", ["+ code: str", "+ name: str", "+ max_marks: float"], []),
 cls("Examination", ["+ title: str", "+ subject: Subject"], ["+ validate_marks(value, max): float"]),
 cls("AttendanceRecord", ["+ day: date", "+ status: 'P' | 'A'"], []),
 cls("GradingPolicy", [], ["+ grade(pct): str", "+ pass_mark(): float", "+ is_pass(pct): bool"], True),
 cls("StandardGrading", [], ["+ grade(pct)", "+ pass_mark() = 40"]),
 cls("StrictGrading", [], ["+ grade(pct)", "+ pass_mark() = 50"]),
 cls("Report", ["+ title: str"], ["+ body(student, subjects)", "+ generate(student, subjects): str"], True),
 cls("MarksReport", [], ["+ body(...)"]),
 cls("AttendanceReport", [], ["+ body(...)"]),
 cls("Storage", [], ["+ save(students, subjects)", "+ load()"], True),
 cls("CsvStorage", ["+ directory: str"], ["+ save(...)", "+ load()", "+ export_text(path, text)"]),
 cls("AcademicSystem", ["- _students: dict", "- _subjects: dict", "+ storage: Storage"],
     ["+ add_student() / update_student() / delete_student()", "+ search_student() / search_by_name()",
      "+ enter_marks() / calculate_average() / generate_grade()", "+ record_attendance() / attendance_report()",
      "+ display_report() / export_report()", "+ load() / save()"]),
]
edges = """
Student -> Person [arrowhead=empty];
UndergraduateStudent -> Student [arrowhead=empty];
PostgraduateStudent -> Student [arrowhead=empty];
StandardGrading -> GradingPolicy [arrowhead=empty];
StrictGrading -> GradingPolicy [arrowhead=empty];
MarksReport -> Report [arrowhead=empty];
AttendanceReport -> Report [arrowhead=empty];
CsvStorage -> Storage [arrowhead=empty];
AcademicSystem -> Student [dir=back, arrowtail=diamond, arrowhead=none, headlabel="1..*", label="manages", fontsize=9];
AcademicSystem -> Subject [dir=back, arrowtail=odiamond, arrowhead=none, headlabel="0..*", fontsize=9];
AcademicSystem -> Storage [arrowhead=vee, label="uses", fontsize=9];
AcademicSystem -> Report [arrowhead=vee, style=dashed, label="creates", fontsize=9];
Student -> AttendanceRecord [dir=back, arrowtail=diamond, arrowhead=none, headlabel="0..*", fontsize=9];
Student -> Examination [arrowhead=vee, style=dashed, label="validates via", fontsize=9];
Student -> GradingPolicy [arrowhead=vee, style=dashed, label="returns", fontsize=9];
Examination -> Subject [arrowhead=vee, label="0..1", fontsize=9];
"""
render("class_diagram", 'digraph G { rankdir=BT; nodesep=0.5; ranksep=0.7; fontname="Helvetica"; '
       'node [fontname="Helvetica", fontsize=10]; edge [fontname="Helvetica"];\n' + "\n".join(nodes) + edges + "}")

# ----------------------------------------------------------- object diagram
def obj(i, title, attrs):
    rows = "".join(f"{a}<BR ALIGN='LEFT'/>" for a in attrs)
    return (f'{i} [shape=plain label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="#FFF6D6">'
            f'<TR><TD><U><B>{title}</B></U></TD></TR><HR/><TR><TD ALIGN="LEFT">{rows}</TD></TR></TABLE>>];')

objs = [
 obj("sys", "system : AcademicSystem", ["storage = csv_store"]),
 obj("csv", "csv_store : CsvStorage", ["directory = &quot;data&quot;"]),
 obj("s1", "s101 : UndergraduateStudent", ["roll_no = S101", "name = Asha Patil", "department = Computer Science"]),
 obj("s2", "s102 : PostgraduateStudent", ["roll_no = S102", "name = Ravi Kumar", "department = Data Science"]),
 obj("m1", "ma101 : Subject", ["code = MA101", "name = Mathematics", "max_marks = 100"]),
 obj("c1", "cs101 : Subject", ["code = CS101", "name = Programming", "max_marks = 100"]),
 obj("a1", "att1 : AttendanceRecord", ["day = 2026-11-01", "status = P"]),
 obj("a2", "att2 : AttendanceRecord", ["day = 2026-11-02", "status = A"]),
 obj("g1", "g1 : StandardGrading", ["pass_mark = 40"]),
 obj("g2", "g2 : StrictGrading", ["pass_mark = 50"]),
 obj("r1", "rep : MarksReport", ["title = Marks Report"]),
]
oedges = """
sys -> csv [label="uses"]; sys -> s1 [label="manages"]; sys -> s2 [label="manages"];
sys -> m1 [label="knows"]; sys -> c1 [label="knows"];
s1 -> a1 [label="has"]; s1 -> a2 [label="has"];
s1 -> m1 [label="marks[MA101]=88", style=dashed]; s1 -> c1 [label="marks[CS101]=92", style=dashed];
s2 -> m1 [label="marks[MA101]=48", style=dashed];
s1 -> g1 [label="grading_policy()", style=dashed]; s2 -> g2 [label="grading_policy()", style=dashed];
sys -> r1 [label="creates", style=dashed]; r1 -> s1 [label="reads", style=dashed];
"""
render("object_diagram", 'digraph G { rankdir=LR; nodesep=0.4; ranksep=1.0; node [fontname="Helvetica", fontsize=10]; '
       'edge [fontname="Helvetica", fontsize=9];\n' + "\n".join(objs) + oedges + "}")

# --------------------------------------------------------------- flowcharts
def flow(name, title, body):
    render(name, 'digraph G { rankdir=TB; labelloc=t; label=<<B>' + title + '</B>>; fontname="Helvetica"; fontsize=14; '
           'node [fontname="Helvetica", fontsize=10, style=filled, fillcolor="#EAF2FB"]; edge [fontname="Helvetica", fontsize=9];\n'
           'start [shape=oval, label="Start", fillcolor="#C8E6C9"]; end [shape=oval, label="End", fillcolor="#FFCDD2"];\n' + body + "}")

D = 'shape=diamond, fillcolor="#FFF3C4"'
IO = 'shape=parallelogram, fillcolor="#E1D5F0"'
P = 'shape=box'
flow("flow_add_student", "Flowchart: Add Student", f'''
a [{IO}, label="Input roll no, name,\\ndepartment, level"];
b [{D}, label="Roll no / name\\nblank?"];
c [{D}, label="Level is\\nUG or PG?"];
d [{D}, label="Roll no already\\nexists?"];
e [{P}, label="Create Undergraduate /\\nPostgraduate Student object"];
f [{P}, label="Store in students dict"];
g [{IO}, label="Display 'Added'"];
x1 [{IO}, label="Show error:\\nvalue required"]; x2 [{IO}, label="Show error:\\nunknown level"]; x3 [{IO}, label="Show error:\\nDuplicateRecordError"];
start -> a -> b; b -> x1 [label="Yes"]; b -> c [label="No"]; c -> x2 [label="No"]; c -> e [label="Yes"];
e -> d; d -> x3 [label="Yes"]; d -> f [label="No"]; f -> g -> end; x1 -> end; x2 -> end; x3 -> end;''')

flow("flow_search_student", "Flowchart: Search Student", f'''
a [{IO}, label="Input roll no"]; b [{P}, label="Trim input"];
c [{D}, label="Roll no in\\nstudents dict?"];
d [{IO}, label="Return Student;\\ndisplay details"]; e [{IO}, label="Raise RecordNotFoundError;\\ndisplay error"];
start -> a -> b -> c; c -> d [label="Yes"]; c -> e [label="No"]; d -> end; e -> end;''')

flow("flow_calculate_grades", "Flowchart: Enter Marks and Calculate Grade", f'''
a [{IO}, label="Input roll no,\\nsubject code, marks"];
b [{D}, label="Student exists?"]; c [{D}, label="Subject exists?"];
d [{D}, label="Marks numeric and\\n0 <= marks <= max?"];
e [{P}, label="Store marks\\n(subject code -> marks)"];
f [{P}, label="For each subject:\\npct = marks / max x 100"];
g [{P}, label="average = mean of pct"];
h [{P}, label="policy = student.grading_policy()\\n(Standard for UG, Strict for PG)"];
i [{D}, label="average >= policy\\npass mark?"];
j [{IO}, label="Grade letter from band"]; k [{IO}, label="Grade = F"];
x [{IO}, label="Show error\\n(NotFound / InvalidMarks)"];
start -> a -> b; b -> x [label="No"]; b -> c [label="Yes"]; c -> x [label="No"]; c -> d [label="Yes"];
d -> x [label="No"]; d -> e [label="Yes"]; e -> f -> g -> h -> i; i -> j [label="Yes"]; i -> k [label="No"];
j -> end; k -> end; x -> end;''')

flow("flow_attendance", "Flowchart: Attendance Tracking", f'''
a [{IO}, label="Input roll no, date, status"]; b [{D}, label="Student exists?"];
c [{D}, label="Date valid\\n(YYYY-MM-DD)?"]; d [{D}, label="Status is\\nP or A?"];
e [{P}, label="Create AttendanceRecord;\\nstore by date (overwrites same day)"];
f [{P}, label="percentage = present / days recorded x 100"];
g [{D}, label="percentage < 75?"];
h [{IO}, label="Report + shortage WARNING"]; i [{IO}, label="Report: attendance OK"];
x [{IO}, label="Show error\\n(NotFound / InvalidAttendance)"];
start -> a -> b; b -> x [label="No"]; b -> c [label="Yes"]; c -> x [label="No"]; c -> d [label="Yes"];
d -> x [label="No"]; d -> e [label="Yes"]; e -> f -> g; g -> h [label="Yes"]; g -> i [label="No"];
h -> end; i -> end; x -> end;''')
print("done")
