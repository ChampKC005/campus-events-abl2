# Normalization

UNF. Consider a roster containing Student(USN, name, email, semester, department ID and name, profile details) with a repeating Events group. Each event entry contains its event ID, venue, organizer, registration date, attendance, and any certificate. One student row may contain several event entries.

1NF. Flatten the repeating group to one row per student–event pair with atomic values. (USN, event ID) uniquely identifies each roster row. USN determines student attributes and profile details. Event ID determines event attributes and venue and organizer IDs. The complete pair determines registration date and attendance.

2NF. Separate student and event facts to remove dependencies on only one part of the pair. Put the pair and pair-dependent facts in Registration. Its surrogate registration ID and unique (student ID, event ID) are candidate keys. Students and events can now exist before anyone registers.

3NF. Move department names to Department and venue details to Venue. Student ID determines department ID, which determines department name. Event ID determines venue ID, which determines location and capacity. Model optional profile facts with the student PK as an FK. Store optional certificate facts separately with distinct candidate keys, including registration ID. Final relations are Department, Student, Student_Profile, Venue, Event, Registration and Certificate.

Anomalies. Inserting a venue previously required an event entry. Deleting the last registration could erase the only copy of an event’s facts. Renaming a department in a flattened roster required editing multiple cells. Dedicated relations store each fact independently.
