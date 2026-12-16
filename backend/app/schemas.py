from pydantic import BaseModel, ConfigDict
from app.models import Ativo, StatusAtivo, Criticidade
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
