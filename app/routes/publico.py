"""Questionário narrativo público (GET /q/<token>)."""
from flask import Blueprint, render_template

from app.models import AcaoEducacional, Indicador

bp = Blueprint("publico", __name__)

ORDEM_DIMENSOES = {"CO": 0, "AA": 1, "PA": 2}


@bp.route("/q/<token>")
def questionario(token):
    acao = AcaoEducacional.query.filter_by(token_acesso=token).first()
    if acao is None:
        return render_template("publico/nao_encontrado.html"), 404

    indicadores = Indicador.query.filter_by(ativo=True).join(Indicador.dimensao).all()
    indicadores.sort(key=lambda i: (ORDEM_DIMENSOES[i.dimensao.codigo], i.ordem))

    indicadores_dados = [
        {
            "id": indicador.id,
            "codigo": indicador.codigo,
            "dimensao_codigo": indicador.dimensao.codigo,
            "dimensao_nome": indicador.dimensao.nome,
            "nome": indicador.nome,
            "cenario_narrativo": indicador.cenario_narrativo,
            "afirmacao": indicador.afirmacao,
        }
        for indicador in indicadores
    ]

    return render_template(
        "publico/questionario.html",
        acao=acao,
        encerrada=acao.status != "coletando",
        indicadores_dados=indicadores_dados,
    )
