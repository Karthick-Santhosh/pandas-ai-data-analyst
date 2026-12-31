# Pandas AI Data Analyst 📊

Ask questions about a CSV in plain English and get answers + charts — built with **Python, pandas, matplotlib and FastAPI**. Natural language is converted to **whitelisted pandas operations only** (no arbitrary code execution, so it is safe by design).

> Learning/portfolio project by Karthick S. Sample sales dataset included. No employer code or data.

## Architecture

```mermaid
flowchart LR
    A[CSV upload] --> B[pandas<br/>load + clean]
    B --> C[Profile<br/>rows, missing, summary]
    D[Question in English] --> E[Intent parser<br/>average / total / top N / by group]
    C --> F[Safe pandas operation<br/>groupby / agg / sort]
    E --> F
    F --> G[Answer + matplotlib chart]
```

## Features
- **Profiling**: rows/columns, dtypes, missing values, duplicates, numeric summary (`describe`)
- **Cleaning**: drop duplicates, trim strings, fill numeric gaps with median, parse date columns
- **Natural-language questions**: "total revenue by region", "average revenue", "top 5 products by revenue", "missing values", "how many rows"
- **Safe by design**: intent → fixed pandas operations; user/LLM text is never `eval`'d
- **Charts**: matplotlib bar chart of totals by group
- **FastAPI**: `POST /profile`, `POST /ask` (CSV upload) · **CLI** for terminal use
- Tests + GitHub Actions CI + Docker

## Quick start
```bash
pip install -r requirements.txt
python -m app.cli data/sales.csv "total revenue by region"
uvicorn app.main:app --reload   # then POST a CSV to /ask
python -m pytest -q
```

## Learning notes (pandas in simple words)
- **DataFrame**: a table (rows + named columns) — pandas' core object
- **Series**: one column of a DataFrame
- `df.groupby("region")["revenue"].sum()` = "total revenue for each region" (split → apply → combine)
- `df.describe()` = count/mean/min/max/quartiles for numeric columns in one call
- `df.isna().sum()` = missing values per column; `fillna(median)` fills gaps safely
- `sort_values(ascending=False).head(5)` = top 5
- Why safety matters: letting an LLM write and run raw pandas code can delete files/leak data — mapping questions to a fixed set of operations avoids that

## Tech stack
Python 3.12 · pandas · NumPy · matplotlib · FastAPI · pytest · Docker

## Roadmap
- [ ] LLM intent parser (same safe operation layer underneath)
- [ ] More chart types (line trend, pie)
- [ ] Excel/JSON input, SQL database source
- [ ] Streamlit UI

MIT License.
