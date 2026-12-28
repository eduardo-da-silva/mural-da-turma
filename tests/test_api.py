def test_health_nao_depende_do_banco(client):
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_ready_com_banco_disponivel(client):
    resposta = client.get("/ready")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ready"}


def test_version_padrao_e_dev(client, monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)
    assert client.get("/version").json() == {"version": "dev"}


def test_version_le_a_variavel_de_ambiente(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc1234")
    assert client.get("/version").json() == {"version": "abc1234"}


def test_lista_vazia_no_inicio(client):
    assert client.get("/recados").json() == []


def test_cria_e_lista_recado(client):
    resposta = client.post("/recados", json={"autor": "Ana", "texto": "Olá, turma!"})
    assert resposta.status_code == 201
    criado = resposta.json()
    assert criado["autor"] == "Ana"
    assert criado["texto"] == "Olá, turma!"
    assert isinstance(criado["id"], int)

    lista = client.get("/recados").json()
    assert [r["texto"] for r in lista] == ["Olá, turma!"]


def test_recado_vazio_e_rejeitado(client):
    resposta = client.post("/recados", json={"autor": "Ana", "texto": ""})
    assert resposta.status_code == 422


def test_pagina_inicial_e_html(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "Mural da Turma" in resposta.text
