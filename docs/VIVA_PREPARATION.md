# Campus Events viva questions

1. **What problem does this system solve?** It records who registers, who attends and who earns a certificate, and it reports remaining places for each event.
2. **What are the relations?** Department, Student, Student_Profile, Venue, Event, Registration and Certificate.
3. **Why is a profile optional?** A Student has zero or one Student_Profile. The profile must reference exactly one Student because student_id is its PK and FK.
4. **How does Certificate implement 1:1?** Its registration_id is required and unique. Each certificate has one registration, while a registration can lack a certificate.
5. **Give two 1:N examples.** One Department can own many students, and one Venue can host many events. Each student has one department and each event uses one venue.
6. **Where is the M:N association?** Student and Event connect through Registration. Each registration links exactly one student and one event.
7. **Why keep a registration ID?** It gives Certificate a single-column FK and makes attendance edits easy to address.
8. **What are Registration’s candidate keys?** registration_id and the pair (student_id, event_id).
9. **Which student attributes identify a row?** Both student_id and usn are candidate keys. The schema uses student_id as its primary key.
10. **Give a functional dependency.** Student ID determines USN, name, email, semester and department ID.
11. **What did 1NF change?** It flattened a repeating group of events into one row per student–event pair with atomic attributes.
12. **What partial dependency did 2NF remove?** Event name depends only on event_id. Student name depends only on the student identifier.
13. **What transitive dependency did 3NF remove?** Student ID determines department ID, which determines department name. Department now stores the name.
14. **Give a deletion anomaly from the raw roster.** Removing the only registration for an event could erase the event’s only row. Event now exists independently.
15. **Which deletes are restricted?** MySQL refuses to delete a student referenced by Registration. An unregistered student can be deleted and their profile cascades.
16. **Why LEFT JOIN in the event totals query?** It retains events with zero registrations. An inner join would exclude them.
17. **Why count registration_id instead of COUNT(*)?** A left join produces a placeholder row with NULL registration columns. COUNT(registration_id) excludes that row.
18. **How does query 4 handle ties?** It computes counts once in a CTE and retains every event whose count equals the maximum.
19. **What makes query 5 correlated?** Its NOT EXISTS subquery reads the outer Student row’s ID when checking Registration.
20. **Why use HAVING in query 2?** It filters groups after computing their registration counts.
21. **Does query 8 include empty events in its mean?** Yes. The CTE keeps them with a zero count before AVG runs.
22. **Why count distinct student IDs in query 9?** A student may register multiple times. Distinct IDs measure people while the second count measures registrations.
23. **When does CheckEventCapacity run?** Before each Registration insert. It compares current registrations with the lower of the event limit and venue capacity.
24. **Why does the trigger lock the Event row?** Competing inserts for the same event serialize on that row. FOR SHARE reads the current registrations even if the transaction previously took a snapshot.
25. **What does SQLSTATE 45000 mean here?** The trigger or procedure signaled a project-specific business rule error.
26. **Why does the certificate trigger lock the registration?** It keeps attendance stable while checking eligibility and inserting the certificate.
27. **How does RegisterStudent handle duplicates?** A composite UNIQUE constraint rejects the duplicate, and the procedure converts error 1062 into a readable message. A full event can fail the earlier BEFORE INSERT capacity check first.
28. **Why does GenerateEventReport avoid double counting?** Each registration joins to at most one certificate, as enforced by the unique FK.
29. **Where are transactions committed?** Flask commits after a successful write and rolls back on error. The database demonstration rolls back even successful temporary writes.
30. **How do terminal writes appear on the website?** Live pages refetch direct MySQL results every five seconds. The Refresh button reloads both table data and form options.
31. **How are SQL values protected?** Flask passes user-supplied values as parameters and the explorer exposes only built-in queries and allowlisted table names.
32. **Which index did EXPLAIN choose for filtering registrations by event?** MySQL used the event_id index with ref access. EXPLAIN estimated eight rows for event 1 in the captured plan.
