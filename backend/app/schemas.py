from pydantic import BaseModel, ConfigDict, Field
from app.models import Ativo, StatusAtivo, Criticidade, TipoGatilho
from datetime import date
from decimal import Decimal

class AtivoCreate(BaseModel):
    tag: str
    fabricante: str | None = None
    descricao: str
    localizacao: str | None = None
    status: StatusAtivo = StatusAtivo.EM_FUNCIONAMENTO
    criticidade: Criticidade
    horimetro_atual: Decimal = Decimal("0.00")

class AtivoRead(AtivoCreate):
  
    model_config = ConfigDict(from_attributes=True)

    id: int
class AtivoUpdate(BaseModel):
    tag: str | None = None
    fabricante: str | None = None
    descricao: str | None = None
    localizacao: str | None = None
    status: StatusAtivo | None = None
    criticidade: Criticidade | None = None
    horimetro_atual: Decimal | None = None

class PlanoCreate(BaseModel):
    ativo_id: int
    descricao: str
    tipo_gatilho: TipoGatilho
    ultima_execucao: date | None = None 
    intervalo: int = Field(..., gt=0)
    vigente: bool = True

class PlanoRead(PlanoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int

class TarefaCreate(BaseModel):
    descricao: str
    ordem: int = Field(..., gt=0)

class TarefaRead(TarefaCreate): 

    model_config = ConfigDict(from_attributes=True)
    plano_manutencao_id: int
    id: int