# Project workflow and script guide

## What the project does

The project analyzes the Global Superstore order data. It explores and summarizes sales, joins returns, builds regression and return-classification models, simulates and processes dated batches in HDFS, checks data quality, and prepares local BI files and report materials.

```mermaid
flowchart LR
    A[Orders CSV] --> B[Part 2 analysis, SQL, joins and charts]
    R[Returns CSV] --> B
    B --> C[Local SQLite star schema]
    B --> D[Spark feature pipeline and models]
    D --> E[HDFS model outputs]
    A --> F[20 dated CSV batches]
    E --> G[HDFS Structured Streaming]
    F --> G
    G --> H[Windowed Parquet and predictions]
    B --> I[BI CSV, Excel and JSON extracts]
    S[2012 and 2013 Sheets exports] --> J[Prepared 5-column workbook]
    I --> K[Local HTML dashboard, DAX and Power Query drafts]
    J --> K
    B --> L[Working report, poster and slides]
    D --> L
    G --> L
```

## Main scripts

| Script | Purpose | Main outputs |
| --- | --- | --- |
| `build_remaining.py` | Uses pandas and SQLite for Part 2 tables, pivots, joins and SQL examples. Builds a clearly labelled synthetic text case study, a scikit-learn baseline, local batch-replay files, quality examples, and BI extracts. | `Remaining_Work/part2` through `part8/results.json`, including `part7/bi_sales.csv`, `bi_sample.xlsx` and `bi_sample.json`. |
| `local_etl.py` | Demonstrates a normalized fact and two lookup tables in SQLite. Replaces the full table twice, changes one quantity, verifies it, then restores the source. | `Remaining_Work/part3/local_warehouse.sqlite`, `etl_results.json`. This is not a BigQuery load. |
| `spark_remaining.py` | Reads orders and returns from HDFS, writes Spark aggregates and CSV/Parquet, trains the Spark regression and classification pipelines, cross-validates ElasticNet, saves and reloads models, and writes metrics and sample predictions. | HDFS `analytics_<BDA_RUN>` outputs and Part 4/6 result JSON files. |
| `spark_checks.py` | Compares a Python UDF with built-in Spark expressions, runs a SQL pivot, records plans and timings, and evaluates 12 data-quality rules before and after seeded errors. | `Remaining_Work/part2/spark_udf_checks.json` and `part6/spark_quality.json`. |
| `spark_stream.py` | Converts sorted order data into 20 CSV batches, sends files to HDFS one at a time, computes 30-day country windows with a 7-day watermark, writes append-mode Parquet with a checkpoint, restarts to check row counts, and writes model predictions. | HDFS `analytics_<BDA_RUN>/stream` paths and `Remaining_Work/part5/spark_stream_results.json`. |
| `spark_update.py` | Runs a Structured Streaming aggregation in update mode and writes each changed-window batch to Parquet. Its incoming HDFS files must be staged before it runs. | HDFS update batches/checkpoint and `Remaining_Work/part5/update_results.json`. |
| `prepare_google_sheet_exports.mjs` | Reads the two Google Sheets XLSX exports, splits each record into date, city, category, quantity and sales, builds summary formulas and records the match counts against the full candidate data. It leaves the two input workbooks untouched. | `outputs/superstore_sheets_20261229/Superstore_2012_2013_Prepared.xlsx`. Requires the bundled Artifact Tool runtime used to create it. |
| `build_report_remaining.py` | Builds the annual sales chart, local interactive dashboard and working report PDF from the generated metrics and BI data. | `Remaining_Work/part7/local_dashboard.html`, `part8/Project_Report_Working.pdf` and `part8/annual_sales.png`. |
| `build_slides.mjs` | Creates the seven-slide working presentation from the report metrics and chart. | `Remaining_Work/part8/Project_Presentation_Working.pptx`. |

## Recommended execution order

Run data preparation before Spark training, and model training before stream prediction:

1. Confirm the source files and candidate data are present. Do not overwrite the original Google Sheets XLSX files.
2. Run `build_remaining.py` and `local_etl.py` in the project Python environment.
3. Start the existing Hadoop/HDFS environment and run `run_spark_remaining.sh` for Spark outputs and saved models.
4. Run `run_spark_checks.sh` for UDF and quality results.
5. Run `run_spark_stream.sh` with a fresh `BDA_RUN` value when creating a new append-mode stream. The helper stages the 20 local batch files and uses a separate checkpoint/output path for that run.
6. Stage the same complete 20 batch files under the matching HDFS `stream/incoming` path before running `run_spark_update.sh` if you need a comparable update-mode run. Do not sum update snapshots as if they were independent final totals.
7. Run `prepare_google_sheet_exports.mjs` from the project root using the bundled Node runtime and Artifact Tool.
8. Regenerate the report and slides after the result files are current.

Existing Spark output paths use `errorifexists` for some outputs and checkpoints are stateful. Use a new `BDA_RUN` path for a fresh run rather than deleting existing HDFS data.

## Interpretation and limits

- The main candidate dataset has 51,290 rows. The two Google Sheets exports have 500 rows each. A five-field comparison found 479 matching 2012 rows and 483 matching 2013 rows. Keep the other 38 rows separate until their source differences are explained.
- The text comments in the Part 2 case study are generated examples based on profit. They are not observed customer reviews and cannot establish real customer sentiment.
- No cost field is supplied. Power BI starter measures use `Sales - Profit` as an expense proxy, not inventory cost.
- The Spark return classifiers had positive-class F1 of zero in the reported run. Their high accuracy is not evidence that they identify returned orders well.
- The local SQLite ETL is a substitute demonstration only. It does not provide BigQuery project IDs, job IDs, sandbox queries or cloud readback evidence.
- The current append-mode stream has a complete 20-file run. The saved update-mode run has not been confirmed against that same complete input. Do not claim the requested same-input comparison is finished.
- A local HTML dashboard, DAX and Power Query starter files do not equal a saved Power BI PBIX. The project brief's personal screenshots, stage reviews, handwritten logbook, recordings, challenges and viva are not generated by these scripts.

## Submission file

`Global_Superstore_Parts2-8_Working.zip` is the current technical bundle. It includes the Part 1 review package, local source data, scripts, generated outputs, the two user-provided XLSX files, the prepared workbook, report, poster, presentation, status notes, and a combined working PDF with the Part 1 screenshot review appended. It is deliberately named “Working” because required live and personal course evidence is still outstanding.
