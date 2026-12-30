# Power BI report build guide

The report file provides the source data and local dashboard visuals. Power BI Desktop is not installed in this Windows environment, so these steps describe the remaining application work.

1. Open Power BI Desktop and import bi_sales.csv. Also import the Excel and JSON samples for the required source demonstrations. Install MySQL and make a small local table only if you are completing the rubric MySQL demonstration.
2. Open Power Query. Set date, whole number and decimal types. Inspect column quality and distribution. Add the index. Confirm the derived expense proxy is defined as Sales minus Profit. It is a proxy from this dataset, not reported cost.
3. Create the DAX measures in Power_BI_measures.dax. Build the year summary calculated table and sales band calculated column. Keep source fields separate from the derived column.
4. Make views for sales and profit by year, profit by market, sales by category, product top and bottom five, sales mix, quantity versus sales, and a country map. Add slicers for year, category, country and market.
5. For the full rubric, add a KPI card, stacked column and bar, line, scatter, pie, matrix heat map, treemap, waterfall, funnel, gauge, and map visual. Create two detail tables and page navigation.
6. The project brief additionally requires MySQL, a live published sheet refresh and API-based public comments. Capture your own live screens with the account, date/time and part code visible. Stop publishing the live sheet after the instructor checks it.

The included local HTML dashboard shows interactive charts made from the same export. It does not count as Power BI evidence.
