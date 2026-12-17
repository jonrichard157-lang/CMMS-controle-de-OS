import enum
from datetime import date
from sqlalchemy import String, Enum, Numeric, ForeignKey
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

class TipoGatilho(str, enum.Enum):
    HORIMETRO = "horimetro"
    DATA = "data"

class PlanoManutencao(Base):
    
    __tablename__ = "plano_manutencao"

    id: Mapped[int] = mapped_column(primary_key=True)
    ativo_id: Mapped[int] = mapped_column(ForeignKey("ativo.id"))
    descricao: Mapped[str] = mapped_column(String(100))
    tipo_gatilho: Mapped[TipoGatilho] = mapped_column(Enum(TipoGatilho, native_enum=False, values_callable=lambda e: [m.value for m in e]))
    ultima_execucao: Mapped[date | None] = mapped_column()
    intervalo: Mapped[int] = mapped_column()
    vigente: Mapped[bool] = mapped_column(default=True)

class TarefaPlano(Base):

    __tablename__ = "tarefa_plano"

    id: Mapped[int] = mapped_column(primary_key=True)
    plano_manutencao_id: Mapped[int] = mapped_column(ForeignKey("plano_manutencao.id"))
    descricao: Mapped[str] = mapped_column(String(100))
    ordem: Mapped[int] = mapped_column()