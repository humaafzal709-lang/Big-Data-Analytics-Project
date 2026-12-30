# Global Superstore Big Data Analytics Project

**Student:** Zil-e-Huma Afzal · BS Data Science, Semester 7, Group A · Reg. 235302079 · Institute of Management Sciences

This repository gathers the project notebook, Hadoop/Spark scripts, part-wise working outputs, project report and evidence review package for the Global Superstore analysis.

## Main deliverables

- `submission/Global_Superstore_Accumulated_Submission_Working.pdf` — accumulated working report and screenshot review.
- `notebooks/Part1_GlobalSuperstore.ipynb` — Part 1 Pandas/Spark analysis notebook.
- `src/` — local ETL, Spark analysis, update, streaming, quality checks and shell launchers.
- `Part1_Review_Package/evidence/` — screenshot review copies, with provenance described in `Part1_Review_Package/Evidence_Index.md`.
- `Remaining_Work/part2` through `Remaining_Work/part8` — part-wise outputs, SQL examples, quality checks, dashboard prep, report and poster materials.
- `inputs/` — supplied Superstore spreadsheet exports and the 10.9 MB CSV used for this project.
- `docs/data_dictionary.md` and `sql/bigquery_global_superstore.sql` — field reference and a BigQuery SQL draft.

## Run locally

The Hadoop/Spark work was developed in Ubuntu on WSL. Install Java, Hadoop, Python dependencies and Spark/PySpark first. From the WSL project directory, adapt the paths in `src/` to your local HDFS setup. The notebook expects the dataset in HDFS at `/user/zil-e-huma/global_superstore.csv` as shown in its setup cells.

The BigQuery file is a query draft and was not run against a Google Cloud project. Replace the table placeholder with a table you own before execution. No cloud credentials are stored here.

## Submission status and evidence limits

This is a working project repository, not proof that every instructor deliverable is complete. No `.pbix` file or verified BigQuery execution artifact was present in the supplied workspace. The Part 1 evidence index labels screenshots as review copies from chat and does not verify them as original, unedited screenshot-tool files. Do not describe them as verified originals. Review `Remaining_Work/Submission_Contents_and_Gaps.md` and `Remaining_Work/Submission_Status_by_Part.md` before submitting.
