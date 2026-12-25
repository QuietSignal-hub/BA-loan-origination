# Jira backlog import

> **Summary.** `backlog_import.csv` contains **8 epics and 44 user stories** (234 story points), generated from
> `scripts/delivery_backlog.py` by `scripts/10_build_delivery_artifacts.py`. Each story's description holds the user
> story, Given/When/Then acceptance criteria, traceability to the BRD (FR / NFR / BRULE / DR) and its UAT test cases.
> Import it into a free Jira Cloud Scrum project and take screenshots of the backlog and board for the portfolio.

## Columns

| CSV column | Map to Jira field | Notes |
|---|---|---|
| Issue ID | Issue ID | Temporary IDs for linking within the file (epics 1–8, stories 100+) |
| Issue Type | Issue Type | Epic or Story |
| Summary | Summary | Starts with the EP-/US- ID so it matches the documents |
| Description | Description | Jira wiki markup (headings, numbered acceptance criteria) |
| Priority | Priority | Must = High, Should = Medium, Could = Low |
| Story Points | Story point estimate | Fibonacci |
| Parent ID | Parent | Links each story to its epic (uses the Issue ID of the epic) |
| Epic Name | Epic Name | Only needed in older company-managed projects; otherwise ignore |
| Fix Version | Fix versions | R1, R2, R3 (create these versions first, see below) |
| Labels (×5) | Labels | Story ID, `moscow-…`, release, planned sprint, epic |

## Steps (Jira Cloud, free plan)

1. Create a **Scrum** project, for example key `MCF`, named "Loan Origination Improvement".
2. In the project, open **Releases** and create versions `R1`, `R2`, `R3`.
3. Go to **Settings (⚙) → System → External system import → CSV**, or in a team-managed project use
   **⋯ → Import work items from CSV**. Choose `backlog_import.csv` and set the file encoding to UTF-8.
4. Map the columns as in the table above. If **Parent** is not offered, import the epics first (filter the file on
   Issue Type = Epic), then the stories with an **Epic Link** column containing the epic name.
5. After import, create sprints 1 to 11 on the backlog and drag the stories by their `sprint-NN` label,
   following the sprint plan in [`docs/09_user_stories_backlog.md`](../docs/09_user_stories_backlog.md).
6. Screenshots for the README: the **backlog** grouped by epic, the **board** for Sprint 1, and one **story
   detail** showing the acceptance criteria. Save them in `jira/screenshots/`.

## Regenerate

```bash
.venv/bin/python scripts/10_build_delivery_artifacts.py
```

The script stops with an error if any requirement loses its story or test case coverage, or if a sprint is
over capacity.
