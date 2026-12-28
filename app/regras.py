"""Regras de negócio e acesso ao banco da Barbearia Navalha (fictícia)."""
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

FUSO = ZoneInfo("America/Sao_Paulo")
SERVICOS = {"corte": 30, "barba": 30, "corte_e_barba": 60}  # minutos
ABRE, FECHA = time(9, 0), time(19, 0)
DIAS_ABERTOS = {1, 2, 3, 4, 5}  # terça (1) a sábado (5)
DIAS_A_FRENTE = 60


class ErroAgenda(Exception):
    """Mensagem que o agente pode repetir para quem está ligando."""


def agora() -> datetime:
    return datetime.now(FUSO).replace(tzinfo=None)


@contextmanager
def conectar(caminho: str):
    con = sqlite3.connect(caminho, timeout=5, isolation_level=None)
    con.row_factory = sqlite3.Row
    try:
        con.execute(
            """CREATE TABLE IF NOT EXISTS agendamentos (
                 codigo TEXT PRIMARY KEY, nome TEXT NOT NULL, telefone TEXT NOT NULL,
                 servico TEXT NOT NULL, inicio TEXT NOT NULL, fim TEXT NOT NULL)"""
        )
        yield con
    finally:
        con.close()


def so_digitos(telefone: str) -> str:
    return "".join(c for c in telefone if c.isdigit())


def _duracao(servico: str) -> timedelta:
    if servico not in SERVICOS:
        raise ErroAgenda("Serviço inválido. Temos corte, barba ou corte e barba.")
    return timedelta(minutes=SERVICOS[servico])


def _validar_dia(dia: date, ref: datetime) -> None:
    if dia < ref.date():
        raise ErroAgenda("Essa data já passou.")
    if dia > ref.date() + timedelta(days=DIAS_A_FRENTE):
        raise ErroAgenda(f"Só agendamos com até {DIAS_A_FRENTE} dias de antecedência.")
    if dia.weekday() not in DIAS_ABERTOS:
        raise ErroAgenda("Abrimos somente de terça a sábado.")


def _ocupado(con, inicio: datetime, fim: datetime) -> bool:
    # Há conflito quando os dois intervalos se sobrepõem (um só barbeiro).
    return con.execute(
        "SELECT 1 FROM agendamentos WHERE inicio < ? AND fim > ?",
        (fim.isoformat(), inicio.isoformat()),
    ).fetchone() is not None


def horarios_livres(con, servico: str, dia: date, ref: datetime | None = None) -> list[str]:
    ref = ref or agora()
    duracao = _duracao(servico)
    _validar_dia(dia, ref)
    livres = []
    inicio = datetime.combine(dia, ABRE)
    while inicio + duracao <= datetime.combine(dia, FECHA):
        if inicio > ref and not _ocupado(con, inicio, inicio + duracao):
            livres.append(inicio.strftime("%H:%M"))
        inicio += timedelta(minutes=30)
    return livres


def agendar(con, nome: str, telefone: str, servico: str, dia: date, hora: time,
            ref: datetime | None = None) -> str:
    ref = ref or agora()
    duracao = _duracao(servico)
    _validar_dia(dia, ref)
    nome, telefone = nome.strip(), so_digitos(telefone)
    if not nome:
        raise ErroAgenda("Preciso do nome.")
    if len(telefone) not in (10, 11):
        raise ErroAgenda("Preciso do telefone com DDD.")
    inicio = datetime.combine(dia, hora.replace(tzinfo=None))
    fim = inicio + duracao
    if inicio.minute not in (0, 30) or inicio.second:
        raise ErroAgenda("Os horários começam de meia em meia hora.")
    if inicio.time() < ABRE or fim > datetime.combine(dia, FECHA):
        raise ErroAgenda("Esse horário está fora do expediente, das 9h às 19h.")
    if inicio <= ref:
        raise ErroAgenda("Esse horário já passou.")

    # IMMEDIATE trava a escrita: duas ligações não pegam o mesmo horário.
    con.execute("BEGIN IMMEDIATE")
    try:
        if _ocupado(con, inicio, fim):
            raise ErroAgenda("Esse horário já está ocupado.")
        codigo = f"{secrets.randbelow(1_000_000):06d}"
        con.execute(
            "INSERT INTO agendamentos VALUES (?, ?, ?, ?, ?, ?)",
            (codigo, nome, telefone, servico, inicio.isoformat(), fim.isoformat()),
        )
        con.execute("COMMIT")
    except BaseException:
        con.execute("ROLLBACK")
        raise
    return codigo


def cancelar(con, codigo: str, telefone: str) -> None:
    cur = con.execute(
        "DELETE FROM agendamentos WHERE codigo = ? AND telefone = ?",
        (so_digitos(codigo), so_digitos(telefone)),
    )
    if cur.rowcount == 0:
        raise ErroAgenda("Não encontrei agendamento com esse código e telefone.")
