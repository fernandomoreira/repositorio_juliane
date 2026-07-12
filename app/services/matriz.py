"""Aplicação determinística da matriz de decisão (CO x AA) — seção 4.4 da
documentação técnica. A combinação de faixas é resolvida em Python, antes de
qualquer chamada ao agente de IA.
"""
from app.models import MatrizDecisao


class CenarioNaoEncontradoError(Exception):
    """A combinação de faixas não existe na matriz de decisão."""


def obter_cenario(faixa_co, faixa_aa):
    """Retorna a linha da MatrizDecisao correspondente ao cenário
    (faixa_co, faixa_aa). Lança CenarioNaoEncontradoError se a combinação
    não estiver cadastrada na tabela matriz_decisao.
    """
    cenario = MatrizDecisao.query.filter_by(faixa_co=faixa_co, faixa_aa=faixa_aa).first()
    if cenario is None:
        raise CenarioNaoEncontradoError(
            f"Nenhum cenário cadastrado na matriz de decisão para "
            f"CO={faixa_co!r} x AA={faixa_aa!r}."
        )
    return cenario
