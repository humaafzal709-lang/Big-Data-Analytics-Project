# Part 1 documentation working notes

Student: Zil-e-Huma Afzal  
Registration: 235302079  
Program: BS Data Science, Semester 7, Group A  
Project: Global Superstore Sales and Returns Analytics

These are working notes for organizing the stage review. Write the submitted chapter and handwritten work in your own words. The observations below come from outputs shared during the session and still need to be matched with your original evidence.

## Source and setup

- Main CSV: `candidate_global_superstore.csv`, from [Global Superstore Orders.csv](https://github.com/Bao28072002/GlobalSuperstore_Sales_MarketBI/blob/main/Orders.csv). Record the source and applicable usage terms in your report.
- Local environment: Ubuntu 22.04 under WSL 2, OpenJDK 11, Hadoop 3.4.1, Python 3.10, PySpark 3.5.7.
- HDFS file: `/user/zil-e-huma/global_superstore.csv`.
- Notebook: `Part1_GlobalSuperstore.ipynb` in the Ubuntu Jupyter workspace.
- Record instructor approval of the dataset change and any agreed derivations or simulations. The companion Returns table is needed for the proposed return classification.

## Results to verify against the notebook

| Check | Observed result |
|---|---|
| Raw rows in pandas and corrected Spark read | 51,290 each |
| Raw sales total, rounded to two decimals | 12,642,501.91 in both |
| Missing sales after corrected CSV read | 0 |
| Rows after dropping duplicates | 51,281 |
| Missing parsed order dates after cleaning | 0 |
| Highest mean sales per row by year | 2011, about 251.11 |
| Overall mean sales per row | About 246.49 |
| Years below the overall mean | 2012 and 2014 |

The initial Spark CSV read produced 300 null sales values. Reading with the double-quote escape option resolved the discrepancy. Recheck all Spark results using the corrected read before finalizing the chapter.

## Evidence checklist

| Step | Collect or verify |
|---|---|
| 1.1 | Signed and dated approved proposal, including the dataset change. |
| 1.2 | Your hand-drawn ecosystem diagram, comparison of traditional processing, Hadoop and Spark, use cases and sources. |
| 1.3 | Your machine setup evidence, username and Java version, plus the remaining lab setup requirements. |
| 1.4 | HDFS configuration, running process list and NameNode page with start time. |
| 1.5 | HDFS mkdir, put, ls, cat, get, du and fsck outputs with dates visible. |
| 1.6 | Both Google Sheets, row counts and version history with the part code. |
| 1.7 | Environment and package versions, pandas head/shape/dtypes/info and 100-row sample using seed 7, Spark application and five-row HDFS round trip. |
| 1.8 | Missing values, duplicates, numeric and all-column describe, text loop, value counts, unique values, top three and crosstab. Five handwritten observations. |
| 1.9 | Ranked yearly or monthly averages and below-average periods. One average checked by hand. |
| 1.10 | Tuple and dictionary DataFrames, Excel-to-CSV conversion, HDFS read, header/schema comparison and Spark application page. |
| 1.11 | Show variants, take, tail, ordering, schema, selection, description, counts and distinct; constant, calculated, conditional and dropped columns. Rerun with corrected input. |
| 1.12 | Filter types and counts, aggregations, unique counts, two-column groups and top results. Rerun with corrected input. |
| 1.13 | Three missing-value approaches, type conversion, deduplication, text, math and date transformations with before/after evidence. |

## Stage review preparation

- [ ] Replace placeholder code comments with the actual instructor-issued Part 1 code.
- [ ] Save original full-screen screenshots with username, clock and part code visible as required. Use step-based filenames and captions in the evidence document.
- [ ] Keep your handwritten observations, calculation, diagram and dated logbook pages.
- [ ] Write the one-page Part 1 chapter in your own words, including methods, actual findings, errors and fixes.
- [ ] Record your own unbroken screen demonstration with your voice and clock visible, as required by the brief.
- [ ] Prepare to demonstrate matching pandas and PySpark cleaning and grouping results live.
- [ ] Commit your actual work at each step as required, keeping credentials out of the repository.
- [ ] Obtain instructor sign-off before starting Part 2.
