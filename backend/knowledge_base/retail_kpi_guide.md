# Retail KPI Guide & Guardrails

- **Gross Revenue:** Total gross sales revenue (not profit).
- **Order Volume:** Number of unique invoices / orders.
- **AOV (Average Order Value):** Gross revenue divided by unique orders.
- **Repeat Customer Rate:** Proportion of customers who place more than one order.
- **Low-Performing Watchlist:** Products with low revenue or low order frequency that require review or a stock check.
- **Guardrail:** If the exact number, ranking, or forecast for a question is not in the knowledge base, do not make it up; refer to `/api/summary` for exact KPIs, `/api/products/watchlist` for products, and `/api/predict` for the baseline forecast. Always keep the no-COGS limitation clear everywhere.
