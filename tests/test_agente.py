"""Testes do agente (mock da API): payload de entrada, parsing feliz, retry
em JSON inválido e falha definitiva após a retentativa.
"""
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.services.agente import RelatorioInvalidoError, gerar_relatorio, montar_payload

RELATORIO_VALIDO = {
    "diagnostico_publico_alvo": "Panorama coletivo do público-alvo.",
    "leitura_por_dimensao": {
        "cultura_organizacional": "Análise da cultura organizacional.",
        "autonomia_aprendizagem": "Análise da autonomia da aprendizagem.",
        "preferencias": "Leitura do ranking de preferências.",
    },
    "estrategia_educacional": {
        "cenario": "Alta x Moderada",
        "nome": "Redução gradual da mediação",
        "detalhamento": "Como aplicar a estratégia neste contexto.",
    },
    "recomendacoes_andragogicas": [
        {"recomendacao": "Recomendação 1", "fundamentacao": "Andragogia (Knowles)"}
    ],
    "objetos_de_aprendizagem_sugeridos": [
        {
            "formato": "Simulação prática",
            "vinculo_pa": "PA2",
            "descricao": "Descrição do objeto.",
            "papel_na_trilha": "Papel na trilha.",
        }
    ],
    "esboco_trilha": [
        {
            "etapa": 1,
            "titulo": "Etapa inicial",
            "objetivo": "Objetivo da etapa.",
            "formatos": ["PA2", "PA1"],
            "nivel_mediacao": "medio",
        }
    ],
    "alertas_e_limitacoes": ["AA3 destoa da média da dimensão."],
    "perguntas_para_o_designer": ["Existe apoio da liderança para a trilha?"],
}


def _consolidacao_fake():
    escores = {
        "CO": {"escore": 3.7, "indicadores": {"CO1": 4.1, "CO2": 3.2, "CO3": 3.9, "CO4": 3.6}},
        "AA": {"escore": 2.8, "indicadores": {"AA1": 3.1, "AA2": 2.9, "AA3": 2.4}},
        "PA": {"indicadores": {"PA1": 4.0, "PA2": 4.3, "PA3": 3.4, "PA4": 3.1}},
    }
    ranking = [
        {"posicao": 1, "codigo": "PA2", "nome": "Aprendizagem Baseada na Prática", "escore": 4.3, "empate": False},
        {"posicao": 2, "codigo": "PA1", "nome": "Recursos Audiovisuais", "escore": 4.0, "empate": False},
        {"posicao": 3, "codigo": "PA3", "nome": "Aprendizagem Colaborativa", "escore": 3.4, "empate": False},
        {"posicao": 4, "codigo": "PA4", "nome": "Leitura e Reflexão", "escore": 3.1, "empate": False},
    ]
    return SimpleNamespace(
        escores_json=json.dumps(escores),
        ranking_pa=json.dumps(ranking),
        faixa_co="Alta",
        faixa_aa="Moderada",
        n_respondentes=42,
        acao=SimpleNamespace(
            titulo="Capacitação em Atendimento — Setor X",
            publico_alvo="45 colaboradores administrativos",
        ),
        cenario=SimpleNamespace(estrategia="Redução gradual da mediação"),
    )


def _resposta_com_texto(texto):
    return SimpleNamespace(content=[SimpleNamespace(type="text", text=texto)])


@pytest.fixture
def payload_exemplo():
    return montar_payload(_consolidacao_fake())


def test_montar_payload_monta_contrato_esperado(payload_exemplo):
    assert payload_exemplo["acao_educacional"] == {
        "titulo": "Capacitação em Atendimento — Setor X",
        "publico_alvo": "45 colaboradores administrativos",
        "n_respondentes": 42,
    }
    assert payload_exemplo["escores"]["CO"]["escore"] == 3.7
    assert payload_exemplo["escores"]["CO"]["faixa"] == "Alta"
    assert payload_exemplo["escores"]["CO"]["indicadores"]["CO2"] == 3.2
    assert payload_exemplo["escores"]["AA"]["faixa"] == "Moderada"
    assert [item["codigo"] for item in payload_exemplo["escores"]["PA"]["ranking"]] == [
        "PA2", "PA1", "PA3", "PA4",
    ]
    assert payload_exemplo["cenario_matriz"] == {
        "faixa_co": "Alta",
        "faixa_aa": "Moderada",
        "estrategia": "Redução gradual da mediação",
    }


@patch("app.services.agente.anthropic.Anthropic")
def test_gerar_relatorio_parsing_feliz(mock_anthropic_cls, monkeypatch, payload_exemplo):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "chave-de-teste")
    mock_cliente = mock_anthropic_cls.return_value
    mock_cliente.messages.create.return_value = _resposta_com_texto(
        json.dumps(RELATORIO_VALIDO, ensure_ascii=False)
    )

    resultado = gerar_relatorio(payload_exemplo)

    assert resultado["estrategia_educacional"]["nome"] == "Redução gradual da mediação"
    assert resultado["esboco_trilha"][0]["nivel_mediacao"] == "medio"
    assert mock_cliente.messages.create.call_count == 1

    kwargs = mock_cliente.messages.create.call_args.kwargs
    assert kwargs["model"] == "claude-sonnet-4-6"
    assert kwargs["max_tokens"] == 4000
    assert "Dados consolidados" in kwargs["messages"][0]["content"]


@patch("app.services.agente.anthropic.Anthropic")
def test_gerar_relatorio_retry_em_json_invalido(mock_anthropic_cls, monkeypatch, payload_exemplo):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "chave-de-teste")
    mock_cliente = mock_anthropic_cls.return_value
    mock_cliente.messages.create.side_effect = [
        _resposta_com_texto("isto não é um JSON válido"),
        _resposta_com_texto(json.dumps(RELATORIO_VALIDO, ensure_ascii=False)),
    ]

    resultado = gerar_relatorio(payload_exemplo)

    assert resultado["diagnostico_publico_alvo"] == RELATORIO_VALIDO["diagnostico_publico_alvo"]
    assert mock_cliente.messages.create.call_count == 2

    segunda_mensagem = mock_cliente.messages.create.call_args_list[1].kwargs["messages"][0]["content"]
    assert "não é um JSON válido" in segunda_mensagem


@patch("app.services.agente.anthropic.Anthropic")
def test_gerar_relatorio_falha_definitiva_apos_retentativa(mock_anthropic_cls, monkeypatch, payload_exemplo):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "chave-de-teste")
    mock_cliente = mock_anthropic_cls.return_value
    mock_cliente.messages.create.side_effect = [
        _resposta_com_texto("isto não é json"),
        _resposta_com_texto("ainda não é json"),
    ]

    with pytest.raises(RelatorioInvalidoError):
        gerar_relatorio(payload_exemplo)

    assert mock_cliente.messages.create.call_count == 2


def test_gerar_relatorio_modo_demonstracao_sem_api_key(monkeypatch, payload_exemplo):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    with patch("app.services.agente.anthropic.Anthropic") as mock_anthropic_cls:
        resultado = gerar_relatorio(payload_exemplo)
        mock_anthropic_cls.assert_not_called()

    assert "DEMONSTRAÇÃO" in resultado["diagnostico_publico_alvo"]
    assert resultado["estrategia_educacional"]["nome"] == "Redução gradual da mediação"
