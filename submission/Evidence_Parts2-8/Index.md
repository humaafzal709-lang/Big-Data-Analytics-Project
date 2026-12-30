# Parts 2–8 evidence
These browser screenshots were taken for documentation from saved project files. Each caption identifies its source. CSV and JSON previews show selected rows or fields.

## Part 2 — Category performance
Technology led sales at 4.74 million. Office Supplies sold the most units (108,171).
Source: `Remaining_Work/part2/2_2_category.csv` · [Capture](01_part2.png)

## Part 2 — Category by year
The saved pivot groups values by category and year for comparison across periods.
Source: `Remaining_Work/part2/2_3_pivot.csv` · [Capture](02_part2.png)

## Part 2 — Window query output
The displayed rows come from the saved window query. The full result is in the CSV.
Source: `Remaining_Work/part2/2_sql_windows.csv` · [Capture](03_part2.png)

## Part 3 — Warehouse reload
The SQLite replacement load retained 51,281 lines after two loads. The changed quantity check passed.
Source: `Remaining_Work/part3/etl_results.json` · [Capture](04_part3.png)

## Part 4 — Spark model evaluation
Both regression models had a test RMSE near 430 on 10,312 held-out rows.
Source: `Remaining_Work/part4/spark_metrics.json` · [Capture](05_part4.png)

## Part 4 — Feature importance
The saved feature-importance chart shows which inputs contributed to the fitted model.
Source: `Remaining_Work/part4/feature_importance.png` · [Capture](06_part4.png)

## Part 5 — Stream restart
The final file increased the output from 3,538 to 3,638 rows. Restarting retained 3,638.
Source: `Remaining_Work/part5/spark_stream_results.json` · [Capture](07_part5.png)

## Part 5 — Update mode
The separate update-mode run reported 21 batches. A matched-input comparison remains open.
Source: `Remaining_Work/part5/update_results.json` · [Capture](08_part5.png)

## Part 6 — Quality rule results
The saved Spark results compare baseline rule counts with counts after injecting errors.
Source: `Remaining_Work/part6/spark_quality.json` · [Capture](09_part6.png)

## Part 6 — Model error by category
The category breakdown helps identify differences hidden by a single overall error metric.
Source: `Remaining_Work/part6/error_by_category.csv` · [Capture](10_part6.png)

## Part 7 — Workbook reconciliation
Of 500 records in each export, 479 matched in 2012 and 483 in 2013. The 38 unmatched records stayed separate.
Source: `Remaining_Work/part7/sheets_reconciliation.json` · [Capture](11_part7.png)

## Part 7 — Power BI report pages
The saved PBIX contains two report pages. The table identifies each visual type directly from the file.
Source: `submission/Superstore.pbix` · [Capture](12_part7.png)

## Part 8 — Sales across years
The report chart compares annual sales over the four years covered by the dataset.
Source: `Remaining_Work/part8/annual_sales.png` · [Capture](13_part8.png)

## Part 8 — Final report totals
After deduplication, 51,281 lines yielded sales of 12,641,024.34 and profit of 1,467,298.33.
Source: `Remaining_Work/part8/results.json` · [Capture](14_part8.png)
