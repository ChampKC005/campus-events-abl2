# Campus Events demonstration

For the updated six-topic format and the four-person speaking order, use the [revised DBMS demo guide](REVISED_DEMO_TOPICS.md).

Allow approximately nine minutes. The four presenters can divide the demo into the four sections below. Use the provided sample data because the demonstration SQL refers to specific seed IDs.

## 1. Design and environment (2 minutes)

If the daemon is stopped, run `brew services start mysql@8.4`. Open the database terminal.

```zsh
cd ~/Desktop/DBMS
mysql -uroot
```

```sql
SHOW DATABASES;
USE college_event_db;
SHOW TABLES;
DESCRIBE Student;
DESCRIBE Student_Profile;
DESCRIBE Registration;
SHOW CREATE TABLE Certificate\G
SELECT * FROM Student ORDER BY student_id LIMIT 5;
SELECT * FROM Event ORDER BY event_id;
```

Show the ER and relational diagrams on Database Design. Explain why a student may have zero or one profile, while each profile must reference one student. Point out the registration composite unique key and explain how it resolves the student–event M:N relationship.

## 2. Queries and database rules (2½ minutes)

Paste an individual query such as Q5 or Q8 from the reference PDF. Q5 is short enough to type live.

```sql
SELECT s.usn, s.student_name FROM Student s
WHERE NOT EXISTS (
  SELECT 1 FROM Registration r WHERE r.student_id = s.student_id
) ORDER BY s.usn;
SHOW TRIGGERS\G
SHOW PROCEDURE STATUS WHERE Db = DATABASE();
CALL GenerateEventReport(1);
START TRANSACTION;
CALL RegisterStudent(24,9);
CALL RegisterStudent(24,9);
INSERT INTO Registration (student_id,event_id) VALUES (24,1);
ROLLBACK;
START TRANSACTION;
INSERT INTO Certificate (registration_id,certificate_number) VALUES (13,'VIVA-OK');
SELECT * FROM Certificate WHERE certificate_number='VIVA-OK';
INSERT INTO Certificate (registration_id,certificate_number) VALUES (17,'VIVA-NO');
ROLLBACK;
```

The duplicate, full event, and ineligible certificate produce expected errors. The two transactions leave no demo rows.

## 3. Live app and synchronization (3 minutes)

If Campus Events is already open on port 5000, use that running server. Otherwise, start it in a second terminal:

```zsh
cd ~/Desktop/DBMS
.venv/bin/python -m flask --app app run --host 127.0.0.1 --port 5000
```

Open [Students](http://127.0.0.1:5000/students). Add USN `VIVA027`, name `Viva Demo`, email `viva@example.test`, semester 5, and any department. Check the row and update its name in MySQL with autocommit enabled.

```sql
SELECT student_id, usn, student_name FROM Student WHERE usn='VIVA027';
UPDATE Student SET student_name='Terminal Edit' WHERE usn='VIVA027';
```

Watch the new name appear within a polling interval or click Refresh. Use the Students page to delete the demo row, then repeat the SELECT. Show additional examples without saving changes via DBMS Demonstration.

## 4. Verification and close (1½ minutes)

Open the query explorer and execute query 6. Show the full Hackathon row and the empty Bridge Model Workshop row. Explain that the event-row lock serializes inserts for the last seat, and that the count is a locking read. Open the captured test evidence to show the two-session result. Finish with the normalization example and team members’ contributions.
