import os

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    func,
)
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool

metadata = MetaData()

recados = Table(
    "recados",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("autor", String(80), nullable=False),
    Column("texto", String(280), nullable=False),
    Column("criado_em", DateTime, server_default=func.now()),
)


def make_engine(url: str | None = None) -> Engine:
    """Cria o engine a partir de `url` ou da variável DATABASE_URL.

    Sem nada configurado, usa um SQLite em arquivo (bom para rodar local).
    """
    url = url or os.getenv("DATABASE_URL", "sqlite:///./mural.db")
    opcoes = {}
    if url.startswith("sqlite"):
        opcoes["connect_args"] = {"check_same_thread": False}
        if url in ("sqlite://", "sqlite:///:memory:"):
            opcoes["poolclass"] = StaticPool
    return create_engine(url, **opcoes)
