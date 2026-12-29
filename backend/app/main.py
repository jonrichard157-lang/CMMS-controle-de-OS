from fastapi import Depends, FastAPI   
from sqlalchemy import select, text
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, IntegrityError
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.schemas import AtivoCreate, AtivoRead, AtivoUpdate, PlanoCreate, PlanoRead, TarefaCreate, TarefaRead, OsCreate, OsRead
from app.database import get_db
from app.models import Ativo, PlanoManutencao, TarefaPlano, OrdemServico, StatusOS
from app.database import engine
from datetime import datetime,timezone
app = FastAPI(title="CMMS - Controle de OS", description="Sistema de controle de manutenção", version="0.1.0")

@app.get("/health", tags=["Sistema"])
def health_check():
    try: 
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except OperationalError:
        return JSONResponse(status_code=503, content={"status": "unhealthy"})
    return {"status": "healthy"}


@app.post("/ativos", tags=["Ativos"], response_model=AtivoRead, status_code=201)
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

@app.get("/ativos", tags=["Ativos"], response_model=list[AtivoRead])
def listar_ativos(db: Session = Depends(get_db)):
    ativos = db.scalars(select(Ativo)).all()
    return ativos

@app.get("/ativos/{ativo_id}", tags=["Ativos"], response_model=AtivoRead)
def buscar_ativo(ativo_id: int, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {ativo_id} não encontrado")
    return ativo


@app.post("/planos", tags=["Planos"], response_model=PlanoRead, status_code=201)
def criar_plano(dados: PlanoCreate, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, dados.ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {dados.ativo_id} não encontrado")
    plano = PlanoManutencao(**dados.model_dump())
    db.add(plano)
    db.commit()
    db.refresh(plano)
    return plano

@app.get("/planos", tags=["Planos"], response_model=list[PlanoRead])
def listar_planos(db: Session = Depends(get_db)):
    planos = db.scalars(select(PlanoManutencao)).all()
    return planos

@app.get("/planos/{plano_id}", tags=["Planos"], response_model=PlanoRead)
def buscar_plano(plano_id: int, db: Session = Depends(get_db)): 
    plano = db.get(PlanoManutencao, plano_id)
    if plano is None:
        raise HTTPException(status_code=404, detail=f"Plano {plano_id} não encontrado")
    return plano

@app.post("/planos/{plano_id}/tarefas", tags=["Planos"], response_model=TarefaRead, status_code=201)
def criar_tarefa(plano_id: int, dados: TarefaCreate, db: Session = Depends(get_db)):
    plano = db.get(PlanoManutencao, plano_id)
    if plano is None:
        raise HTTPException(status_code=404, detail=f"Plano {plano_id} não encontrado")
    tarefa = TarefaPlano(plano_manutencao_id=plano_id, **dados.model_dump())
    db.add(tarefa)
    db.commit()
    db.refresh(tarefa)
    return tarefa



@app.get("/planos/{plano_id}/tarefas", tags=["Planos"], response_model=list[TarefaRead])
def listar_tarefas(plano_id: int, db: Session = Depends(get_db)):
    plano = db.get(PlanoManutencao, plano_id)
    if plano is None:
        raise HTTPException(status_code=404, detail=f"Plano {plano_id} não encontrado")
    tarefas = db.scalars(select(TarefaPlano).where(TarefaPlano.plano_manutencao_id == plano_id).order_by(TarefaPlano.ordem)).all()
    return tarefas

@app.patch("/ativos/{ativo_id}", tags=["Ativos"], response_model=AtivoRead)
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

@app.get("/ordens/{ordem_id}", tags=["Ordens de Serviço"], response_model=OsRead)
def buscar_ordem(ordem_id: int, db: Session = Depends(get_db)): 
    ordem = db.get(OrdemServico, ordem_id)
    if ordem is None:
        raise HTTPException(status_code=404, detail=f"Ordem {ordem_id} não encontrada")
    return ordem

@app.get("/ordens", tags=["Ordens de Serviço"], response_model=list[OsRead])
def listar_ordens(db: Session = Depends(get_db)):
    ordens = db.scalars(select(OrdemServico)).all()
    return ordens

@app.post("/ordens", tags=["Ordens de Serviço"], response_model=OsRead, status_code=201)
def criar_ordem(dados: OsCreate, db: Session = Depends(get_db)):
    ativo = db.get(Ativo, dados.ativo_id)
    if ativo is None:
        raise HTTPException(status_code=404, detail=f"Ativo {dados.ativo_id} não encontrado")
    if dados.plano_manutencao_id is not None:
        plano = db.get (PlanoManutencao, dados.plano_manutencao_id)
        if plano is None:
            raise  HTTPException (status_code = 404, detail = f"Plano {dados.plano_manutencao_id} não encontrado")
        if plano.ativo_id != dados.ativo_id:
            raise HTTPException (status_code= 409, detail="plano pertence a outro ativo")
    ordem = OrdemServico(**dados.model_dump())  
        
    db.add(ordem)
    db.commit()
    db.refresh(ordem)
    return ordem

@app.post("/ordens/{ordem_id}/iniciar", tags=["Ordens de Serviço"], response_model=OsRead)
def iniciar_ordem(ordem_id: int, db: Session = Depends(get_db)):
    ordem = db.get(OrdemServico, ordem_id)
    if ordem is None:
        raise HTTPException(status_code=404, detail=f"ordem {ordem_id} não encontrada")
    if ordem.status != StatusOS.ABERTA:
        raise HTTPException(status_code=409, detail="Só Ordem aberta pode ser iniciada")
    ordem.status = StatusOS.EM_EXECUCAO
    ordem.iniciada_em = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ordem)
    return ordem

@app.post("/ordens/{ordem_id}/concluir", tags=["Ordens de Serviço"], response_model=OsRead)
def concluir_ordem(ordem_id: int, db: Session = Depends(get_db)):
    ordem = db.get(OrdemServico, ordem_id)
    if ordem is None:
        raise HTTPException(status_code=404, detail=f"ordem {ordem_id} não encontrada")
    if ordem.status != StatusOS.EM_EXECUCAO:
        raise HTTPException(status_code=409, detail="Só Ordem em execução pode concluida")
    ordem.status = StatusOS.CONCLUIDA
    ordem.concluida_em = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ordem)
    return ordem

@app.post("/ordens/{ordem_id}/cancelar", tags=["Ordens de Serviço"], response_model=OsRead)
def cancelar_ordem(ordem_id: int, db: Session = Depends(get_db)):
    ordem = db.get(OrdemServico, ordem_id)
    if ordem is None:
        raise HTTPException(status_code=404, detail=f"ordem {ordem_id} não encontrada")
    if ordem.status not in (StatusOS.ABERTA, StatusOS.EM_EXECUCAO):
        raise HTTPException(status_code=409, detail="Só ordem aberta ou em_execução pode ser cancelada")
    ordem.status = StatusOS.CANCELADA
    db.commit()
    db.refresh(ordem)
    return ordem

