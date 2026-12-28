"""API chamada pelo agente de voz durante a ligação."""
import os
import secrets
from datetime import date, time

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app import regras

load_dotenv()
app = FastAPI(title="Barbearia Navalha (fictícia)")


def autenticar(x_api_key: str = Header(default="")):
    esperado = os.getenv("API_KEY", "")
    if not esperado or not secrets.compare_digest(x_api_key.encode(), esperado.encode()):
        raise HTTPException(401, "Chave inválida")


def banco() -> str:
    return os.getenv("BANCO", "agenda.db")


@app.exception_handler(regras.ErroAgenda)
def erro_agenda(_: Request, erro: regras.ErroAgenda):
    # Status 200 de propósito: o agente lê a mensagem e explica a quem ligou.
    return JSONResponse({"ok": False, "mensagem": str(erro)})


class Consulta(BaseModel):
    servico: str
    data: date


class Reserva(Consulta):
    hora: time
    nome: str
    telefone: str


class Cancelamento(BaseModel):
    codigo: str
    telefone: str


@app.post("/horarios", dependencies=[Depends(autenticar)])
def horarios(c: Consulta):
    with regras.conectar(banco()) as con:
        return {"ok": True, "horarios": regras.horarios_livres(con, c.servico, c.data)}


@app.post("/agendar", dependencies=[Depends(autenticar)])
def agendar(r: Reserva):
    with regras.conectar(banco()) as con:
        codigo = regras.agendar(con, r.nome, r.telefone, r.servico, r.data, r.hora)
    return {"ok": True, "codigo": codigo}


@app.post("/cancelar", dependencies=[Depends(autenticar)])
def cancelar(c: Cancelamento):
    with regras.conectar(banco()) as con:
        regras.cancelar(con, c.codigo, c.telefone)
    return {"ok": True}
