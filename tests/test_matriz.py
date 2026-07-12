"""Testes das 9 combinações da matriz de decisão."""
import pytest

from app.seed import popular_banco
from app.services.matriz import CenarioNaoEncontradoError, obter_cenario

CENARIOS_ESPERADOS = {
    ("Baixa", "Baixa"): "Aprendizagem estruturada com alta mediação",
    ("Baixa", "Moderada"): "Estratégias híbridas com apoio gradual",
    ("Baixa", "Alta"): "Aprendizagem flexível e incentivo à autoaprendizagem",
    ("Moderada", "Baixa"): "Trilhas guiadas e acompanhamento contínuo",
    ("Moderada", "Moderada"): "Estratégias híbridas e colaborativas",
    ("Moderada", "Alta"): "Trilhas flexíveis e maior autonomia",
    ("Alta", "Baixa"): "Desenvolvimento progressivo da autonomia",
    ("Alta", "Moderada"): "Redução gradual da mediação",
    ("Alta", "Alta"): "Trilhas autodirigidas e personalizadas",
}


@pytest.mark.parametrize("faixa_co, faixa_aa", list(CENARIOS_ESPERADOS.keys()))
def test_obter_cenario_retorna_estrategia_esperada(app, faixa_co, faixa_aa):
    popular_banco()

    cenario = obter_cenario(faixa_co, faixa_aa)

    assert cenario.estrategia == CENARIOS_ESPERADOS[(faixa_co, faixa_aa)]
    assert cenario.descricao.strip() != ""


def test_obter_cenario_lanca_erro_para_combinacao_inexistente(app):
    popular_banco()

    with pytest.raises(CenarioNaoEncontradoError):
        obter_cenario("Baixa", "Inexistente")
