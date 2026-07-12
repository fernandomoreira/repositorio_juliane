"""Testes do workflow de mediação humana (transições de estado, bloqueio de
exportação, justificativa obrigatória, auditoria).
"""
import json

import pytest

from app import db
from app.models import AcaoEducacional, AuditoriaEdicao, Consolidacao, Relatorio, Usuario
from app.seed import EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO, popular_banco
from app.services.matriz import obter_cenario
from app.services.relatorio import (
    JustificativaObrigatoriaError,
    TransicaoInvalidaError,
    editar_relatorio,
    rejeitar_relatorio,
    validar_relatorio,
)

CONTEUDO_INICIAL = {
    "diagnostico_publico_alvo": "Diagnóstico original do agente.",
    "leitura_por_dimensao": {
        "cultura_organizacional": "Leitura original CO.",
        "autonomia_aprendizagem": "Leitura original AA.",
        "preferencias": "Leitura original PA.",
    },
    "estrategia_educacional": {
        "cenario": "Alta x Moderada",
        "nome": "Redução gradual da mediação",
        "detalhamento": "Detalhamento original.",
    },
    "recomendacoes_andragogicas": [{"recomendacao": "R1", "fundamentacao": "F1"}],
    "objetos_de_aprendizagem_sugeridos": [
        {"formato": "Simulação", "vinculo_pa": "PA2", "descricao": "D1", "papel_na_trilha": "P1"}
    ],
    "esboco_trilha": [
        {"etapa": 1, "titulo": "T1", "objetivo": "O1", "formatos": ["PA2"], "nivel_mediacao": "medio"}
    ],
    "alertas_e_limitacoes": ["Alerta original."],
    "perguntas_para_o_designer": ["Pergunta original?"],
}


@pytest.fixture
def relatorio_rascunho(app):
    popular_banco()
    designer = Usuario.query.filter_by(email=EMAIL_DESIGNER_DEMO).first()

    acao = AcaoEducacional(
        titulo="Ação de teste do workflow",
        token_acesso="token-workflow",
        status="encerrada",
        designer_id=designer.id,
    )
    db.session.add(acao)
    db.session.commit()

    cenario = obter_cenario("Alta", "Moderada")
    consolidacao = Consolidacao(
        acao_id=acao.id,
        n_respondentes=10,
        escores_json=json.dumps(
            {
                "CO": {"escore": 3.7, "indicadores": {"CO1": 4.0}},
                "AA": {"escore": 2.8, "indicadores": {"AA1": 2.8}},
                "PA": {"indicadores": {"PA1": 4.0}},
            }
        ),
        faixa_co="Alta",
        faixa_aa="Moderada",
        ranking_pa=json.dumps(
            [{"posicao": 1, "codigo": "PA1", "nome": "x", "escore": 4.0, "empate": False}]
        ),
        cenario_id=cenario.id,
    )
    db.session.add(consolidacao)
    db.session.commit()

    conteudo_json = json.dumps(CONTEUDO_INICIAL, ensure_ascii=False)
    relatorio = Relatorio(
        consolidacao_id=consolidacao.id,
        conteudo_agente=conteudo_json,
        conteudo_atual=conteudo_json,
        status="rascunho",
    )
    db.session.add(relatorio)
    db.session.commit()

    return relatorio, designer


def _login(client, email, senha):
    return client.post("/designer/login", data={"email": email, "senha": senha})


# --- Transições de estado (camada de serviço) -------------------------------


