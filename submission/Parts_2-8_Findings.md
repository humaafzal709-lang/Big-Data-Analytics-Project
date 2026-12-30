# Global Superstore findings from Parts 2–8

The reporting dataset contains 51,281 lines after removing nine duplicate rows. Sales figures below use this cleaned population. The evidence PDF presents selected outputs in part order. The linked folders retain the full result files.

| Part | Method and finding | Source |
| --- | --- | --- |
| 2. Aggregation | Grouping by category shows two different leaders. Technology had the largest sales total (4,744,500.74), while Office Supplies had the largest unit volume (108,171). The year-by-category pivot breaks these totals down over time. | [Category totals and SQL results](../Remaining_Work/part2) |
| 3. ETL | A second replacement load into SQLite left the row count at 51,281. A separate changed-quantity check passed. The product and customer lookups contained 10,292 and 1,590 rows respectively. | [ETL results](../Remaining_Work/part3/etl_results.json) |
| 4. Prediction | The Spark split grouped by order ID, keeping lines from the same order together. Linear regression test RMSE was 430.23 versus 430.26 for elastic net. Both classifiers reached 94.3% test accuracy with positive-class F1 of zero. Neither demonstrated successful detection of positive cases. | [Model evaluation](../Remaining_Work/part4/spark_metrics.json) |
| 5. Streaming | The last input file increased window-output rows by 100. Restarting from the checkpoint left the count at 3,638. These counts describe window outputs. The separate update-mode experiment does not establish how the modes compare on identical inputs. | [Streaming results](../Remaining_Work/part5/spark_stream_results.json) |
| 6. Quality and model error | With seed 7, the quality experiment injected errors into 30 rows. Three rules each counted ten affected records: missing category, nonpositive sales, and invalid quantity. Category-level MAE was highest for Technology (298.68) and lowest for Office Supplies (137.52). | [Quality checks and category errors](../Remaining_Work/part6) |
| 7. Dashboard | Two Power BI pages show sales and profitability, then orders and returns. The imported table comes from the BI CSV. The two annual spreadsheet samples were reconciled separately; 21 rows from 2012 and 17 from 2013 lacked an exact five-field match. | [Desktop report](Superstore.pbix) and [sheet reconciliation](../Remaining_Work/part7/sheets_reconciliation.json) |
| 8. Reporting | The report summarizes cleaned sales of 12,641,024.34 and profit of 1,467,298.33 across 2011–2014. There were 1,172 returned order IDs associated with 3,050 lines. Order and line counts measure different units. | [Report figures](../Remaining_Work/part8/results.json) |

[Captioned screenshots](Screenshot_Record_Parts1-8.pdf) · [PNG index and source files](Evidence_Parts2-8/Index.md) · [Submission checklist](../Remaining_Work/part8/Final_submission_checklist.md)
