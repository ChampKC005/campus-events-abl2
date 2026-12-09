USE college_event_db;
DELIMITER //
CREATE PROCEDURE RegisterStudent(IN p_student INT, IN p_event INT)
BEGIN
  DECLARE EXIT HANDLER FOR 1062
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Student is already registered for this event.';
  INSERT INTO Registration (student_id, event_id) VALUES (p_student, p_event);
  SELECT LAST_INSERT_ID() AS registration_id;
END//
CREATE PROCEDURE GenerateEventReport(IN p_event INT)
READS SQL DATA
BEGIN
  SELECT e.event_name, e.event_date, e.max_participants AS capacity,
    COUNT(r.registration_id) AS registrations,
    e.max_participants - COUNT(r.registration_id) AS remaining_seats,
    COUNT(CASE WHEN r.attendance_status = 'Present' THEN 1 END) AS attendees,
    COUNT(c.certificate_id) AS certificates
  FROM Event e
  LEFT JOIN Registration r ON r.event_id = e.event_id
  LEFT JOIN Certificate c ON c.registration_id = r.registration_id
  WHERE e.event_id = p_event
  GROUP BY e.event_id;
END//
DELIMITER ;
