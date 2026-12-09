import os
import re
import secrets
import shutil
import subprocess
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from mysql.connector import Error

from db import close, connection, execute

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.teardown_appcontext(close)
ROOT = Path(__file__).parent
QUERIES = re.findall(
    r"^-- (\d+)\. ([^\n]+)\n(.*?;)(?=\s*(?:\n--|\Z))",
    (ROOT / "database/05_queries.sql").read_text(), re.M | re.S,
)
QUERY_EXAMPLES = {
    key: (title, sql.strip())
    for key, (title, sql) in zip(
        ("simple", "nested", "correlated"),
        re.findall(r"^-- ([^\n]+)\n([^;]+);",
                   (ROOT / "database/07_query_examples.sql").read_text(), re.M),
        strict=True,
    )
}
TABLES = ("Department", "Student", "Student_Profile", "Venue", "Event", "Registration", "Certificate")
PAGES = {
    "dashboard": "Dashboard", "students": "Students", "events": "Events",
    "registrations": "Registrations", "certificates": "Certificates",
    "queries": "SQL Query Explorer", "database": "Database Explorer",
    "design": "Database Design", "demo": "DBMS Demonstration",
}
STUDENT_FIELDS = (
    ("usn", "USN", "text"), ("student_name", "Student name", "text"),
    ("email", "Email", "email"), ("semester", "Semester", "number"),
    ("department_id", "Department", "select"),
)
EVENT_FIELDS = (
    ("event_name", "Event name", "text"), ("event_type", "Event type", "text"),
    ("event_date", "Event date", "date"), ("department_id", "Department", "select"),
    ("venue_id", "Venue", "select"), ("max_participants", "Maximum participants", "number"),
)
EVENT_LIST = """
SELECT e.event_id, e.event_name, e.event_type, e.event_date, d.department_name, v.venue_name,
       e.max_participants, COUNT(r.registration_id) AS registrations,
       e.max_participants - COUNT(r.registration_id) AS remaining_seats
FROM Event e JOIN Department d USING (department_id) JOIN Venue v USING (venue_id)
LEFT JOIN Registration r USING (event_id)
{filter} GROUP BY e.event_id ORDER BY e.event_date, e.event_id
"""
REG_LIST = """
SELECT r.registration_id, s.usn, s.student_name, e.event_name,
       r.registration_date, r.attendance_status
FROM Registration r JOIN Student s USING (student_id) JOIN Event e USING (event_id)
ORDER BY r.registration_id DESC
"""
DEMO = {
    "register": ("RegisterStudent · eligible registration", "CALL RegisterStudent(24, 9)"),
    "capacity": ("Capacity trigger · full Hackathon",
                 "INSERT INTO Registration (student_id, event_id) VALUES (24, 1)"),
    "certificate": ("Certificate trigger · attended",
                    "INSERT INTO Certificate (registration_id, certificate_number) VALUES (13, 'DEMO-CERT')"),
    "ineligible": ("Certificate trigger · absent",
                   "INSERT INTO Certificate (registration_id, certificate_number) VALUES (17, 'DEMO-CERT')"),
    "report": ("GenerateEventReport · Hackathon", "CALL GenerateEventReport(1)"),
}


def options(sql):
    columns, rows = execute(sql)
    return [(row[columns[0]], row[columns[1]]) for row in rows]


def call(name, args):
    placeholders = ", ".join(["%s"] * len(args))
    with connection().cursor(buffered=True, dictionary=True) as cursor:
        cursor.execute(f"CALL {name}({placeholders})", args)
        columns, rows = cursor.column_names, cursor.fetchall()
        while cursor.nextset():
            if cursor.with_rows:
                cursor.fetchall()
        return columns, rows


def persist_student(form):
    values = tuple(form[key].strip() for key, _, _ in STUDENT_FIELDS)
    if not all(values):
        raise ValueError("Complete all student fields.")
    if form.get("id"):
        execute("""UPDATE Student SET usn=%s, student_name=%s, email=%s, semester=%s,
                   department_id=%s WHERE student_id=%s""", (*values, form["id"]))
    else:
        execute("""INSERT INTO Student (usn, student_name, email, semester, department_id)
                   VALUES (%s,%s,%s,%s,%s)""", values)


def persist_event(form):
    values = tuple(form[key].strip() for key, _, _ in EVENT_FIELDS)
    if not all(values):
        raise ValueError("Complete all event fields.")
    event_id = form.get("id")
    if event_id:
        execute("SELECT event_id FROM Event WHERE event_id=%s FOR UPDATE", (event_id,))
    _, venues = execute("SELECT capacity FROM Venue WHERE venue_id=%s FOR SHARE", (values[4],))
    if not venues or not 0 < int(values[5]) <= venues[0]["capacity"]:
        raise ValueError("Maximum participants must be between 1 and the venue capacity.")
    if event_id:
        _, rows = execute("SELECT COUNT(*) AS seats FROM Registration WHERE event_id=%s FOR SHARE", (event_id,))
        if int(values[5]) < rows[0]["seats"]:
            raise ValueError("Maximum participants cannot be below the current registration count.")
        execute("""UPDATE Event SET event_name=%s,event_type=%s,event_date=%s,department_id=%s,
                   venue_id=%s,max_participants=%s WHERE event_id=%s""", (*values, event_id))
    else:
        execute("""INSERT INTO Event (event_name,event_type,event_date,department_id,venue_id,max_participants)
                   VALUES (%s,%s,%s,%s,%s,%s)""", values)


