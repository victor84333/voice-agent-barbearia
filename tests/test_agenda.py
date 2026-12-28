from datetime import date, datetime, time, timedelta

import pytest
from fastapi.testclient import TestClient

from app import regras
from app.main import app

REF = datetime(2030, 1, 7, 12, 0)  # segunda-feira
TERCA = date(2030, 1, 8)


@pytest.fixture
def con(tmp_path):
    with regras.conectar(str(tmp_path / "t.db")) as c:
        yield c


def marcar(con, hora=time(10, 0), servico="corte", dia=TERCA):
    return regras.agendar(con, "Ana", "(11) 90000-0000", servico, dia, hora, ref=REF)


def test_agenda_e_remove_horario_da_lista(con):
    marcar(con)
    assert "10:00" not in regras.horarios_livres(con, "corte", TERCA, ref=REF)


def test_nao_permite_sobreposicao(con):
    marcar(con, time(10, 0), "corte_e_barba")
    with pytest.raises(regras.ErroAgenda, match="ocupado"):
        marcar(con, time(10, 30))
    marcar(con, time(11, 0))  # encostado no anterior é permitido


@pytest.mark.parametrize("dia,hora", [
    (date(2030, 1, 6), time(10, 0)),   # passado
    (date(2030, 1, 13), time(10, 0)),  # domingo
    (TERCA, time(8, 30)),              # antes de abrir
    (TERCA, time(19, 0)),              # depois de fechar
    (TERCA, time(10, 15)),             # fora da grade
])
def test_recusa_horario_invalido(con, dia, hora):
    with pytest.raises(regras.ErroAgenda):
        marcar(con, hora, dia=dia)


def test_cancelamento_exige_telefone_certo(con):
    codigo = marcar(con)
    with pytest.raises(regras.ErroAgenda):
        regras.cancelar(con, codigo, "11 91111-1111")
    regras.cancelar(con, codigo, "11900000000")
    assert "10:00" in regras.horarios_livres(con, "corte", TERCA, ref=REF)


def test_api_exige_chave_e_responde(tmp_path, monkeypatch):
    monkeypatch.setenv("API_KEY", "teste")
    monkeypatch.setenv("BANCO", str(tmp_path / "api.db"))
    cliente = TestClient(app)
    dia = date.today() + timedelta(days=1)
    while dia.weekday() not in regras.DIAS_ABERTOS:
        dia += timedelta(days=1)
    corpo = {"servico": "corte", "data": dia.isoformat()}
    assert cliente.post("/horarios", json=corpo).status_code == 401
    resposta = cliente.post("/horarios", json=corpo, headers={"X-API-Key": "teste"})
    assert resposta.json()["ok"] is True