def test_primeira_edicao_transiciona_rascunho_para_em_revisao(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho

    editar_relatorio(relatorio, {"diagnostico_publico_alvo": "Novo diagnóstico."}, designer)

    assert relatorio.status == "em_revisao"
    conteudo = json.loads(relatorio.conteudo_atual)
    assert conteudo["diagnostico_publico_alvo"] == "Novo diagnóstico."


def test_edicao_sem_alteracao_real_nao_muda_status_nem_audita(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho

    editar_relatorio(
        relatorio,
        {"diagnostico_publico_alvo": CONTEUDO_INICIAL["diagnostico_publico_alvo"]},
        designer,
    )

    assert relatorio.status == "rascunho"
    assert AuditoriaEdicao.query.filter_by(relatorio_id=relatorio.id).count() == 0


def test_validar_a_partir_de_rascunho(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho

    validar_relatorio(relatorio, designer)

    assert relatorio.status == "validado"
    assert relatorio.validado_por == designer.id
    assert relatorio.validado_em is not None


def test_validar_a_partir_de_em_revisao(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    editar_relatorio(relatorio, {"diagnostico_publico_alvo": "Editado."}, designer)
    assert relatorio.status == "em_revisao"

    validar_relatorio(relatorio, designer)

    assert relatorio.status == "validado"


def test_rejeitar_a_partir_de_rascunho(relatorio_rascunho):
    relatorio, _ = relatorio_rascunho

    rejeitar_relatorio(relatorio, "Falta considerar a área de vendas.")

    assert relatorio.status == "rejeitado"
    assert relatorio.justificativa == "Falta considerar a área de vendas."


def test_rejeitar_a_partir_de_em_revisao(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    editar_relatorio(relatorio, {"diagnostico_publico_alvo": "Editado."}, designer)

    rejeitar_relatorio(relatorio, "Motivo da rejeição.")

    assert relatorio.status == "rejeitado"


# --- Transições inválidas ----------------------------------------------------


def test_validado_e_imutavel_para_edicao(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    validar_relatorio(relatorio, designer)

    with pytest.raises(TransicaoInvalidaError):
        editar_relatorio(relatorio, {"diagnostico_publico_alvo": "Tentativa pós-validação."}, designer)


def test_validado_e_imutavel_para_validar_de_novo(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    validar_relatorio(relatorio, designer)

    with pytest.raises(TransicaoInvalidaError):
        validar_relatorio(relatorio, designer)


def test_validado_e_imutavel_para_rejeitar(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    validar_relatorio(relatorio, designer)

    with pytest.raises(TransicaoInvalidaError):
        rejeitar_relatorio(relatorio, "Justificativa qualquer.")


def test_rejeitado_e_imutavel(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    rejeitar_relatorio(relatorio, "Justificativa.")

    with pytest.raises(TransicaoInvalidaError):
        editar_relatorio(relatorio, {"diagnostico_publico_alvo": "x"}, designer)
    with pytest.raises(TransicaoInvalidaError):
        validar_relatorio(relatorio, designer)
    with pytest.raises(TransicaoInvalidaError):
        rejeitar_relatorio(relatorio, "Nova justificativa.")


# --- Justificativa obrigatória ------------------------------------------------


def test_rejeitar_exige_justificativa(relatorio_rascunho):
    relatorio, _ = relatorio_rascunho

    with pytest.raises(JustificativaObrigatoriaError):
        rejeitar_relatorio(relatorio, "")
    with pytest.raises(JustificativaObrigatoriaError):
        rejeitar_relatorio(relatorio, None)
    with pytest.raises(JustificativaObrigatoriaError):
        rejeitar_relatorio(relatorio, "   ")

    assert relatorio.status == "rascunho"


# --- Auditoria ----------------------------------------------------------------


def test_edicao_grava_auditoria_com_valores_antes_e_depois(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho

    editar_relatorio(
        relatorio,
        {"alertas_e_limitacoes": ["Novo alerta.", "Outro alerta."]},
        designer,
    )

    auditorias = AuditoriaEdicao.query.filter_by(relatorio_id=relatorio.id).all()
    assert len(auditorias) == 1
    auditoria = auditorias[0]
    assert auditoria.campo == "alertas_e_limitacoes"
    assert json.loads(auditoria.valor_antes) == CONTEUDO_INICIAL["alertas_e_limitacoes"]
    assert json.loads(auditoria.valor_depois) == ["Novo alerta.", "Outro alerta."]
    assert auditoria.usuario_id == designer.id


def test_edicoes_em_multiplos_campos_geram_uma_auditoria_por_campo(relatorio_rascunho):
    relatorio, designer = relatorio_rascunho

    editar_relatorio(
        relatorio,
        {
            "diagnostico_publico_alvo": "Diagnóstico revisado.",
            "alertas_e_limitacoes": ["Alerta revisado."],
        },
        designer,
    )

    campos_auditados = {
        a.campo for a in AuditoriaEdicao.query.filter_by(relatorio_id=relatorio.id).all()
    }
    assert campos_auditados == {"diagnostico_publico_alvo", "alertas_e_limitacoes"}


# --- Endpoints da API: edição, validação, rejeição ---------------------------


def test_endpoint_editar_atualiza_status_e_audita(client, relatorio_rascunho):
    relatorio, _ = relatorio_rascunho
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    novo_conteudo = dict(CONTEUDO_INICIAL)
    novo_conteudo["diagnostico_publico_alvo"] = "Diagnóstico editado via API."

    resposta = client.put(f"/api/relatorios/{relatorio.id}", json=novo_conteudo)

    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["relatorio_status"] == "em_revisao"
    assert corpo["n_alteracoes"] == 1


def test_endpoint_validar_apos_ja_validado_retorna_conflito(client, relatorio_rascunho):
    relatorio, _ = relatorio_rascunho
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    client.post(f"/api/relatorios/{relatorio.id}/validar")
    resposta = client.post(f"/api/relatorios/{relatorio.id}/validar")

    assert resposta.status_code == 409


def test_endpoint_rejeitar_exige_justificativa(client, relatorio_rascunho):
    relatorio, _ = relatorio_rascunho
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    resposta_sem_justificativa = client.post(f"/api/relatorios/{relatorio.id}/rejeitar", json={})
    assert resposta_sem_justificativa.status_code == 400

    resposta_ok = client.post(
        f"/api/relatorios/{relatorio.id}/rejeitar", json={"justificativa": "Motivo."}
    )
    assert resposta_ok.status_code == 200
    assert resposta_ok.get_json()["relatorio_status"] == "rejeitado"


# --- Exportação: só após validação -------------------------------------------


def test_export_bloqueado_sem_validacao(client, relatorio_rascunho):
    relatorio, _ = relatorio_rascunho
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    resposta = client.get(f"/api/relatorios/{relatorio.id}/export.pdf")

    assert resposta.status_code == 403


def test_export_bloqueado_para_rejeitado(client, relatorio_rascunho):
    relatorio, _ = relatorio_rascunho
    rejeitar_relatorio(relatorio, "Motivo.")
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    resposta = client.get(f"/api/relatorios/{relatorio.id}/export.pdf")

    assert resposta.status_code == 403


def test_export_funciona_apos_validacao(client, relatorio_rascunho):
    relatorio, designer = relatorio_rascunho
    validar_relatorio(relatorio, designer)
    _login(client, EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO)

    resposta = client.get(f"/api/relatorios/{relatorio.id}/export.pdf")

    assert resposta.status_code == 200
    assert resposta.content_type in ("application/pdf", "text/html; charset=utf-8")

    corpo = resposta.get_data(as_text=True) if "html" in resposta.content_type else ""
    if corpo:
        assert "Redução gradual da mediação" in corpo
        assert designer.nome in corpo
