-- Use mysql --force to continue past the intentional trigger errors.
USE college_event_db;
SELECT VERSION() AS mysql_version;
SHOW TABLES;
SHOW TRIGGERS;
SHOW PROCEDURE STATUS WHERE Db = DATABASE();

START TRANSACTION;
INSERT INTO Registration (student_id, event_id) VALUES (24, 9);
SELECT * FROM Registration WHERE student_id = 24 AND event_id = 9;
INSERT INTO Registration (student_id, event_id) VALUES (24, 1);
ROLLBACK;

START TRANSACTION;
INSERT INTO Certificate (registration_id, certificate_number) VALUES (13, 'DEMO-CERT');
SELECT * FROM Certificate WHERE certificate_number = 'DEMO-CERT';
INSERT INTO Certificate (registration_id, certificate_number) VALUES (17, 'DEMO-ABSENT');
ROLLBACK;

START TRANSACTION;
CALL RegisterStudent(24, 9);
CALL RegisterStudent(24, 9);
CALL GenerateEventReport(1);
ROLLBACK;

EXPLAIN SELECT DISTINCT student_id FROM Registration WHERE event_id = 1;
