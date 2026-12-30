SELECT category, sales FROM orders WHERE sales > 500 ORDER BY sales DESC LIMIT 20;

SELECT CASE WHEN sales >= 500 THEN 'high' ELSE 'standard' END AS band, COUNT(*) AS rows FROM orders GROUP BY band;

SELECT category, AVG(sales) AS avg_sales FROM orders WHERE sales > (SELECT AVG(sales) FROM orders) GROUP BY category;

SELECT country, SUM(sales) AS sales FROM orders GROUP BY country HAVING SUM(sales)>100000 ORDER BY sales DESC;

WITH a AS (SELECT year, category, SUM(sales) AS sales FROM orders GROUP BY year,category)
 SELECT *, RANK() OVER (ORDER BY sales DESC) AS rank_all,
 RANK() OVER (PARTITION BY year ORDER BY sales DESC) AS rank_year,
 DENSE_RANK() OVER (ORDER BY sales DESC) AS dense_rank,
 ROW_NUMBER() OVER (ORDER BY year,category) AS row_num,
 SUM(sales) OVER (ORDER BY year,category ROWS UNBOUNDED PRECEDING) AS running_all,
 SUM(sales) OVER (PARTITION BY category ORDER BY year ROWS UNBOUNDED PRECEDING) AS running_category,
 LAG(sales) OVER (PARTITION BY category ORDER BY year) AS previous_sales,
 LEAD(sales) OVER (PARTITION BY category ORDER BY year) AS next_sales FROM a;