"""Testes do motor de cálculo (médias, limites de faixa, ranking PA com empate)."""
import pytest

from app import db
from app.models import AcaoEducacional, Indicador, Resposta, Usuario
from app.seed import popular_banco
from app.services.calculo import (
    classificar,
    escores_por_dimensao,
    escores_por_indicador,
    ranking_pa,
)


@pytest.mark.parametrize(
    "escore, esperado",
    [
        (1.0, "Baixa"),
        (2.49, "Baixa"),
        (2.494, "Baixa"),  # arredonda para 2.49
        (2.495, "Moderada"),  # arredonda para 2.50 (half-up)
        (2.50, "Moderada"),
        (3.49, "Moderada"),
        (3.494, "Moderada"),
        (3.495, "Alta"),  # arredonda para 3.50 (half-up)
        (3.50, "Alta"),
        (5.0, "Alta"),
    ],
)
def test_classificar_respeita_limites_das_faixas(escore, esperado):
    assert classificar(escore) == esperado


def test_ranking_pa_ordena_decrescente_e_marca_empate():
    escores_indicadores = {
        "PA1": {"codigo": "PA1", "nome": "Recursos Audiovisuais", "dimensao_codigo": "PA", "escore": 4.0},
        "PA2": {"codigo": "PA2", "nome": "Aprendizagem Baseada na Prática", "dimensao_codigo": "PA", "escore": 4.5},
        "PA3": {"codigo": "PA3", "nome": "Aprendizagem Colaborativa", "dimensao_codigo": "PA", "escore": 4.0},
        "PA4": {"codigo": "PA4", "nome": "Leitura e Reflexão", "dimensao_codigo": "PA", "escore": 3.0},
        "CO1": {"codigo": "CO1", "nome": "x", "dimensao_codigo": "CO", "escore": 5.0},
    }

    ranking = ranking_pa(escores_indicadores)

    assert [item["codigo"] for item in ranking] == ["PA2", "PA1", "PA3", "PA4"]
    assert [item["posicao"] for item in ranking] == [1, 2, 2, 4]

    por_codigo = {item["codigo"]: item for item in ranking}
    assert por_codigo["PA2"]["empate"] is False
    assert por_codigo["PA1"]["empate"] is True
    assert por_codigo["PA3"]["empate"] is True
    assert por_codigo["PA4"]["empate"] is False


def test_escores_por_dimensao_calcula_media_dos_indicadores():
    escores_indicadores = {
        "CO1": {"codigo": "CO1", "dimensao_codigo": "CO", "escore": 4.0},
        "CO2": {"codigo": "CO2", "dimensao_codigo": "CO", "escore": 2.0},
        "AA1": {"codigo": "AA1", "dimensao_codigo": "AA", "escore": 3.0},
    }

    resultado = escores_por_dimensao(escores_indicadores)

    assert resultado["CO"]["escore"] == pytest.approx(3.0)
    assert resultado["CO"]["indicadores"] == {"CO1": 4.0, "CO2": 2.0}
    assert resultado["AA"]["escore"] == pytest.approx(3.0)


def test_escores_por_indicador_calcula_media_das_respostas(app):
    popular_banco()
    designer = Usuario.query.first()
    acao = AcaoEducacional(
        titulo="Ação de teste",
        token_acesso="token-calculo",
        status="coletando",
        designer_id=designer.id,
    )
    db.session.add(acao)
    db.session.commit()

    co1 = Indicador.query.filter_by(codigo="CO1").first()
    for valor, sessao in [(5, "s1"), (3, "s2"), (4, "s3")]:
        db.session.add(
            Resposta(acao_id=acao.id, sessao_uuid=sessao, indicador_id=co1.id, valor=valor)
        )
    db.session.commit()

    escores = escores_por_indicador(acao.id)

    assert escores["CO1"]["escore"] == pytest.approx(4.0)
    assert escores["CO1"]["n_respostas"] == 3
    assert escores["CO1"]["dimensao_codigo"] == "CO"
