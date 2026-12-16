from fastapi import Depends, FastAPI
from sqlalchemy import text
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, IntegrityError
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas import AtivoCreate, AtivoRead
from app.database import get_db
from app.models import Ativo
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


@app.post("/ativos", response_model=AtivoRead, status_code=201)
def criar_ativo(dados: AtivoCreate, db: Session = Depends(get_db)):
    ativo = Ativo(**dados.model_dump())
    db.add(ativo)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Ativo {dados.tag} já cadastrado")
    db.refresh(ativo)
    return ativo