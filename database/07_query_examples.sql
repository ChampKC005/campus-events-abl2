USE college_event_db;

-- Simple query: Find events with at least 20 seats.
SELECT event_name, max_participants
FROM Event
WHERE max_participants >= 20
ORDER BY max_participants DESC, event_name;

-- Nested query: Find events with an above-average seat limit.
SELECT event_name, max_participants
FROM Event
WHERE max_participants > (SELECT AVG(max_participants) FROM Event)
ORDER BY max_participants DESC, event_name;

-- Correlated query: Find students who have never registered.
SELECT s.usn, s.student_name
FROM Student s
WHERE NOT EXISTS (
  SELECT 1 FROM Registration r WHERE r.student_id = s.student_id
)
ORDER BY s.usn;
