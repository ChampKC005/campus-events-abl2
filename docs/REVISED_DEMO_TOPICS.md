# Six DBMS demo topics

Keep MySQL and the Flask app running. Open [DBMS Demonstration](http://127.0.0.1:5000/demo). The first five topics run against `college_event_db`. Click **Execute MongoDB demo** on the same page to run the document example in `campus_events_abl_demo`. Start the local MongoDB server first.

| Topic | What to run | What to say |
|---|---|---|
| Simple query | Click **Simple query** | One SELECT filters events with a seat limit of at least 20. |
| Nested query | Click **Nested query** | The inner SELECT calculates one average seat limit. The outer query compares each event against it. The inner query uses no outer-row columns. |
| Correlated query | Click **Correlated query** | The inner query refers to the outer student's ID through `r.student_id = s.student_id`. NOT EXISTS returns students who have no matching registration. |
| Triggers | Click **Capacity trigger · full Hackathon** or either certificate trigger example | MySQL runs the trigger automatically on INSERT. The triggers enforce capacity and attendance eligibility. |
| Stored procedures | Click **RegisterStudent · eligible registration** and **GenerateEventReport · Hackathon** | A stored procedure runs when called explicitly. Show the new registration or the event summary returned by CALL. |
| MongoDB | Click **Execute MongoDB demo** | Each event is a document with an embedded venue object. A read finds the workshop and an aggregation subtracts registrations from capacity. |

## Present it with four people

Use the [class PowerPoint](Campus_Events_ABL2.pptx) for the click-by-click prompts and speaker notes.

1. **Slides 1–7.** Introduce the project and schema, then click **Simple query** and **Execute query**.
2. **Slide 8.** Click **Execute query** under both **Nested query** and **Correlated query**. Point out the outer alias `s` inside the correlated query.
3. **Slides 9–10.** Open **Triggers and procedures** and show a capacity or attendance rejection. Then click **RegisterStudent · eligible registration** and **GenerateEventReport · Hackathon**.
4. **Slide 11.** Click **MongoDB**, then **Execute MongoDB demo**. Show the embedded venue and the seat totals. If ma’am controls the mouse, explain the output after her click.

Keep slide 12 in reserve for questions about Query 6 in SQL Query Explorer.

## Terminal alternatives

From the repository root:

```sh
mysql -uroot --table < database/07_query_examples.sql
```

For trigger and procedure commands, use the [rollback examples](../database/06_verification.sql). They include deliberate trigger errors.

## MongoDB setup

Install MongoDB Community Server and MongoDB Shell, and start MongoDB locally. On this Apple Silicon Mac we verified the demo with Community Server 8.0.17 and mongosh 2.5.10. Follow the [official macOS instructions](https://www.mongodb.com/docs/manual/administration/install-community-macos/) or [Windows instructions](https://www.mongodb.com/docs/manual/tutorial/install-mongodb-on-windows/) on a new computer. Run this command from the repository root:

```sh
mongosh "mongodb://127.0.0.1:27017" --file mongodb/demo.js
```

The script upserts its two demo documents by ID, so it does not duplicate them when run again. Hackathon has 0 seats left, and Bridge Model Workshop has 21. The script checks both totals. The website continues to use MySQL for event registration.

- [Captured MySQL query results](../evidence/mysql-query-types.txt)
- [Captured MongoDB output](../evidence/mongodb-demo.txt)
