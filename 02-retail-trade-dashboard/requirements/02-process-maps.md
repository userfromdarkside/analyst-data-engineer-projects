# Process maps: monthly retail reporting

Both maps describe the hypothetical client in the [business requirements](01-business-requirements.md).

## As-is: manual monthly pack

```mermaid
flowchart TD
    A[ABS publishes monthly Retail Trade] --> B[Analyst downloads several spreadsheets]
    B --> C[Copy and paste new month into Excel workbook]
    C --> D[Update formulas and pivot tables on each tab]
    D --> E{Totals look right?}
    E -- No --> F[Search tabs for the broken formula]
    F --> D
    E -- Yes --> G[Paste charts into slide pack]
    G --> H[Email pack to leasing managers]
    H --> I{Manager has a follow-up question?}
    I -- Yes --> J[Analyst builds a one-off cut]
    J --> H
    I -- No --> K[Done until next month]
```

### Pain points

| # | Pain point | Effect | Addressed by |
|---|---|---|---|
| 1 | Copy and paste between files | About a day of analyst time each month; risk of pasting into the wrong rows | FR-10 |
| 2 | Growth formulas differ between tabs | Two managers can quote different growth rates for the same category | KPI definitions, OBJ-3 |
| 3 | Totals are checked by eye | Errors are found by managers, after the pack is sent | NFR-03, automated tests |
| 4 | Every follow-up question goes back to the analyst | Managers wait; the analyst is interrupted | FR-01 to FR-07 |
| 5 | Unpublished series are left blank or filled by guesswork | Partial totals are read as full totals | FR-08 |

## To-be: automated refresh and self-service

```mermaid
flowchart TD
    A[ABS publishes monthly Retail Trade] --> B[Analyst runs download script]
    B --> C[Build script cleans data and calculates KPIs]
    C --> D{Validation and tests pass?}
    D -- No --> E[Build stops with the failing check named]
    E --> F[Analyst fixes the cause]
    F --> C
    D -- Yes --> G[Dashboard files published]
    G --> H[Leasing managers filter by state and industry themselves]
    H --> I{Question outside the dashboard?}
    I -- Yes --> J[Logged as a change request for the next release]
    I -- No --> K[Done until next month]
```

### What changes

| Step | As-is | To-be |
|---|---|---|
| Getting the data | Manual download of several files | One script |
| Calculating figures | Formulas spread across tabs | One build script, one definition per KPI |
| Checking | By eye | 25 automated tests |
| Answering questions | Analyst builds each cut | Manager uses filters |
| Handling gaps | Inconsistent | Flagged on screen, never estimated |
