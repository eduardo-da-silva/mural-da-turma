import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import insert, select, text
from sqlalchemy.engine import Engine

from app.db import make_engine, metadata, recados

STATIC = Path(__file__).parent / "static"
log = logging.getLogger("mural")


class NovoRecado(BaseModel):
    autor: str = Field(min_length=1, max_length=80)
    texto: str = Field(min_length=1, max_length=280)


def create_app(engine: Engine | None = None) -> FastAPI:
    engine = engine or make_engine()
    esquema = {"pronto": False}

    def garantir_esquema() -> None:
        if not esquema["pronto"]:
            metadata.create_all(engine)
            esquema["pronto"] = True

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        try:
            garantir_esquema()
        except Exception:
            log.warning("banco indisponível na inicialização; nova tentativa na primeira requisição")
        yield

    app = FastAPI(title="Mural da Turma", lifespan=lifespan)

    @app.get("/health")
    def health():
        # Liveness: o processo está de pé. Não consulta o banco de propósito.
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        # Readiness: o app consegue atender, ou seja, o banco responde.
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except Exception:
            return JSONResponse(status_code=503, content={"status": "unavailable"})
        return {"status": "ready"}

    @app.get("/version")
    def version():
        return {"version": os.getenv("APP_VERSION", "dev")}

    @app.get("/recados")
    def listar():
        garantir_esquema()
        with engine.connect() as conn:
            linhas = conn.execute(select(recados).order_by(recados.c.id.desc())).mappings().all()
        return [
            {
                "id": r["id"],
                "autor": r["autor"],
                "texto": r["texto"],
                "criado_em": r["criado_em"].isoformat() if r["criado_em"] else None,
            }
            for r in linhas
        ]

    @app.post("/recados", status_code=201)
    def criar(novo: NovoRecado):
        garantir_esquema()
        with engine.begin() as conn:
            resultado = conn.execute(
                insert(recados).values(autor=novo.autor, texto=novo.texto)
            )
            novo_id = resultado.inserted_primary_key[0]
        return {"id": novo_id, **novo.model_dump()}

    @app.get("/")
    def home():
        return FileResponse(STATIC / "index.html")

    return app


app = create_app()
