import enum
from sqlalchemy import String, Enum, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal
from app.database import Base

class Criticidade(str, enum.Enum):
    A = "critica"
    B = "importante"
    C = "nao_critico"

class StatusAtivo(str, enum.Enum):
    EM_FUNCIONAMENTO = "em_funcionamento"
    OPERACAO_PARADA = "operacao_parada"
    EM_MANUTENCAO = "em_manutencao"
    DESATIVADO = "desativado"

class Ativo(Base):

    __tablename__ = "ativo"

    id: Mapped[int] = mapped_column(primary_key=True)
    tag: Mapped[str] = mapped_column(String(20), unique=True)
    fabricante: Mapped[str | None] = mapped_column(String(50))
    descricao: Mapped[str] = mapped_column(String(100))
    localizacao: Mapped[str | None] = mapped_column(String(50))

    status: Mapped[StatusAtivo] = mapped_column(Enum(StatusAtivo,native_enum=False,values_callable=lambda e: [m.value for m in e]), default=StatusAtivo.EM_FUNCIONAMENTO)
    criticidade: Mapped[Criticidade] = mapped_column(Enum(Criticidade,native_enum=False,values_callable=lambda e: [m.value for m in e]))
    horimetro_atual: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2), default=Decimal("0.00"))
