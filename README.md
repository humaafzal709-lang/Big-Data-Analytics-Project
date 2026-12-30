# Global Superstore sales analysis

Zil-e-Huma Afzal · Registration 235302079 · BS Data Science, Semester 7, Group A · Institute of Management Sciences

[Open the combined report, Part 1 screenshots and poster (54-page PDF)](submission/Huma_Data_Project.pdf)

## Results

The source CSV contains 51,290 order lines from 2011 through 2014. Pandas and Spark both returned total sales of 12,642,501.91. The first Spark import produced 300 null sales values after conversion to numbers. Reading the CSV again with its double-quote escape convention recovered the values and brought the Spark result into agreement with Pandas.

Removing duplicate rows left 51,281 lines. The saved analysis reports sales of 12,641,024.34 and profit of 1,467,298.33 on that basis. The nine removed lines explain why the report total differs from the raw notebook total. See the [executed notebook](notebooks/Part1_GlobalSuperstore.ipynb) and [saved report figures](Remaining_Work/part8/results.json).

## Project architecture

~~~mermaid
flowchart LR
    CSV[Superstore CSV] --> HDFS[Hadoop HDFS on WSL]
    CSV --> Pandas[Pandas notebook]
    HDFS --> Spark[Spark cleaning and analysis]
    Spark --> Results[Aggregate tables and model outputs]
    Batches[File batches] --> Stream[Spark Structured Streaming]
    Stream --> Windows[Windowed Parquet output]
    Sheets[2012 and 2013 sheet exports] --> Workbook[Prepared Excel workbook]
~~~

## Submission files

| Item | File |
| --- | --- |
| Analysis and implementation | [Notebook](notebooks/Part1_GlobalSuperstore.ipynb), [scripts](src), [workflow guide](Remaining_Work/Final_Project_Workflow_and_Scripts.md) |
| Storage and schema | [HDFS listing](Remaining_Work/part2/hdfs_listing.txt), [data dictionary](docs/data_dictionary.md) |
| Queries | [Local analysis SQL](Remaining_Work/part2/queries.sql), [BigQuery draft](sql/bigquery_global_superstore.sql) |
| Screenshot evidence | [Part 1 captioned PDF](Part1_Review_Package/Part1_Evidence_Review.pdf), [PNG files](Part1_Review_Package/evidence), [evidence index](Part1_Review_Package/Evidence_Index.md) |
| Dashboard materials | [Dashboard, DAX and Power Query files](Remaining_Work/part7) |
| Presentation | [Slides](Remaining_Work/part8/Project_Presentation_Working.pptx), [printable poster](Remaining_Work/part8/Project_Poster_Working.pdf) |

## Evidence and scope

The screenshot index identifies the Part 1 images as copies supplied through chat. Original full-screen evidence for all stages remains unverified. The BigQuery file contains proposed queries and has no recorded cloud execution. The dashboard folder contains an HTML dashboard and materials for Power BI. The [Power BI Desktop report](submission/Superstore.pbix) contains eight charts across the Sales and profitability and Orders and returns pages. It includes the imported CSV data. For refresh on another computer, point the source to Remaining_Work/part7/bi_sales.csv. The architecture diagram above documents the software workflow digitally. The [part-by-part record](Remaining_Work/Submission_Status_by_Part.md) describes the remaining demonstrations and course evidence.



[Parts 2–8 findings](submission/Parts_2-8_Findings.md) · [Captioned screenshot record for Parts 1–8](submission/Screenshot_Record_Parts1-8.pdf) · [Current submission checklist](Remaining_Work/part8/Final_submission_checklist.md)
