CREATE DATABASE college_event_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE college_event_db;

CREATE TABLE Department (
  department_id INT AUTO_INCREMENT PRIMARY KEY,
  department_name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE Student (
  student_id INT AUTO_INCREMENT PRIMARY KEY,
  usn VARCHAR(16) NOT NULL UNIQUE,
  student_name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL,
  semester TINYINT NOT NULL CHECK (semester BETWEEN 1 AND 8),
  department_id INT NOT NULL,
  FOREIGN KEY (department_id) REFERENCES Department(department_id)
) ENGINE=InnoDB;

CREATE TABLE Student_Profile (
  student_id INT PRIMARY KEY,
  phone_number VARCHAR(20) NOT NULL,
  date_of_birth DATE NOT NULL,
  address VARCHAR(200) NOT NULL,
  FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE Venue (
  venue_id INT AUTO_INCREMENT PRIMARY KEY,
  venue_name VARCHAR(100) NOT NULL,
  location VARCHAR(100) NOT NULL,
  capacity INT NOT NULL CHECK (capacity > 0)
) ENGINE=InnoDB;

CREATE TABLE Event (
  event_id INT AUTO_INCREMENT PRIMARY KEY,
  event_name VARCHAR(100) NOT NULL,
  event_type VARCHAR(50) NOT NULL,
  event_date DATE NOT NULL,
  department_id INT NOT NULL,
  venue_id INT NOT NULL,
  max_participants INT NOT NULL CHECK (max_participants > 0),
  FOREIGN KEY (department_id) REFERENCES Department(department_id),
  FOREIGN KEY (venue_id) REFERENCES Venue(venue_id)
) ENGINE=InnoDB;

CREATE TABLE Registration (
  registration_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  event_id INT NOT NULL,
  registration_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  attendance_status VARCHAR(8) NOT NULL DEFAULT 'Pending',
  UNIQUE (student_id, event_id),
  CHECK (attendance_status IN ('Pending', 'Present', 'Absent')),
  FOREIGN KEY (student_id) REFERENCES Student(student_id),
  FOREIGN KEY (event_id) REFERENCES Event(event_id)
) ENGINE=InnoDB;

CREATE TABLE Certificate (
  certificate_id INT AUTO_INCREMENT PRIMARY KEY,
  registration_id INT NOT NULL UNIQUE,
  certificate_number VARCHAR(36) NOT NULL UNIQUE,
  issue_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  FOREIGN KEY (registration_id) REFERENCES Registration(registration_id)
) ENGINE=InnoDB;
