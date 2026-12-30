# Remaining project working files

This folder contains real outputs generated from the available Global Superstore data, along with clearly marked drafts and application guides.

## Run scripts

- Windows local analysis: build_remaining.py using workspace Python and packages under tmp/analysis_deps.
- Local SQLite ETL: local_etl.py.
- WSL Spark ML and HDFS outputs: run_spark_remaining.sh.
- WSL append streaming: run_spark_stream.sh.
- WSL update streaming: run_spark_update.sh.
- WSL Spark UDF and quality checks: run_spark_checks.sh.
- Report and poster generation: build_report_remaining.py.
- Presentation source: build_slides.mjs.

The local analysis packages are kept in tmp/analysis_deps and are not included in the archive. Existing Ubuntu contains the required PySpark runtime.

## Result folders

- Part 2 contains split fields, aggregates, pivots, SQL results, joins, synthetic case study, charts, storage sizes and the Spark UDF check.
- Part 3 contains a reproducible local SQLite star schema and a replacement-load test. It has no BigQuery job IDs.
- Part 4 contains Windows sklearn comparisons, Spark models, metrics, predictions and feature importance.
- Part 5 contains twenty local batch files, Spark streaming output, update and append results, checkpoint files and predictions.
- Part 6 contains baseline and injected quality counts, group metrics and a privacy plan.
- Part 7 contains BI extracts, an interactive HTML dashboard, DAX and Power Query drafts, and a Power BI build guide. `outputs/superstore_sheets_20261229/Superstore_2012_2013_Prepared.xlsx` is a structured copy of the two 500-row Google Sheets exports, with date, city, category, quantity and sales columns plus year, category and reconciliation summaries. Against the 51,290-row candidate dataset, 479 of the 2012 export rows and 483 of the 2013 export rows match on date, city, category, quantity and sales. The unmatched rows are kept separate. The two original workbooks remain unchanged at the project root.
- Part 8 contains working report, poster, presentation and summary results.

## Read this before submitting

The materials do not constitute a completed or signed project. The brief requires your own stage reviews and change requests. The live BigQuery sandbox, MySQL and Power BI steps remain outstanding. It also requires original full-screen evidence, instructor sign-offs, handwritten logbook and calculations, your own voice recordings and live challenges.

The report and presentation are drafts. Rewrite the assessed chapters in your own words and verify every claim. Do not label the synthetic comments as real reviews. The annual expenses figure in Power BI uses a documented proxy (Sales minus Profit) because no cost column is supplied. It is not inventory cost.

The local training run also uses native Python ML and SQLite alongside the Spark pipeline. Present these results as comparisons and preparation. They do not replace the prescribed applications or reviews.