def update_attendance(form):
    reg = (form["registration_id"],)
    execute("SELECT registration_id FROM Registration WHERE registration_id=%s FOR UPDATE", reg)
    _, issued = execute("SELECT certificate_id FROM Certificate WHERE registration_id=%s FOR SHARE", reg)
    if issued and form["attendance_status"] != "Present":
        raise ValueError("Attendance must remain Present after a certificate is issued.")
    execute("UPDATE Registration SET attendance_status=%s WHERE registration_id=%s",
            (form["attendance_status"], *reg))


def run_mongodb_demo():
    local_shell = ROOT / ".venv/bin/mongosh"
    shell = str(local_shell) if local_shell.is_file() else shutil.which("mongosh")
    if shell is None:
        return "MongoDB Shell is missing. Install mongosh and start the local MongoDB server.", ""
    try:
        run = subprocess.run(
            [shell, "--norc", "--quiet", "mongodb://127.0.0.1:27017/?serverSelectionTimeoutMS=3000",
             "--file", str(ROOT / "mongodb/demo.js")],
            cwd=ROOT, capture_output=True, text=True, timeout=12, check=False,
        )
    except subprocess.TimeoutExpired:
        return "MongoDB did not respond. Check that the local server is running on port 27017.", ""
    except OSError:
        return "The application could not start MongoDB Shell.", ""
    output = "\n".join(part.strip() for part in (run.stdout, run.stderr) if part.strip())
    if run.returncode:
        return "The MongoDB demo failed. Check the shell output below.", output
    return "MongoDB executed the demonstration successfully.", output


def message(error):
    if isinstance(error, ValueError):
        return str(error)
    messages = {
        1062: "The USN, registration or certificate already exists.",
        1451: "This record is referenced by another table and cannot be deleted.",
        1452: "The selected student, department, venue, event or registration no longer exists.",
        3819: "A value violates a database check constraint.",
        1213: "A concurrent change interrupted this transaction. Please try again.",
        1205: "The record is busy. Please try again.",
    }
    return error.msg if error.errno == 1644 else messages.get(error.errno, "MySQL could not complete the operation.")


@app.route("/")
def home():
    return redirect(url_for("page", name="dashboard"))


@app.route("/<name>", methods=["GET", "POST"])
def page(name):
    if name not in PAGES:
        abort(404)
    if request.method == "POST":
        if not session.get("token") or not secrets.compare_digest(session["token"], request.form.get("token", "")):
            abort(400)
        form = request.form
        action = form.get("action")
        if (name, action) == ("demo", "mongodb"):
            status, output = run_mongodb_demo()
            return render_template("page.html", name=name, pages=PAGES,
                                   demos=DEMO, query_examples=QUERY_EXAMPLES,
                                   mongo_status=status, mongo_output=output)
        try:
            if (name, action) == ("students", "delete"):
                execute("DELETE FROM Student WHERE student_id=%s", (form["id"],))
            elif (name, action) == ("students", "save"):
                persist_student(form)
            elif (name, action) == ("events", "save"):
                persist_event(form)
            elif (name, action) == ("registrations", "register"):
                call("RegisterStudent", (int(form["student_id"]), int(form["event_id"])))
            elif (name, action) == ("registrations", "attendance"):
                update_attendance(form)
            elif (name, action) == ("certificates", "issue"):
                number = form["certificate_number"].strip()
                if not number:
                    raise ValueError("Enter a certificate number.")
                execute("INSERT INTO Certificate (registration_id, certificate_number) VALUES (%s,%s)",
                        (form["registration_id"], number))
            else:
                abort(400)
            connection().commit()
            flash("Change saved in MySQL.", "success")
        except (Error, ValueError) as error:
            connection().rollback()
            flash(message(error), "error")
        return redirect(url_for("page", name=name))

    context = {"name": name, "pages": PAGES, "tables": TABLES}
    try:
        populate(name, context, request.args.get("partial") == "1")
    except Error as error:
        return render_template("unavailable.html", **context, detail=message(error)), 503
    if request.args.get("partial") == "1":
        return render_template("live.html", **context)
    if "token" not in session:
        session["token"] = secrets.token_hex(24)
    return render_template("page.html", **context)


