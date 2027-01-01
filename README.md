# StockPulse Lite

A sales analytics web app for the Online Retail II dataset.
It cleans the raw transaction data, runs exploratory analysis, shows KPIs and charts in a React dashboard, estimates future product revenue with Linear Regression, and includes a small RAG assistant that answers questions with sources.

## Team

- **Maryam Fatima** — `BSDSF25A046` (`mariyumfatimadev-hue`)
- **Sehar Nasir** — `BSDSF25A048` (`SeharNasir07`)

Department of Data Science, University of the Punjab (PUCIT) F25.

## Problem

A small gift retailer wants to track revenue, see which products perform well or poorly, compare countries and repeat customers, and get a rough estimate of upcoming product revenue.

Because Online Retail II does not have cost, stock on hand, or profit columns, this app only reports **gross revenue** and audit counts (no fake profit calculations).

## Dataset

- Kaggle: [Online Retail II UCI](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)
- UCI mirror used by the download script: [dataset 502](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- Citation: Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- Local path: `data/online_retail_II.csv` (kept out of git via `.gitignore`)

## Cleaning Rules

Implemented with Pandas and NumPy (documented in `reports/cleaning_rules.md`):

- Exact duplicate rows are dropped.
- **Revenue = quantity × unit price** (only rows where `quantity > 0` and `price > 0`).
- **Cancelled invoices** (starting with `C`) and **negative quantities** are separated into the returns audit file instead of gross sales.
- Net merchandise revenue = gross sales revenue − absolute return value.
- Missing `Customer ID` rows stay in total sales, but are excluded from repeat-customer metrics.
- Non-product fee codes (like postage) are excluded from product rankings.
- IQR revenue outliers are flagged and kept because wholesale orders are valid.

## Features

- Overview KPIs: gross revenue, orders, units sold, average order value (AOV), and active customers
- Date filters across trends, products, countries, customers, and tables
- Top products, low-performing watchlist, and country comparison
- Repeat-customer rate and order-value band analysis
- Searchable product and transaction tables
- Revenue estimation page with chronological MAE, RMSE, and R²
- RAG assistant with source citations (metric questions call the analytics API directly)
- Product performance report and CSV export

## Project Structure

- `scripts/` — downloads data, cleans it, generates charts, trains the model, and writes reports
- `backend/` — FastAPI server for analytics, prediction, and the LangChain + FAISS assistant
- `frontend/` — React + Recharts dashboard connected to the FastAPI endpoints
- `notebooks/` — exploratory analysis and cleaning notebook
- `reports/` — EDA findings, cleaning rules, and generated figures
- `backend/Dockerfile` — container setup for the API

If processed data is missing, the API returns `503` instead of using hardcoded numbers.

## Local Setup

Requires Python 3.12+ and Node 22+.

```bash
python -m venv .venv