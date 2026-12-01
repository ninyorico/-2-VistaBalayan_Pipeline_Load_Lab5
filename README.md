# VistaBalayan Tourism Data Analytics and Decision Support Pipeline

## Overview

The **VistaBalayan Tourism Data Analytics and Decision Support Pipeline** is designed to collect, extract, validate, transform, process, and analyze tourism data from the VistaBalayan Tourism System.

The pipeline processes tourism records such as **establishment information, visitor reports, accommodation reports, and room occupancy details**. The source data is stored in the VistaBalayan **PostgreSQL database**, while **Python** is used to retrieve tourism records for batch processing.

The pipeline follows the **Extract, Transform, and Load (ETL)** approach, which consists of three main stages.

```text
VistaBalayan Tourism System
          |
          v
   PostgreSQL Database
          |
          v
   1. Data Extraction
      (Completed)
          |
          v
   2. Data Transformation
      (Implemented)
          |
          v
   3. Data Loading
          |
          v
   Processed Data Storage
```

> **Current Progress:** The Data Extraction stage has been completed. The project is currently focused on **Stage 2: Data Transformation**, which involves cleaning, standardizing, validating, and preparing the extracted tourism records for loading into the designated processed-data storage.

---


## Pipeline Stages

### Stage 1 — Data Extraction

The Data Extraction stage retrieves tourism records from the VistaBalayan PostgreSQL database using Python batch processing.

The current extraction scope includes:

- `establishments`
- `visitor_reports`
- `accommodation_reports`
- `room_occupancy_details`

The extracted data undergoes initial validation to verify the source connection, required tables and columns, identifiers, relationships, record counts, and extraction status.

**Status:** ✅ Completed

**Documentation:** `documentation/data-extraction.md`

The verified PostgreSQL source contract is versioned in:

- `documentation/source_schema.csv`
- `documentation/source_constraints.csv`

Validate a read-only extracted handover with:

```powershell
py main.py validate-source-schema --raw-dir pipeline/raw
```

---

### Stage 2 — Data Transformation

The Data Transformation stage processes the extracted tourism data and prepares it for succeeding analytical operations.

Planned activities include:

- Data cleaning
- Data standardization
- Data type handling
- Data integration
- Data aggregation
- Validation of transformed records

**Status:** ✅ Implemented

**Documentation:** `documentation/data-transformation.md`

---
### Stage 3 — Data Loading

The Data Loading stage transfers validated and transformed tourism data into the designated processed-data storage.

This stage ensures that processed records are stored in an organized and consistent structure suitable for subsequent data retrieval, analysis, and reporting.

The implemented activities include:

- Preparing the target tables and storage structure.
- Loading transformed tourism records into the designated processed-data database.
- Maintaining relationships and identifiers across related records.
- Validating the loaded data against the transformed dataset.
- Recording loading results, including record counts and processing status.
- Handling loading errors and preventing unintended duplicate records where applicable.

The loading procedures and validation rules are documented in `documentation/load/data-load.md` and `documentation/load/transactional-load-contract.md`.

### Best-performing-month summary

The final Load transaction also persists a `performance_summary` table in SQLite. It records the global best month by visitor total and by weighted occupancy. Query the durable result with:

```sql
SELECT metric_name, report_year, report_month, metric_value
FROM performance_summary
ORDER BY metric_name;
```

The summary is committed together with the source tables, so a successful source load cannot exist without its corresponding analytical summary.

**Status:** ✅ Implemented

**Documentation:** `documentation/load/data-load.md` and `documentation/load/transactional-load-contract.md`

---

## Stage 3 Lab 5 loader

The private Lab 5 repository includes a dependency-free SQLite implementation of the Stage 3 batch contract. It consumes only approved transformed CSVs and a handover JSON file:

```powershell
py main.py load `
  --input-dir pipeline/transformed `
  --handover pipeline/transformed/handover.json `
  --target pipeline/loaded/vistabalayan_reporting.sqlite `
  --log-dir documentation/load/logs
```

The loader validates approval, file completeness, record counts, keys, and relationships before opening one transaction. It loads parent tables before child tables, upserts by the transformed primary key, rolls back on failure, writes load metadata, and rejects a previously successful batch ID. Use `pipeline/transformed/handover.example.json` as the metadata shape; do not copy it as a production handover without replacing its values.

The loader is intentionally SQLite-based for lab/CI reproducibility. A PostgreSQL adapter may reuse the same handover, audit, acceptance, and reconciliation contract.

---






## Retention and authorized operations

Retention is controlled by `documentation/load/retention-policy.json`. The policy defines log retention, audit retention, investigation holds, archive-before-delete behavior, protected directories, and authorized operators.

Preview expired artifacts without changing files:

```powershell
py main.py retention --root . --policy documentation/load/retention-policy.json --days 30
```

Apply deletion only as an authorized operator. The command archives each artifact before deletion and writes the result to the console; use `lab-admin` or `etl-operator` from the policy allowlist:

```powershell
py main.py retention --root . --policy documentation/load/retention-policy.json --operator lab-admin --apply
```

The default is a dry run. Deletion is refused for an operator not listed in the policy. Do not delete artifacts while an investigation hold is active.
