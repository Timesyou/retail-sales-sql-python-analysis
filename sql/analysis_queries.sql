-- Analyst queries for the generated ShelfSense SQLite warehouse.
-- Gross sales = positive sale quantity multiplied by unit price.
-- Credits/returns remain in transaction_lines and are excluded from sales_lines.

-- 1. Core commercial KPIs
SELECT
    ROUND(SUM(line_revenue), 2) AS gross_sales_revenue_gbp,
    COUNT(DISTINCT invoice_no) AS sales_invoices,
    SUM(quantity) AS units_sold,
    COUNT(DISTINCT customer_id) AS identified_customers,
    ROUND(SUM(line_revenue) / COUNT(DISTINCT invoice_no), 2) AS average_invoice_value_gbp
FROM sales_lines;

-- 2. Month-over-month performance
SELECT month, ROUND(revenue, 2) AS revenue_gbp, invoices, units
FROM monthly_sales
ORDER BY month;

-- 3. Top markets
SELECT country, ROUND(revenue, 2) AS revenue_gbp, invoices, customers
FROM country_performance
ORDER BY revenue DESC
LIMIT 10;

-- 4. Product leaders
SELECT stock_code, description, ROUND(revenue, 2) AS revenue_gbp, units, invoices
FROM product_performance
ORDER BY revenue DESC
LIMIT 10;

-- 5. Customer segments
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS sales_revenue_gbp
FROM customer_rfm
GROUP BY segment
ORDER BY sales_revenue_gbp DESC;

-- 6. Data-quality disposition
SELECT line_status, COUNT(*) AS row_count
FROM transaction_lines
GROUP BY line_status
ORDER BY row_count DESC;
