import enum
from datetime import date, datetime
from sqlalchemy import String, Enum, Numeric, ForeignKey, func, DateTime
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
    DIAS = "dias"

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

class TipoOS(str, enum.Enum):
    PREVENTIVA = "preventiva"
    CORRETIVA = "corretiva"

class StatusOS(str, enum.Enum):
    ABERTA = "aberta"
    EM_EXECUCAO = "em_execucao"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"

class OrdemServico(Base):

    __tablename__ = "ordem_servico"

    id: Mapped[int] = mapped_column(primary_key=True)
    ativo_id: Mapped[int] = mapped_column(ForeignKey("ativo.id"))
    plano_manutencao_id: Mapped[int | None] = mapped_column(ForeignKey("plano_manutencao.id"))
    tipo: Mapped[TipoOS] = mapped_column(Enum(TipoOS, native_enum=False, values_callable=lambda e: [m.value for m in e]))
    status: Mapped[StatusOS] = mapped_column(Enum(StatusOS, native_enum=False, values_callable=lambda e: [m.value for m in e]), default=StatusOS.ABERTA)
    descricao: Mapped[str] = mapped_column(String(100))
    aberta_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    iniciada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    concluida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))