"""Workflow de estados do relatório do agente (seção 1.3 da documentação):

    rascunho -> em_revisao (primeira edição salva)
    rascunho|em_revisao -> validado (registra validado_por e validado_em)
    rascunho|em_revisao -> rejeitado (exige justificativa)
    validado -> imutável

Cada edição efetivamente aplicada grava um registro em AuditoriaEdicao com o
valor antes/depois do campo alterado.
"""
import json
from datetime import datetime, timezone

from app import db
from app.models import AuditoriaEdicao

CAMPOS_EDITAVEIS = (
    "diagnostico_publico_alvo",
    "leitura_por_dimensao",
    "estrategia_educacional",
    "recomendacoes_andragogicas",
    "objetos_de_aprendizagem_sugeridos",
    "esboco_trilha",
    "alertas_e_limitacoes",
    "perguntas_para_o_designer",
)

STATUS_EDITAVEIS = ("rascunho", "em_revisao")


class TransicaoInvalidaError(Exception):
    """A operação não é permitida no status atual do relatório."""


class JustificativaObrigatoriaError(Exception):
    """A rejeição de um relatório exige justificativa."""


def _agora():
    return datetime.now(timezone.utc)


def editar_relatorio(relatorio, novos_valores, usuario):
    """Aplica edições por seção ao conteudo_atual do relatório.

    Para cada campo editável presente em `novos_valores` cujo valor difira do
    atual, grava uma AuditoriaEdicao e atualiza conteudo_atual. Na primeira
    edição efetiva, transiciona rascunho -> em_revisao.
    """
    if relatorio.status not in STATUS_EDITAVEIS:
        raise TransicaoInvalidaError(
            f"Não é possível editar um relatório com status '{relatorio.status}'."
        )

    conteudo_atual = json.loads(relatorio.conteudo_atual)
    houve_alteracao = False

    for campo in CAMPOS_EDITAVEIS:
        if campo not in novos_valores:
            continue

        valor_depois = novos_valores[campo]
        valor_antes = conteudo_atual.get(campo)
        if valor_antes == valor_depois:
            continue

        db.session.add(
            AuditoriaEdicao(
                relatorio_id=relatorio.id,
                campo=campo,
                valor_antes=json.dumps(valor_antes, ensure_ascii=False),
                valor_depois=json.dumps(valor_depois, ensure_ascii=False),
                usuario_id=usuario.id,
            )
        )
        conteudo_atual[campo] = valor_depois
        houve_alteracao = True

    if houve_alteracao:
        relatorio.conteudo_atual = json.dumps(conteudo_atual, ensure_ascii=False)
        if relatorio.status == "rascunho":
            relatorio.status = "em_revisao"

    db.session.commit()
    return relatorio


def validar_relatorio(relatorio, usuario):
    """Transiciona rascunho|em_revisao -> validado, registrando quem e quando."""
    if relatorio.status not in STATUS_EDITAVEIS:
        raise TransicaoInvalidaError(
            f"Não é possível validar um relatório com status '{relatorio.status}'."
        )

    relatorio.status = "validado"
    relatorio.validado_por = usuario.id
    relatorio.validado_em = _agora()
    db.session.commit()
    return relatorio


def rejeitar_relatorio(relatorio, justificativa):
    """Transiciona rascunho|em_revisao -> rejeitado. Exige justificativa não vazia."""
    if relatorio.status not in STATUS_EDITAVEIS:
        raise TransicaoInvalidaError(
            f"Não é possível rejeitar um relatório com status '{relatorio.status}'."
        )
    if not justificativa or not justificativa.strip():
        raise JustificativaObrigatoriaError("A rejeição de um relatório exige justificativa.")

    relatorio.status = "rejeitado"
    relatorio.justificativa = justificativa.strip()
    db.session.commit()
    return relatorio
