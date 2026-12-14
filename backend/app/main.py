from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine

app = FastAPI()

@app.get("/health")
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "healthy"}