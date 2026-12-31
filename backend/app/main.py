from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.app.rag import ask_rag

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

app = FastAPI(
    title="StockPulse Lite API",
    description="Retail sales analytics and TF-IDF RAG backend (gross revenue & audit metrics only).",
    version="1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


def _load_csv(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Processed file not found: data/processed/{filename}",
        )
    return pd.read_csv(path)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/ask")
def ask(payload: AskRequest) -> dict[str, Any]:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="question cannot be empty.")
    return ask_rag(question)


@app.get("/api/summary")
def summary() -> dict[str, Any]:
    products = _load_csv("product_sales.csv")
    returns = _load_csv("returns_audit.csv")
    customers = _load_csv("customer_sales.csv")

    rev_col = next(
        (c for c in ["gross_revenue", "revenue", "total_revenue", "sales"] if c in products.columns),
        None,
    )
    total_revenue = float(products[rev_col].sum()) if rev_col else 0.0

    return {
        "metric_basis": "gross_revenue_no_cogs",
        "total_gross_revenue": round(total_revenue, 2),
        "products_count": int(len(products)),
        "returns_records": int(len(returns)),
        "customers_count": int(len(customers)),
    }

@app.get("/api/products/watchlist")
def products_watchlist(
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
) -> dict[str, Any]:
    products = _load_csv("product_sales.csv")
    if search and search.strip():
        q = search.strip().lower()
        cols = [c for c in ["stockcode", "StockCode", "stock_code", "description", "Description"] if c in products.columns]
        if cols:
            mask = pd.Series(False, index=products.index)
            for c in cols:
                mask = mask | products[c].astype(str).str.lower().str.contains(q, na=False)
            products = products[mask]
    return {
        "metric_basis": "gross_revenue_no_cogs",
        "items": products.head(limit).to_dict(orient="records"),
    }


@app.get("/api/predict")
def predict_baseline(horizon_days: int = Query(default=30, ge=1, le=365)) -> dict[str, Any]:
    products = _load_csv("product_sales.csv")
    rev_col = next(
        (c for c in ["gross_revenue", "revenue", "total_revenue", "sales"] if c in products.columns),
        None,
    )
    current_total = float(products[rev_col].sum()) if rev_col else 0.0
    return {
        "metric_basis": "gross_revenue_no_cogs",
        "horizon_days": horizon_days,
        "baseline_gross_revenue": round(current_total, 2),
        "note": "Baseline reference only; no COGS or profit columns exist in Online Retail II.",
    }