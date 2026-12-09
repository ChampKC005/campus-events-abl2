# ABL II compliance and estimated marks

| Faculty requirement | Implementation and evidence |
|---|---|
| Batch of four | Four fillable team rows on the report cover. The team submits its verified names and USNs. |
| At least six relations | Seven InnoDB tables in `database/01_schema.sql`. Exact counts verified in `evidence/tests.txt`. |
| 1:1, 1:N and M:N cardinalities | Two optional 1:1 links, five 1:N links and Student–Event M:N through Registration. ER and separate schema diagrams in `diagrams/`. |
| Six to ten complex queries involving two to three relations | Ten queries in `database/05_queries.sql`. Full outputs in the SQL reference and TSV. Tests verify row counts. |
| At least two triggers | CheckEventCapacity and CheckCertificateAttendance. Successful and rejected examples appear in `evidence/mysql-verification.txt`. |
| At least two procedures | RegisterStudent and GenerateEventReport. CALL outputs and tests show success, duplicates and report totals. |
| Report includes problem, ER and schema diagrams and normalization through 2NF | The report includes all four and documents 3NF as well. |
| Practical demonstration and viva | Nine server-rendered pages, live MySQL tests, screenshots, nine-minute demo guide and 32 questions. Team performance remains to be assessed. |

| Rubric criterion | Estimate | Basis |
|---|---:|---|
| Database design and logic | 5/5 | Normalized design, enforced key constraints, optional 1:1 participation, M:N bridge and a verified concurrent last-seat case. |
| SQL implementation and accuracy | 5/5 | Ten executed queries, tied maxima and zero-registration cases, both routines, trigger failures and a measured execution plan. |
| Documentation and report | 4/5 | Complete report, result evidence and figures. Includes an indexed execution plan with no comparative benchmark. |
| Technical viva | 3/5 conditional | The guide supports a proficient explanation. Live delivery and follow-up questions determine this score. |
| **Estimated total** | **17/20 conditional** | **14/15** for the submitted design, SQL and report, plus a provisional **3/5** viva. |

Submitter action is limited to filling the four team rows and demonstrating the project. The instructor determines the actual marks.
