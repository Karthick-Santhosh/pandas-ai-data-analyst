"""FastAPI: POST /profile (CSV upload), POST /ask (CSV + question)."""
from fastapi import FastAPI, UploadFile, Form
from .analyst import load_csv, profile, clean, ask
app=FastAPI(title="Pandas AI Data Analyst", version="1.0.0")
@app.get("/health")
def health(): return {"status":"ok"}
@app.post("/profile")
async def profile_csv(file: UploadFile):
    df=clean(load_csv(await file.read())); return profile(df)
@app.post("/ask")
async def ask_csv(file: UploadFile, question: str = Form(...)):
    df=clean(load_csv(await file.read())); return ask(df, question)
