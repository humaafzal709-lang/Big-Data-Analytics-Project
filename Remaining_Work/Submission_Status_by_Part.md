# Submission status by part

This index describes files currently in the working bundle. “Technical draft present” means a local artifact exists. It does not mean the corresponding course step has its required live proof or instructor sign-off.

| Part | Technical material present | Still needed for course proof |
| --- | --- | --- |
| 1 | Notebook, source data, documentation and screenshot review PDF. The review PDF is also appended to the combined working submission PDF. | Confirm original unedited image files and properties, personal part code on every required screen, logbook, stage review, chapter, challenge and recording. |
| 2 | Local split/aggregate/pivot/SQL/join outputs, Spark UDF results, synthetic text case study and charts, HDFS size outputs and UDF fix note. | Original screenshots for all steps, hand calculation for an aggregate and six window rows, hand-drawn join, instructor-created pivot/UDF, query-plan/timing challenge, logbook and signed stage review. |
| 3 | Local SQLite ETL, replacement-load rerun and two 500-row Google Sheets exports prepared as typed columns. | BigQuery project/datasets, load jobs and job IDs, three read methods, taxi queries, live change challenge, original screenshots and signed stage review. |
| 4 | Spark regression/classification pipelines, metrics, CV outputs, saved models, predictions and feature importance. | Gradio apps and invalid-input demonstrations, personal pipeline drawing, instructor prediction and leakage/feature-removal challenge, original screenshots and signed stage review. |
| 5 | Twenty local batches, HDFS append-mode output, checkpoint restart evidence and a separate update-mode result. | Update and append comparison on the same complete input, live new-batch demo, changed-window/new-checkpoint challenge, original screenshots and signed stage review. |
| 6 | Spark quality checks with seeded errors, group summaries and privacy/access plan. | HDFS permission refusal as `guest`, original before/after evidence with salt hidden, instructor’s new-rule challenge, screenshots and signed stage review. |
| 7 | Saved two-page Power BI report in submission/Superstore.pbix, BI CSV/Excel/JSON extracts, prepared 2012/2013 workbook, local HTML dashboard, DAX and Power Query starters. | Additional required sources and visuals, MySQL import, live published-sheet refresh, public API snapshots and sentiment dashboard, screenshots and signed stage review. |
| 8 | Working report, poster and presentation. | Chapters rewritten in your own words after reviews, dated hand-drawn architecture, printed poster, live presentation, repository history, final change request and viva. |

## Source workbook reconciliation

The two supplied Sheets exports each have one `record` column and 500 data rows. The prepared workbook splits date, city, category, quantity and sales into separate typed columns. Against `candidate_global_superstore.csv`, 479/500 2012 rows and 483/500 2013 rows match on all five fields. The 38 unmatched rows remain separate. See `part7/sheets_reconciliation.json`.

## Final status

The files are a packaged technical working set, not a completed course submission. The project brief requires each student to perform and document the live/account-specific steps, keep original evidence, obtain sequential stage reviews, and complete the live challenges and viva. Do not submit the working drafts as if those requirements were met.