def populate(name, ctx, partial):
    if name == "dashboard":
        labels = ("Students", "Events", "Registrations", "Certificates")
        _, rows = execute("""SELECT (SELECT COUNT(*) FROM Student) AS Students,
            (SELECT COUNT(*) FROM Event) AS Events, (SELECT COUNT(*) FROM Registration) AS Registrations,
            (SELECT COUNT(*) FROM Certificate) AS Certificates""")
        ctx["stats"] = [(label, rows[0][label]) for label in labels]
        ctx["data"] = execute(EVENT_LIST.format(filter="WHERE e.event_date >= CURRENT_DATE"))
        ctx["all_events"] = execute(EVENT_LIST.format(filter=""))
    elif name in ("students", "events"):
        is_student = name == "students"
        table, key = ("Student", "student_id") if is_student else ("Event", "event_id")
        ctx["row_key"] = key
        ctx["data"] = execute("""SELECT s.student_id,s.usn,s.student_name,s.email,s.semester,d.department_name
            FROM Student s JOIN Department d USING (department_id) ORDER BY s.usn"""
            if is_student else EVENT_LIST.format(filter=""))
        if not partial:
            ctx["fields"] = STUDENT_FIELDS if is_student else EVENT_FIELDS
            edit_id = request.args.get("edit", type=int)
            _, rows = execute(f"SELECT * FROM {table} WHERE {key}=%s", (edit_id,)) if edit_id else ((), [])
            if edit_id and not rows:
                abort(404)
            ctx["editing"] = rows[0] if rows else {}
            ctx["choices"] = {"department_id": options("SELECT department_id,department_name FROM Department ORDER BY department_name")}
            if not is_student:
                ctx["choices"]["venue_id"] = options("SELECT venue_id, CONCAT(venue_name, ' (', capacity, ')') FROM Venue ORDER BY venue_name")
    elif name == "registrations":
        ctx["data"] = execute(REG_LIST)
        if not partial:
            ctx["students"] = options("SELECT student_id, CONCAT(usn,' · ',student_name) FROM Student ORDER BY usn")
            ctx["events"] = options("SELECT event_id, event_name FROM Event ORDER BY event_date,event_name")
    elif name == "certificates":
        ctx["data"] = execute("""SELECT c.certificate_number,s.student_name,e.event_name,c.issue_date
            FROM Certificate c JOIN Registration r USING (registration_id)
            JOIN Student s USING (student_id) JOIN Event e USING (event_id) ORDER BY c.issue_date DESC, c.certificate_id DESC""")
        if not partial:
            ctx["registrations"] = options("""SELECT r.registration_id,
                CONCAT(s.student_name,' · ',e.event_name,' · ',r.attendance_status)
                FROM Registration r JOIN Student s USING (student_id) JOIN Event e USING (event_id)
                LEFT JOIN Certificate c USING (registration_id) WHERE c.certificate_id IS NULL
                ORDER BY r.registration_id""")
    elif name == "database":
        table = request.args.get("table", "Department")
        if table not in TABLES:
            abort(404)
        ctx.update(table=table, columns=execute(f"SHOW COLUMNS FROM `{table}`"),
                   keys=execute("""SELECT CONSTRAINT_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME,
                   REFERENCED_COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE
                   WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s
                   ORDER BY CONSTRAINT_NAME, ORDINAL_POSITION""", (table,)),
                   data=execute(f"SELECT * FROM `{table}` ORDER BY 1"))
    elif name == "queries":
        ctx["queries"] = QUERIES
        index = request.args.get("q", type=int)
        if index and 1 <= index <= len(QUERIES):
            selected = QUERIES[index - 1]
            ctx["selected_query"] = selected[0]
            ctx["data"] = execute(selected[2])
    elif name == "design":
        ctx["normalization"] = (ROOT / "docs/NORMALIZATION.md").read_text().split("\n\n")[1:]
    elif name == "demo":
        ctx["demos"] = DEMO
        ctx["query_examples"] = QUERY_EXAMPLES
        demo = request.args.get("example")
        ctx["selected_example"] = demo
        if demo in QUERY_EXAMPLES:
            ctx["selected"] = QUERY_EXAMPLES[demo]
            ctx["data"] = execute(ctx["selected"][1])
            ctx["result"] = "MySQL executed the query successfully."
        elif demo in DEMO:
            ctx["selected"] = DEMO[demo]
            try:
                if demo == "report":
                    ctx["data"] = call("GenerateEventReport", (1,))
                elif demo == "register":
                    _, rows = call("RegisterStudent", (24, 9))
                    ctx["data"] = execute("SELECT * FROM Registration WHERE registration_id=%s",
                                          (rows[0]["registration_id"],))
                else:
                    execute(ctx["selected"][1])
                    ctx["data"] = execute("SELECT * FROM Certificate WHERE certificate_number='DEMO-CERT'")
                ctx["result"] = "MySQL executed the statement successfully."
            except Error as error:
                ctx["result"] = f"MySQL {error.errno} ({error.sqlstate}) · {error.msg}"
            finally:
                connection().rollback()
