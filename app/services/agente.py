"""Serviço do Agente de Apoio à Personalização: monta o payload determinístico
(seção 7.1), chama a Claude API e valida estritamente a saída contra o schema
da seção 7.2. Sem ANTHROPIC_API_KEY, roda em modo demonstração (fixture fixa).
"""
import json
import logging
import os
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel, ValidationError

MODELO_AGENTE = "claude-sonnet-4-6"
MAX_TOKENS_RESPOSTA = 4000

DIRETORIO_APP = Path(__file__).resolve().parent.parent
CAMINHO_PROMPT_SISTEMA = DIRETORIO_APP / "prompts" / "agente_sistema.md"
CAMINHO_RELATORIO_DEMO = DIRETORIO_APP / "fixtures" / "relatorio_demo.json"

logger = logging.getLogger(__name__)


class RelatorioInvalidoError(Exception):
    """A saída do agente não pôde ser validada, mesmo após uma retentativa."""


# --- Contrato de SAÍDA (seção 7.2) ------------------------------------------


class LeituraPorDimensao(BaseModel):
    cultura_organizacional: str
    autonomia_aprendizagem: str
    preferencias: str


class EstrategiaEducacional(BaseModel):
    cenario: str
    nome: str
    detalhamento: str


class RecomendacaoAndragogica(BaseModel):
    recomendacao: str
    fundamentacao: str


class ObjetoAprendizagem(BaseModel):
    formato: str
    vinculo_pa: str
    descricao: str
    papel_na_trilha: str


class EtapaTrilha(BaseModel):
    etapa: int
    titulo: str
    objetivo: str
    formatos: list[str]
    nivel_mediacao: Literal["alto", "medio", "baixo"]


class RelatorioAgente(BaseModel):
    diagnostico_publico_alvo: str
    leitura_por_dimensao: LeituraPorDimensao
    estrategia_educacional: EstrategiaEducacional
    recomendacoes_andragogicas: list[RecomendacaoAndragogica]
    objetos_de_aprendizagem_sugeridos: list[ObjetoAprendizagem]
    esboco_trilha: list[EtapaTrilha]
    alertas_e_limitacoes: list[str]
    perguntas_para_o_designer: list[str]


ESQUEMA_SAIDA = RelatorioAgente.model_json_schema()


# --- Contrato de ENTRADA (seção 7.1) ----------------------------------------


def montar_payload(consolidacao):
    """Monta o payload de entrada do agente a partir de uma Consolidacao."""
    escores = json.loads(consolidacao.escores_json)
    ranking = json.loads(consolidacao.ranking_pa)

    return {
        "acao_educacional": {
            "titulo": consolidacao.acao.titulo,
            "publico_alvo": consolidacao.acao.publico_alvo,
            "n_respondentes": consolidacao.n_respondentes,
        },
        "escores": {
            "CO": {
                "escore": round(escores["CO"]["escore"], 2),
                "faixa": consolidacao.faixa_co,
                "indicadores": {
                    codigo: round(valor, 2)
                    for codigo, valor in escores["CO"]["indicadores"].items()
                },
            },
            "AA": {
                "escore": round(escores["AA"]["escore"], 2),
                "faixa": consolidacao.faixa_aa,
                "indicadores": {
                    codigo: round(valor, 2)
                    for codigo, valor in escores["AA"]["indicadores"].items()
                },
            },
            "PA": {
                "ranking": [
                    {
                        "codigo": item["codigo"],
                        "nome": item["nome"],
                        "escore": round(item["escore"], 2),
                    }
                    for item in ranking
                ]
            },
        },
        "cenario_matriz": {
            "faixa_co": consolidacao.faixa_co,
            "faixa_aa": consolidacao.faixa_aa,
            "estrategia": consolidacao.cenario.estrategia,
        },
    }


# --- Chamada ao agente e validação da saída ---------------------------------


def modo_demonstracao_ativo():
    """Verdadeiro quando não há ANTHROPIC_API_KEY configurada no ambiente."""
    return not bool(os.environ.get("ANTHROPIC_API_KEY"))


def _carregar_prompt_sistema():
    return CAMINHO_PROMPT_SISTEMA.read_text(encoding="utf-8")


def _montar_mensagem_usuario(payload):
    return (
        "Dados consolidados da ação educacional:\n"
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + "\n\nGere o relatório no schema de saída especificado."
        + "\n\nSchema de saída esperado (JSON Schema):\n"
        + json.dumps(ESQUEMA_SAIDA, ensure_ascii=False, indent=2)
    )


def _extrair_json(texto):
    """Remove cercas de código markdown (```json ... ```), caso o modelo as
    inclua apesar da instrução do prompt de sistema para não usá-las."""
    texto = texto.strip()
    if texto.startswith("```"):
        texto = texto.strip("`")
        if texto[:4].lower() == "json":
            texto = texto[4:]
    return texto.strip()


def _chamar_agente(mensagem_usuario, prompt_sistema):
    cliente = anthropic.Anthropic()
    resposta = cliente.messages.create(
        model=MODELO_AGENTE,
        max_tokens=MAX_TOKENS_RESPOSTA,
        system=prompt_sistema,
        messages=[{"role": "user", "content": mensagem_usuario}],
    )
    return next((bloco.text for bloco in resposta.content if bloco.type == "text"), "")


def _validar_saida(texto_bruto):
    dados = json.loads(_extrair_json(texto_bruto))
    return RelatorioAgente.model_validate(dados)


def _relatorio_demonstracao():
    with open(CAMINHO_RELATORIO_DEMO, encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    return RelatorioAgente.model_validate(dados)


def gerar_relatorio(payload):
    """Gera o relatório do agente para o payload informado.

    Sem ANTHROPIC_API_KEY, retorna a fixture de demonstração. Em caso de JSON
    inválido ou fora do schema, faz UMA retentativa anexando o erro; se falhar
    novamente, registra em log e lança RelatorioInvalidoError.
    """
    if modo_demonstracao_ativo():
        return _relatorio_demonstracao().model_dump()

    prompt_sistema = _carregar_prompt_sistema()
    mensagem_usuario = _montar_mensagem_usuario(payload)

    try:
        texto_bruto = _chamar_agente(mensagem_usuario, prompt_sistema)
        relatorio = _validar_saida(texto_bruto)
    except (json.JSONDecodeError, ValidationError) as erro:
        logger.warning("Saída do agente inválida na primeira tentativa: %s", erro)
        mensagem_retentativa = (
            mensagem_usuario
            + "\n\nSua resposta anterior não é um JSON válido no schema esperado.\n"
            + f"Erro de validação: {erro}\n\n"
            + "Corrija e responda novamente APENAS com o objeto JSON, sem markdown."
        )
        try:
            texto_bruto = _chamar_agente(mensagem_retentativa, prompt_sistema)
            relatorio = _validar_saida(texto_bruto)
        except (json.JSONDecodeError, ValidationError) as erro_retentativa:
            logger.error(
                "Falha ao validar saída do agente após retentativa: %s", erro_retentativa
            )
            raise RelatorioInvalidoError(
                "Não foi possível gerar o relatório: a resposta do agente de IA não "
                "seguiu o formato esperado, mesmo após uma nova tentativa. Tente "
                "gerar novamente ou acione o suporte técnico."
            ) from erro_retentativa

    return relatorio.model_dump()
