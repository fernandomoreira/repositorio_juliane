"""Endpoints JSON (respostas, ações, relatórios)."""
import json

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from app import db
from app.models import AcaoEducacional, Consolidacao, Indicador, Relatorio, Resposta
from app.services.agente import RelatorioInvalidoError, gerar_relatorio, modo_demonstracao_ativo, montar_payload
from app.services.calculo import classificar, escores_por_dimensao, escores_por_indicador, ranking_pa
from app.services.matriz import obter_cenario

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/respostas", methods=["POST"])
def criar_respostas():
    dados = request.get_json(silent=True)
    if dados is None:
        return jsonify(erro="Corpo da requisição deve ser um JSON válido."), 400

    token = dados.get("token")
    sessao_uuid = dados.get("sessao_uuid")
    respostas = dados.get("respostas")

    if not token or not isinstance(token, str):
        return jsonify(erro="Campo 'token' é obrigatório."), 400
    if not sessao_uuid or not isinstance(sessao_uuid, str):
        return jsonify(erro="Campo 'sessao_uuid' é obrigatório."), 400
    if not isinstance(respostas, list) or not respostas:
        return jsonify(erro="Campo 'respostas' deve ser uma lista não vazia."), 400

    acao = AcaoEducacional.query.filter_by(token_acesso=token).first()
    if acao is None:
        return jsonify(erro="Ação educacional não encontrada."), 404
    if acao.status != "coletando":
        return jsonify(erro="A coleta desta ação educacional já foi encerrada."), 409

    indicadores_ativos = {i.id: i for i in Indicador.query.filter_by(ativo=True).all()}

    valores_por_indicador = {}
    for item in respostas:
        if not isinstance(item, dict):
            return jsonify(erro="Cada item de 'respostas' deve ser um objeto."), 400

        indicador_id = item.get("indicador_id")
        valor = item.get("valor")

        if indicador_id not in indicadores_ativos:
            return jsonify(erro=f"Indicador inválido: {indicador_id!r}."), 400
        if isinstance(valor, bool) or not isinstance(valor, int) or not (1 <= valor <= 5):
            return (
                jsonify(
                    erro=(
                        f"Valor inválido para o indicador {indicador_id}: "
                        "deve ser um inteiro entre 1 e 5."
                    )
                ),
                400,
            )
        if indicador_id in valores_por_indicador:
            return jsonify(erro=f"Indicador {indicador_id} respondido mais de uma vez."), 400

        valores_por_indicador[indicador_id] = valor

    faltantes = set(indicadores_ativos) - set(valores_por_indicador)
    if faltantes:
        return (
            jsonify(
                erro="Todos os indicadores devem ser respondidos.",
                indicadores_faltantes=sorted(faltantes),
            ),
            400,
        )

    for indicador_id, valor in valores_por_indicador.items():
        db.session.add(
            Resposta(
                acao_id=acao.id,
                sessao_uuid=sessao_uuid,
                indicador_id=indicador_id,
                valor=valor,
            )
        )
    db.session.commit()

    return jsonify(status="ok", n_respostas=len(valores_por_indicador)), 201


@bp.route("/acoes/<int:acao_id>/encerrar", methods=["POST"])
@login_required
def encerrar_acao(acao_id):
    acao = db.session.get(AcaoEducacional, acao_id)
    if acao is None:
        return jsonify(erro="Ação educacional não encontrada."), 404
    if acao.status != "coletando":
        return jsonify(erro="Esta ação educacional já foi encerrada."), 409

    n_respondentes = (
        db.session.query(Resposta.sessao_uuid)
        .filter_by(acao_id=acao.id)
        .distinct()
        .count()
    )
    if n_respondentes == 0:
        return jsonify(erro="Não é possível encerrar uma ação sem respostas."), 400

    escores_indicadores = escores_por_indicador(acao.id)
    escores_dimensoes = escores_por_dimensao(escores_indicadores)

    faixa_co = classificar(escores_dimensoes["CO"]["escore"])
    faixa_aa = classificar(escores_dimensoes["AA"]["escore"])
    ranking = ranking_pa(escores_indicadores)
    cenario = obter_cenario(faixa_co, faixa_aa)

    escores_json = {
        "CO": escores_dimensoes["CO"],
        "AA": escores_dimensoes["AA"],
        "PA": escores_dimensoes["PA"],
    }

    consolidacao = Consolidacao(
        acao_id=acao.id,
        n_respondentes=n_respondentes,
        escores_json=json.dumps(escores_json, ensure_ascii=False),
        faixa_co=faixa_co,
        faixa_aa=faixa_aa,
        ranking_pa=json.dumps(ranking, ensure_ascii=False),
        cenario_id=cenario.id,
    )
    acao.status = "encerrada"
    db.session.add(consolidacao)
    db.session.commit()

    return (
        jsonify(
            status="ok",
            consolidacao_id=consolidacao.id,
            n_respondentes=n_respondentes,
            faixa_co=faixa_co,
            faixa_aa=faixa_aa,
            ranking_pa=ranking,
            cenario={
                "faixa_co": cenario.faixa_co,
                "faixa_aa": cenario.faixa_aa,
                "estrategia": cenario.estrategia,
                "descricao": cenario.descricao,
            },
        ),
        200,
    )


@bp.route("/acoes/<int:acao_id>/gerar-relatorio", methods=["POST"])
@login_required
def gerar_relatorio_acao(acao_id):
    acao = db.session.get(AcaoEducacional, acao_id)
    if acao is None:
        return jsonify(erro="Ação educacional não encontrada."), 404
    if acao.status != "encerrada":
        return (
            jsonify(erro="A ação precisa estar encerrada e consolidada antes de gerar o relatório."),
            400,
        )

    consolidacao = (
        Consolidacao.query.filter_by(acao_id=acao.id)
        .order_by(Consolidacao.gerada_em.desc())
        .first()
    )
    if consolidacao is None:
        return jsonify(erro="Nenhuma consolidação encontrada para esta ação."), 400

    dados_requisicao = request.get_json(silent=True) or {}
    confirmar_nova_geracao = bool(dados_requisicao.get("confirmar_nova_geracao"))

    rascunho_existente = (
        Relatorio.query.filter_by(consolidacao_id=consolidacao.id, status="rascunho")
        .order_by(Relatorio.id.desc())
        .first()
    )
    if rascunho_existente is not None and not confirmar_nova_geracao:
        return (
            jsonify(
                erro="Já existe um relatório em rascunho para esta consolidação.",
                relatorio_id=rascunho_existente.id,
                requer_confirmacao=True,
            ),
            409,
        )

    payload = montar_payload(consolidacao)

    try:
        conteudo_relatorio = gerar_relatorio(payload)
    except RelatorioInvalidoError as erro:
        return jsonify(erro=str(erro)), 502

    conteudo_json = json.dumps(conteudo_relatorio, ensure_ascii=False)
    relatorio = Relatorio(
        consolidacao_id=consolidacao.id,
        conteudo_agente=conteudo_json,
        conteudo_atual=conteudo_json,
        status="rascunho",
    )
    db.session.add(relatorio)
    db.session.commit()

    return (
        jsonify(
            status="ok",
            relatorio_id=relatorio.id,
            conteudo=conteudo_relatorio,
            modo_demonstracao=modo_demonstracao_ativo(),
        ),
        201,
    )
