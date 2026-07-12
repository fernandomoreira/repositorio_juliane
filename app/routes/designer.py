"""Painel do Designer Instrucional (autenticado)."""
import json
import secrets

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import func

from app import db
from app.models import AcaoEducacional, AuditoriaEdicao, Consolidacao, Relatorio, Resposta, Usuario

bp = Blueprint("designer", __name__, url_prefix="/designer")

ORDEM_CODIGOS_INDICADOR = [
    "CO1", "CO2", "CO3", "CO4",
    "AA1", "AA2", "AA3",
    "PA1", "PA2", "PA3", "PA4",
]
COR_POR_DIMENSAO = {"CO": "#2563eb", "AA": "#059669", "PA": "#7c3aed"}


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("designer.painel"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        senha = request.form.get("senha") or ""

        usuario = Usuario.query.filter_by(email=email).first()
        if usuario is None or not usuario.check_senha(senha):
            flash("E-mail ou senha inválidos.", "erro")
            return render_template("designer/login.html"), 401

        login_user(usuario)
        return redirect(url_for("designer.painel"))

    return render_template("designer/login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("designer.login"))


@bp.route("/")
@login_required
def painel():
    acoes = (
        db.session.query(
            AcaoEducacional,
            func.count(func.distinct(Resposta.sessao_uuid)),
        )
        .outerjoin(Resposta, Resposta.acao_id == AcaoEducacional.id)
        .group_by(AcaoEducacional.id)
        .order_by(AcaoEducacional.criada_em.desc())
        .all()
    )
    return render_template("designer/painel.html", acoes=acoes)


@bp.route("/acoes/nova", methods=["GET", "POST"])
@login_required
def nova_acao():
    if request.method == "POST":
        titulo = (request.form.get("titulo") or "").strip()
        if not titulo:
            flash("O título é obrigatório.", "erro")
            return render_template("designer/nova_acao.html")

        acao = AcaoEducacional(
            titulo=titulo,
            descricao=(request.form.get("descricao") or "").strip() or None,
            publico_alvo=(request.form.get("publico_alvo") or "").strip() or None,
            token_acesso=secrets.token_urlsafe(24),
            status="coletando",
            designer_id=current_user.id,
        )
        db.session.add(acao)
        db.session.commit()

        link_publico = url_for("publico.questionario", token=acao.token_acesso, _external=True)
        return render_template("designer/nova_acao.html", link_publico=link_publico)

    return render_template("designer/nova_acao.html")


@bp.route("/acoes/<int:acao_id>")
@login_required
def acao_detalhe(acao_id):
    acao = db.session.get(AcaoEducacional, acao_id)
    if acao is None:
        abort(404)

    n_respondentes = (
        db.session.query(Resposta.sessao_uuid).filter_by(acao_id=acao.id).distinct().count()
    )
    link_publico = url_for("publico.questionario", token=acao.token_acesso, _external=True)

    consolidacao = None
    escores = None
    ranking = None
    relatorio = None
    grafico_labels = []
    grafico_valores = []
    grafico_cores = []

    if acao.status == "encerrada":
        consolidacao = (
            Consolidacao.query.filter_by(acao_id=acao.id)
            .order_by(Consolidacao.gerada_em.desc())
            .first()
        )
        if consolidacao:
            escores = json.loads(consolidacao.escores_json)
            ranking = json.loads(consolidacao.ranking_pa)

            for dimensao in ("CO", "AA", "PA"):
                for codigo in sorted(escores[dimensao]["indicadores"].keys()):
                    grafico_labels.append(codigo)
                    grafico_valores.append(round(escores[dimensao]["indicadores"][codigo], 2))
                    grafico_cores.append(COR_POR_DIMENSAO[dimensao])

            relatorio = (
                Relatorio.query.filter_by(consolidacao_id=consolidacao.id)
                .order_by(Relatorio.id.desc())
                .first()
            )

    return render_template(
        "designer/acao_detalhe.html",
        acao=acao,
        n_respondentes=n_respondentes,
        link_publico=link_publico,
        consolidacao=consolidacao,
        escores=escores,
        ranking=ranking,
        relatorio=relatorio,
        grafico_labels=grafico_labels,
        grafico_valores=grafico_valores,
        grafico_cores=grafico_cores,
    )


@bp.route("/relatorios/<int:relatorio_id>")
@login_required
def relatorio_revisao(relatorio_id):
    relatorio = db.session.get(Relatorio, relatorio_id)
    if relatorio is None:
        abort(404)

    consolidacao = relatorio.consolidacao
    acao = consolidacao.acao

    conteudo_agente = json.loads(relatorio.conteudo_agente)
    conteudo_atual = json.loads(relatorio.conteudo_atual)
    n_alteracoes = AuditoriaEdicao.query.filter_by(relatorio_id=relatorio.id).count()

    return render_template(
        "designer/relatorio_revisao.html",
        relatorio=relatorio,
        acao=acao,
        consolidacao=consolidacao,
        conteudo_agente=conteudo_agente,
        conteudo_atual=conteudo_atual,
        n_alteracoes=n_alteracoes,
    )
