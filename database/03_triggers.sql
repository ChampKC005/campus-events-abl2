USE college_event_db;
DELIMITER //
CREATE TRIGGER CheckEventCapacity BEFORE INSERT ON Registration
FOR EACH ROW
BEGIN
  DECLARE seat_limit INT;
  DECLARE seats_taken INT;
  SELECT LEAST(e.max_participants, v.capacity) INTO seat_limit
  FROM Event e JOIN Venue v ON v.venue_id = e.venue_id
  WHERE e.event_id = NEW.event_id FOR UPDATE OF e;
  IF seat_limit IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Event does not exist.';
  END IF;
  SELECT COUNT(*) INTO seats_taken FROM Registration
  WHERE event_id = NEW.event_id FOR SHARE;
  IF seats_taken >= seat_limit THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Event is full.';
  END IF;
END//
CREATE TRIGGER CheckCertificateAttendance BEFORE INSERT ON Certificate
FOR EACH ROW
BEGIN
  DECLARE status_at_issue VARCHAR(8);
  SELECT attendance_status INTO status_at_issue FROM Registration
  WHERE registration_id = NEW.registration_id FOR UPDATE;
  IF status_at_issue IS NULL OR status_at_issue <> 'Present' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Certificate requires a present registration.';
  END IF;
END//
DELIMITER ;
