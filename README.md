# IndicaDI

Protótipo acadêmico funcional de apoio ao Designer Instrucional (DI), baseado
no modelo conceitual de uma dissertação de mestrado — aplicação inteligente
orientada por indicadores culturais para personalização da aprendizagem
corporativa (Borges, 2026, PPGIT/IFMG).

A documentação técnica completa (dimensões, indicadores, faixas de
classificação, matriz de decisão, modelo de dados e contratos do agente de
IA) está em [`documentacao-tecnica.md`](./documentacao-tecnica.md). As
instruções de condução do desenvolvimento via Claude Code estão em
[`prompt-claude-code.md`](./prompt-claude-code.md) e as regras do projeto em
[`CLAUDE.md`](./CLAUDE.md).

## Status

🚧 Em desenvolvimento — Fase 0 concluída (estrutura inicial do projeto).

## Como rodar

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
pip install -r requirements.txt
cp .env.example .env          # preencher ANTHROPIC_API_KEY (opcional em modo demonstração)
flask --app app:create_app run
```

## Como rodar os testes

```bash
pytest
```

## Princípios do projeto

1. A IA recomenda, o humano decide — todo relatório nasce como `rascunho` e
   só é exportado após validação do Designer Instrucional.
2. A matriz de decisão (CO × AA → estratégia) é aplicada de forma
   determinística em Python, antes da chamada ao LLM.
3. Respostas dos colaboradores são anônimas.
4. Indicadores, cenários narrativos e matriz vivem no banco de dados.
5. Todo o texto da interface e do relatório é em português brasileiro.
