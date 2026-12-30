-- BigQuery SQL draft for the Global Superstore project.
-- Not executed: replace `your-project.your_dataset.global_superstore` with your own table.

-- 1. Row count and missing key measures
SELECT
  COUNT(*) AS row_count,
  COUNTIF(Sales IS NULL) AS missing_sales,
  COUNTIF(Quantity IS NULL) AS missing_quantity,
  COUNTIF(`Order Date` IS NULL) AS missing_order_date
FROM `your-project.your_dataset.global_superstore`;

-- 2. Sales and profit by year and category
SELECT
  EXTRACT(YEAR FROM SAFE.PARSE_DATE('%m/%d/%Y', `Order Date`)) AS order_year,
  Category,
  COUNT(*) AS order_lines,
  SUM(SAFE_CAST(Sales AS NUMERIC)) AS total_sales,
  SUM(SAFE_CAST(Profit AS NUMERIC)) AS total_profit
FROM `your-project.your_dataset.global_superstore`
GROUP BY order_year, Category
ORDER BY order_year, total_sales DESC;

-- 3. Top 10 cities by sales
SELECT
  Country,
  City,
  SUM(SAFE_CAST(Sales AS NUMERIC)) AS total_sales
FROM `your-project.your_dataset.global_superstore`
GROUP BY Country, City
ORDER BY total_sales DESC
LIMIT 10;
