# Global Superstore data dictionary (project CSV)

The dataset contains one row per recorded order line. Dates are source text in month/day/year form and are parsed by the notebook/Spark jobs. `Sales` and `Profit` are numeric measures; `Quantity` is a whole-number count. Blank postal codes are possible.

| Field | Meaning | Type / notes |
| --- | --- | --- |
| Order ID | Identifier for the order | String |
| Order Date | Date the order was placed | Date; source text M/D/YYYY |
| Ship Date | Date the order shipped | Date; source text M/D/YYYY |
| Ship Mode | Shipping service level | Category |
| Customer ID | Customer identifier | String |
| Customer Name | Customer display name | String |
| Segment | Customer segment | Category |
| City | City | String |
| State | State, province or region subdivision | String |
| Country | Country | String |
| Postal Code | Postal or ZIP code | Nullable; retain as text where leading zeroes matter |
| Market | Sales market grouping | Category |
| Region | Sales region grouping | Category |
| Product ID | Product identifier | String |
| Category | Product category | Category |
| Sub-Category | Product subcategory | Category |
| Product Name | Product display name | String |
| Sales | Recorded sales amount | Decimal numeric; currency/unit follows source dataset |
| Quantity | Number of units in the order line | Integer |
| Profit | Recorded profit amount | Decimal numeric; currency/unit follows source dataset |

**Source and limits:** the project CSV is `inputs/candidate_global_superstore.csv`. Treat identifiers and postal codes as strings, validate dates and numeric parsing, and document any null handling. No currency conversion is applied in this project.
