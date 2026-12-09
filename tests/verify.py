"""Integration checks against the seeded college_event_db. Run from the project root."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import uuid4

from mysql.connector import Error

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import PAGES, QUERIES, app
from db import connect


def run(db, sql, params=()):
    with db.cursor(buffered=True) as cursor:
        cursor.execute(sql, params)
        rows = cursor.fetchall() if cursor.with_rows else []
        while cursor.nextset():
            if cursor.with_rows:
                cursor.fetchall()
        return rows


def reject(db, sql, code, message=""):
    try:
        run(db, sql)
    except Error as error:
        assert error.errno == code and message in error.msg, error
        return f"{error.errno} ({error.sqlstate})"
    raise AssertionError(f"Expected MySQL rejection for {sql}")


def report(label):
    print(f"PASS {label}", flush=True)


def verify_database(db):
    assert len(run(db, "SHOW TABLES")) == 7
    expected = {"Department": 5, "Student": 24, "Student_Profile": 24, "Venue": 5,
                "Event": 9, "Registration": 45, "Certificate": 12}
    for table, count in expected.items():
        assert run(db, f"SELECT COUNT(*) FROM {table}")[0][0] == count, table
    report("Seven tables and exact seed counts")
    assert len(QUERIES) == 10
    expected_rows = [45, 8, 5, 2, 3, 9, 12, 4, 5, 4]
    observed = [len(run(db, query)) for _, _, query in QUERIES]
    assert observed == expected_rows, observed
    assert len(run(db, "SHOW TRIGGERS")) == 2
    report(f"Ten MySQL queries, result row counts {observed}")
    reject(db, "INSERT INTO Student_Profile VALUES (1,'00','2006-01-01','Demo')", 1062)
    reject(db, "INSERT INTO Student_Profile VALUES (999999,'00','2006-01-01','Demo')", 1452)
    reject(db, "INSERT INTO Student VALUES (999999,'BAD','Demo','p@example.test',9,1)", 3819)
    reject(db, "DELETE FROM Student WHERE student_id=1", 1451)
    reject(db, "INSERT INTO Certificate (registration_id, certificate_number) VALUES (1,'DEMO-DUP')", 1062)
    assert run(db, "SELECT COUNT(*) FROM Registration WHERE student_id=1")[0][0] > 1
    assert run(db, "SELECT COUNT(*) FROM Registration WHERE event_id=1")[0][0] == 8
    report("PK/FK/UNIQUE/CHECK constraints, both 1:1 relations and registration cardinalities")
    run(db, "INSERT INTO Registration (student_id, event_id) VALUES (24, 9)")
    reject(db, "INSERT INTO Registration (student_id, event_id) VALUES (23, 1)", 1644, "Event is full")
    reject(db, "INSERT INTO Registration (student_id, event_id) VALUES (999999, 9)", 1452)
    run(db, "INSERT INTO Certificate (registration_id, certificate_number) VALUES (13, 'TEST-CERT')")
    reject(db, "INSERT INTO Certificate (registration_id, certificate_number) VALUES (17, 'TEST-ABSENT')", 1644, "present registration")
    db.rollback()
    report("Both triggers accept eligible writes and reject invalid writes")
    assert run(db, "CALL RegisterStudent(24, 9)")[0][0] > 0
    reject(db, "CALL RegisterStudent(24, 9)", 1644, "already registered")
    assert run(db, "CALL GenerateEventReport(1)")[0][2:] == (8, 8, 0, 8, 8)
    db.rollback()
    report("Both procedures, aggregate totals and duplicate rejection")


def verify_concurrency(db):
    barrier = Barrier(2)
    run(db, """INSERT INTO Event (event_name,event_type,event_date,department_id,venue_id,max_participants)
               VALUES ('Verification Race','Technical','2027-02-01',1,1,1)""")
    event_id = run(db, "SELECT LAST_INSERT_ID()")[0][0]
    db.commit()

    def try_register(student):
        with connect() as worker:
            # Establish an old REPEATABLE READ snapshot before either write.
            run(worker, "SELECT COUNT(*) FROM Registration WHERE event_id=%s", (event_id,))
            barrier.wait(timeout=10)
            try:
                run(worker, "INSERT INTO Registration (student_id,event_id) VALUES (%s,%s)", (student, event_id))
                worker.commit()
                return "committed"
            except Error as error:
                assert error.errno == 1644 and "Event is full" in error.msg, error
                return "full"

    try:
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(try_register, (23, 24)))
        assert sorted(outcomes) == ["committed", "full"]
        assert run(db, "SELECT COUNT(*) FROM Registration WHERE event_id=%s", (event_id,))[0][0] == 1
    finally:
        run(db, "DELETE FROM Registration WHERE event_id=%s", (event_id,))
        run(db, "DELETE FROM Event WHERE event_id=%s", (event_id,))
        db.commit()
    report("Two concurrent stale-snapshot inserts for one seat: one committed, one rejected")


def verify_website(db):
    token = uuid4().hex[:10]
    usn = f"T{token}"
    with app.test_client() as client:
        for route in PAGES:
            assert client.get(f"/{route}").status_code == 200, route
        for number in range(1, 11):
            assert f"Query {number} results".encode() in client.get(f"/queries?q={number}").data
        query_examples = {
            "simple": b"Design Challenge",
            "nested": b"Paper Presentation",
            "correlated": b"DEMO26022",
        }
        for category, expected in query_examples.items():
            result = client.get(f"/demo?example={category}")
            assert result.status_code == 200 and expected in result.data, category
            assert b"MySQL executed the query successfully." in result.data, category
        assert b"mongodb/demo.js" in client.get("/demo").data
        for demo in ("register", "certificate", "capacity", "ineligible", "report"):
            expected = b"MySQL 1644" if demo in ("capacity", "ineligible") else b"executed the statement"
            assert expected in client.get(f"/demo?example={demo}").data, demo
        with client.session_transaction() as session:
            csrf = session["token"]

        def post(page, action, expected=b"Change saved in MySQL.", **fields):
            result = client.post(f"/{page}", data={"token": csrf, "action": action, **fields},
                                 follow_redirects=True)
            assert result.status_code == 200 and expected in result.data, result.data[:500]

        data = dict(usn=usn, student_name="Verification Student", email="verify@example.test",
                    semester=5, department_id=1)
        event = dict(event_name=f"Verification Event {token}", event_type="Technical",
                     event_date="2027-02-01", department_id=1, venue_id=1, max_participants=2)
        try:
            post("students", "save", **data)
            student = run(db, "SELECT student_id FROM Student WHERE usn=%s", (usn,))[0][0]
            data["student_name"] = "Edited Student"
            post("students", "save", id=student, **data)
            db.commit()
            assert run(db, "SELECT student_name FROM Student WHERE usn=%s", (usn,)) == [("Edited Student",)]
            run(db, "UPDATE Student SET student_name='Terminal Edit' WHERE usn=%s", (usn,))
            db.commit()
            assert b"Terminal Edit" in client.get("/students?partial=1").data
            post("events", "save", **event)
            event_id = run(db, "SELECT event_id FROM Event WHERE event_name=%s", (event["event_name"],))[0][0]
            event["max_participants"] = 3
            post("events", "save", id=event_id, **event)
            db.commit()
            assert run(db, "SELECT max_participants FROM Event WHERE event_id=%s", (event_id,)) == [(3,)]
            post("registrations", "register", student_id=student, event_id=event_id)
            post("registrations", "register", b"already registered", student_id=student, event_id=event_id)
            db.commit()
            reg = run(db, "SELECT registration_id FROM Registration WHERE student_id=%s AND event_id=%s", (student, event_id))[0][0]
            post("certificates", "issue", b"present registration", registration_id=reg, certificate_number=token)
            post("registrations", "attendance", registration_id=reg, attendance_status="Present")
            post("certificates", "issue", registration_id=reg, certificate_number=token)
            db.commit()
            assert run(db, "SELECT registration_id FROM Certificate WHERE certificate_number=%s", (token,)) == [(reg,)]
            post("registrations", "attendance", b"must remain Present", registration_id=reg, attendance_status="Absent")
            post("students", "delete", b"referenced by another table", id=student)
            run(db, "DELETE FROM Certificate WHERE certificate_number=%s", (token,))
            run(db, "DELETE FROM Registration WHERE registration_id=%s", (reg,))
            db.commit()
            post("students", "delete", id=student)
            assert not run(db, "SELECT student_id FROM Student WHERE usn=%s", (usn,))
        finally:
            db.rollback()
            run(db, "DELETE FROM Certificate WHERE certificate_number=%s", (token,))
            run(db, "DELETE r FROM Registration r JOIN Student s USING(student_id) WHERE s.usn=%s", (usn,))
            run(db, "DELETE FROM Student WHERE usn=%s", (usn,))
            run(db, "DELETE FROM Event WHERE event_name=%s", (event["event_name"],))
            db.commit()
    report("Nine Flask pages, query/demo controls, CRUD and synchronization in both directions")


if __name__ == "__main__":
    with connect() as db:
        verify_database(db)
        verify_concurrency(db)
        verify_website(db)
