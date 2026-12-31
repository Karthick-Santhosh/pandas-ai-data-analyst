"""Safe AI data analyst: natural-language questions -> whitelisted pandas operations.
No eval/exec of model/user code. The 'AI' layer is a deterministic intent parser
(swap with an LLM that outputs the same intent JSON; execution stays whitelisted).
"""
from __future__ import annotations
import io, re
import pandas as pd

def load_csv(data: bytes | str) -> pd.DataFrame:
    if isinstance(data, bytes): return pd.read_csv(io.BytesIO(data))
    return pd.read_csv(data)

def profile(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)), "columns": list(df.columns),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "missing": {c: int(df[c].isna().sum()) for c in df.columns},
        "duplicates": int(df.duplicated().sum()),
        "numeric_summary": df.describe(include="number").round(2).to_dict() if df.select_dtypes("number").shape[1] else {},
    }

def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicates, trim strings, fill numeric NaN with median, parse dates."""
    out=df.drop_duplicates().copy()
    for c in out.select_dtypes("object").columns:
        out[c]=out[c].astype(str).str.strip().replace({"nan":None,"":None})
    for c in out.select_dtypes("number").columns:
        out[c]=out[c].fillna(out[c].median())
    for c in out.columns:
        if "date" in c.lower():
            out[c]=pd.to_datetime(out[c], errors="coerce")
    return out

def _find_col(df, text, numeric=False):
    cols=[c for c in df.columns if (not numeric or pd.api.types.is_numeric_dtype(df[c]))]
    for c in cols:
        if c.lower() in text: return c
    return None

def ask(df: pd.DataFrame, question: str) -> dict:
    """Answer questions like:
    'average salary', 'total sales by region', 'top 5 products by revenue',
    'how many rows', 'missing values', 'count by city'."""
    q=question.lower().strip()
    if "how many rows" in q or q=="rows": return {"answer":f"{len(df)} rows","value":int(len(df))}
    if "missing" in q: return {"answer":"Missing values per column","value":{c:int(df[c].isna().sum()) for c in df.columns}}
    if "columns" in q: return {"answer":"Columns","value":list(df.columns)}
    m=re.search(r"top\s+(\d+)",q)
    by_col=None
    if " by " in q: by_col=_find_col(df,q.split(" by ")[-1])
    num_col=_find_col(df,q,numeric=True)
    if num_col is None:
        nums=df.select_dtypes("number").columns
        num_col=nums[0] if len(nums) else None
    if num_col is None: return {"answer":"No numeric column found to analyse.","value":None}
    agg="mean" if any(k in q for k in ["average","mean","avg"]) else ("count" if "count" in q else "sum")
    if by_col and by_col!=num_col:
        grouped=df.groupby(by_col)[num_col].agg(agg).sort_values(ascending=False)
        if m: grouped=grouped.head(int(m.group(1)))
        return {"answer":f"{agg} of {num_col} by {by_col}","value":{str(k):round(float(v),2) for k,v in grouped.items()}}
    val=float(df[num_col].agg(agg)) if agg!="count" else int(df[num_col].count())
    return {"answer":f"{agg} of {num_col} = {round(val,2)}","value":round(val,2)}

def chart_bar(df: pd.DataFrame, group_col: str, value_col: str, out_path: str) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s=df.groupby(group_col)[value_col].sum().sort_values(ascending=False).head(10)
    fig,ax=plt.subplots(figsize=(8,4)); s.plot(kind="bar",ax=ax)
    ax.set_title(f"Total {value_col} by {group_col}"); ax.set_ylabel(value_col)
    fig.tight_layout(); fig.savefig(out_path); plt.close(fig)
    return out_path
