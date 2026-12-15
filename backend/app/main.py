from fastapi import FastAPI
from sqlalchemy import text
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.database import engine

app = FastAPI()

@app.get("/health")
def health_check():
    try: 
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except OperationalError:
        return JSONResponse(status_code=503, content={"status": "unhealthy"})
    return {"status": "healthy"}


