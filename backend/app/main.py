from fastapi import Depends, FastAPI
from sqlalchemy import select, text
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, IntegrityError
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.schemas import AtivoCreate, AtivoRead, AtivoUpdate, PlanoCreate, PlanoRead
from app.database import get_db
from app.models import Ativo, PlanoManutencao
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

@app.post("/planos", response_model=PlanoRead, status_code=201)
def criar_plano(dados: PlanoCreate, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, dados.ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {dados.ativo_id} não encontrado")
    plano = PlanoManutencao(**dados.model_dump())
    db.add(plano)
    db.commit()
    db.refresh(plano)
    return plano


@app.get("/ativos", response_model=list[AtivoRead])
def listar_ativos(db: Session = Depends(get_db)):
    ativos = db.scalars(select(Ativo)).all()
    return ativos

@app.get("/ativos/{ativo_id}", response_model=AtivoRead)
def buscar_ativo(ativo_id: int, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {ativo_id} não encontrado")
    return ativo

@app.patch("/ativos/{ativo_id}", response_model=AtivoRead)
def atualizar_ativo(ativo_id: int, dados:AtivoUpdate, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {ativo_id} não encontrado")

    alteracoes = dados.model_dump(exclude_unset=True)
    for campo, valor in alteracoes.items():
        setattr(ativo, campo, valor)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"tag {dados.tag} já existe")
    db.refresh(ativo)
    return ativo

