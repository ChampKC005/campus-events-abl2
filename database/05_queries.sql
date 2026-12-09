-- 1. Who registered for each event?
SELECT e.event_name, e.event_date, s.usn, s.student_name
FROM Registration r JOIN Event e USING (event_id)
JOIN Student s USING (student_id)
ORDER BY e.event_date, e.event_name, s.usn;

-- 2. Which students registered for more than two events?
SELECT s.usn, s.student_name, COUNT(*) AS events
FROM Student s JOIN Registration r USING (student_id)
GROUP BY s.student_id HAVING COUNT(*) > 2
ORDER BY events DESC, s.usn;

-- 3. How many events did each department organize?
SELECT d.department_name, COUNT(e.event_id) AS events
FROM Department d LEFT JOIN Event e USING (department_id)
GROUP BY d.department_id ORDER BY events DESC, d.department_name;

-- 4. Which events share the largest registration count?
WITH totals AS (
  SELECT e.event_id, e.event_name, COUNT(r.registration_id) AS registrations
  FROM Event e LEFT JOIN Registration r USING (event_id) GROUP BY e.event_id
)
SELECT event_name, registrations FROM totals
WHERE registrations = (SELECT MAX(registrations) FROM totals)
ORDER BY event_name;

-- 5. Which students have never registered?
SELECT s.usn, s.student_name FROM Student s
WHERE NOT EXISTS (
  SELECT 1 FROM Registration r WHERE r.student_id = s.student_id
) ORDER BY s.usn;

-- 6. How many seats remain at each event?
SELECT e.event_name, e.max_participants AS capacity,
       COUNT(r.registration_id) AS registrations,
       e.max_participants - COUNT(r.registration_id) AS remaining_seats
FROM Event e LEFT JOIN Registration r USING (event_id)
GROUP BY e.event_id ORDER BY remaining_seats DESC, e.event_name;

-- 7. Which students received certificates?
SELECT s.usn, s.student_name, c.certificate_number, c.issue_date
FROM Student s JOIN Registration r USING (student_id)
JOIN Certificate c USING (registration_id) ORDER BY c.certificate_number;

-- 8. Which events exceed the mean registration count?
WITH totals AS (
  SELECT e.event_id, e.event_name, COUNT(r.registration_id) AS registrations
  FROM Event e LEFT JOIN Registration r USING (event_id) GROUP BY e.event_id
)
SELECT event_name, registrations FROM totals
WHERE registrations > (SELECT AVG(registrations) FROM totals)
ORDER BY registrations DESC, event_name;

-- 9. How many distinct students participated from each department?
SELECT d.department_name, COUNT(DISTINCT r.student_id) AS students,
       COUNT(r.registration_id) AS registrations
FROM Department d LEFT JOIN Student s USING (department_id)
LEFT JOIN Registration r USING (student_id)
GROUP BY d.department_id ORDER BY students DESC, d.department_name;

-- 10. Who still needs a certificate for a present registration?
SELECT s.usn, s.student_name, r.event_id, r.registration_id
FROM Student s JOIN Registration r USING (student_id)
WHERE r.attendance_status = 'Present' AND NOT EXISTS (
  SELECT 1 FROM Certificate c WHERE c.registration_id = r.registration_id
) ORDER BY s.usn, r.event_id;
