"""Testes de validação do endpoint POST /api/respostas."""
import pytest

from app import db
from app.models import AcaoEducacional, Indicador, Resposta, Usuario
from app.seed import popular_banco

SESSAO_UUID_VALIDA = "11111111-1111-4111-8111-111111111111"


@pytest.fixture
def indicadores(app):
    popular_banco()
    return Indicador.query.filter_by(ativo=True).all()


@pytest.fixture
def acao(app, indicadores):
    designer = Usuario.query.first()
    acao = AcaoEducacional(
        titulo="Ação de teste",
        publico_alvo="Equipe de teste",
        token_acesso="token-teste-123",
        status="coletando",
        designer_id=designer.id,
    )
    db.session.add(acao)
    db.session.commit()
    return acao


def payload_valido(acao, indicadores, sessao_uuid=SESSAO_UUID_VALIDA):
    return {
        "token": acao.token_acesso,
        "sessao_uuid": sessao_uuid,
        "respostas": [{"indicador_id": i.id, "valor": 4} for i in indicadores],
    }


def test_envio_valido_persiste_todas_as_respostas(client, acao, indicadores):
    resposta = client.post("/api/respostas", json=payload_valido(acao, indicadores))

    assert resposta.status_code == 201
    assert Resposta.query.count() == len(indicadores)
    respostas_gravadas = Resposta.query.all()
    assert all(r.sessao_uuid == SESSAO_UUID_VALIDA for r in respostas_gravadas)
    assert "Set-Cookie" not in resposta.headers


def test_rejeita_token_ausente(client, indicadores):
    resposta = client.post(
        "/api/respostas",
        json={"sessao_uuid": SESSAO_UUID_VALIDA, "respostas": [{"indicador_id": 1, "valor": 3}]},
    )

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_token_inexistente(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    dados["token"] = "token-que-nao-existe"

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 404
    assert Resposta.query.count() == 0


def test_rejeita_acao_encerrada(client, acao, indicadores):
    acao.status = "encerrada"
    db.session.commit()

    resposta = client.post("/api/respostas", json=payload_valido(acao, indicadores))

    assert resposta.status_code == 409
    assert Resposta.query.count() == 0


def test_rejeita_quando_faltam_indicadores(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    dados["respostas"] = dados["respostas"][:-1]

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


@pytest.mark.parametrize("valor_invalido", [0, 6, -1, "4", None, 3.5, True])
def test_rejeita_valor_fora_da_escala(client, acao, indicadores, valor_invalido):
    dados = payload_valido(acao, indicadores)
    dados["respostas"][0]["valor"] = valor_invalido

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_indicador_inexistente(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    dados["respostas"][0]["indicador_id"] = 999999

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_sessao_uuid_ausente(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    del dados["sessao_uuid"]

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_indicador_respondido_duas_vezes(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    dados["respostas"].append(dict(dados["respostas"][0]))

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_corpo_sem_json(client, acao):
    resposta = client.post("/api/respostas", data="não é json", content_type="text/plain")

    assert resposta.status_code == 400
    assert Resposta.query.count() == 0


def test_rejeita_lista_de_respostas_vazia(client, acao, indicadores):
    dados = payload_valido(acao, indicadores)
    dados["respostas"] = []

    resposta = client.post("/api/respostas", json=dados)

    assert resposta.status_code == 400
