"""Motor de cálculo: escores por indicador/dimensão, classificação em faixas
e ranking de predominância da dimensão PA (seção 4 da documentação técnica).
"""
from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import func

from app import db
from app.models import Dimensao, Indicador, Resposta

LIMITE_BAIXA = Decimal("2.49")
LIMITE_MODERADA = Decimal("3.49")


def escores_por_indicador(acao_id):
    """Retorna, para cada indicador com respostas na ação, a média aritmética
    das respostas (escore_indicador), indexada pelo código do indicador.
    """
    linhas = (
        db.session.query(
            Indicador.id,
            Indicador.codigo,
            Indicador.nome,
            Dimensao.codigo.label("dimensao_codigo"),
            func.avg(Resposta.valor).label("media"),
            func.count(Resposta.valor).label("n_respostas"),
        )
        .join(Resposta, Resposta.indicador_id == Indicador.id)
        .join(Dimensao, Dimensao.id == Indicador.dimensao_id)
        .filter(Resposta.acao_id == acao_id)
        .group_by(Indicador.id, Indicador.codigo, Indicador.nome, Dimensao.codigo)
        .all()
    )

    return {
        linha.codigo: {
            "id": linha.id,
            "codigo": linha.codigo,
            "nome": linha.nome,
            "dimensao_codigo": linha.dimensao_codigo,
            "escore": float(linha.media),
            "n_respostas": linha.n_respostas,
        }
        for linha in linhas
    }


def escores_por_dimensao(escores_indicadores):
    """Agrupa os escores de indicadores por dimensão e calcula
    escore_dimensao(D) = média aritmética dos escores dos indicadores de D.
    """
    agrupado = defaultdict(list)
    for dados in escores_indicadores.values():
        agrupado[dados["dimensao_codigo"]].append(dados)

    resultado = {}
    for codigo_dimensao, indicadores in agrupado.items():
        media = sum(i["escore"] for i in indicadores) / len(indicadores)
        resultado[codigo_dimensao] = {
            "escore": media,
            "indicadores": {i["codigo"]: i["escore"] for i in indicadores},
        }
    return resultado


def classificar(escore):
    """Classifica um escore em 'Baixa' | 'Moderada' | 'Alta' (faixas da
    seção 4.2). O escore é arredondado para 2 casas com Decimal e
    arredondamento half-up ANTES da comparação com os limites, evitando
    problemas de imprecisão de ponto flutuante nos limites das faixas.
    """
    valor = Decimal(str(escore)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    if valor <= LIMITE_BAIXA:
        return "Baixa"
    if valor <= LIMITE_MODERADA:
        return "Moderada"
    return "Alta"


def ranking_pa(escores_indicadores):
    """Ordena os indicadores da dimensão PA por escore decrescente,
    retornando a posição de cada um e marcando empates (mesma posição).
    """
    indicadores_pa = [
        dados for dados in escores_indicadores.values() if dados["dimensao_codigo"] == "PA"
    ]
    indicadores_pa.sort(key=lambda i: i["escore"], reverse=True)

    ranking = []
    posicao_atual = 0
    escore_anterior = None
    for posicao, dados in enumerate(indicadores_pa, start=1):
        if escore_anterior is None or dados["escore"] != escore_anterior:
            posicao_atual = posicao
        ranking.append(
            {
                "posicao": posicao_atual,
                "codigo": dados["codigo"],
                "nome": dados["nome"],
                "escore": dados["escore"],
            }
        )
        escore_anterior = dados["escore"]

    contagem_por_posicao = Counter(item["posicao"] for item in ranking)
    for item in ranking:
        item["empate"] = contagem_por_posicao[item["posicao"]] > 1

    return ranking
