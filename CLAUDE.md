# CLAUDE.md — IndicaDI

Instruções de projeto para o Claude Code. Leia também `documentacao-tecnica.md`
na raiz — ela é a fonte da verdade sobre dimensões, indicadores, faixas,
matriz de decisão, modelo de dados e contratos do agente.

## Resumo do domínio

O IndicaDI é um protótipo acadêmico funcional de apoio ao Designer
Instrucional (DI), baseado no modelo conceitual de uma dissertação de
mestrado (aplicação inteligente orientada por indicadores culturais para
personalização da aprendizagem corporativa — Borges, 2026, PPGIT/IFMG).

A aplicação: (1) coleta percepções anônimas de colaboradores via
questionário narrativo (storytelling + Likert 1–5) em três dimensões —
Cultura Organizacional (CO1–CO4), Autonomia da Aprendizagem (AA1–AA3) e
Preferência de Aprendizagem (PA1–PA4); (2) consolida escores por indicador
e por dimensão; (3) classifica CO e AA em Baixa/Moderada/Alta e ordena PA
por predominância; (4) aplica deterministicamente uma matriz de decisão
(9 cenários CO × AA) para definir a estratégia educacional; (5) aciona um
Agente de Apoio à Personalização (Claude API) que gera um relatório de
recomendações em formato estruturado; (6) submete o relatório ao Designer
Instrucional para revisão, edição, validação ou rejeição antes de qualquer
exportação.

## Princípios inegociáveis do projeto

1. **A IA recomenda, o humano decide.** Todo relatório do agente nasce com
   status `rascunho` e só pode ser exportado após validação explícita do
   Designer Instrucional. Isso é implementado como máquina de estados no
   backend (`rascunho → em_revisao → validado`, ou `→ rejeitado` com
   justificativa obrigatória), nunca apenas como regra de interface.
2. **A matriz de decisão é determinística.** A combinação CO × AA → estratégia
   educacional é resolvida em Python, ANTES da chamada ao LLM. O agente
   recebe o cenário já definido e não pode alterá-lo nem propor outro.
3. **Respostas dos colaboradores são anônimas.** Sem nome, e-mail, matrícula
   ou IP armazenado. O `sessao_uuid` apenas agrupa os itens de um mesmo
   respondente, sem identificá-lo.
4. **Indicadores, cenários narrativos e matriz vivem no banco de dados**
   (via seed), nunca hardcoded na lógica da aplicação — a pesquisadora
   precisa poder ajustá-los sem alterar código.
5. **Todo o texto da interface e do relatório é em português brasileiro.**

## Stack (não substituir sem confirmar com o usuário)

- **Backend**: Python 3.11+, Flask com app factory, SQLAlchemy, SQLite em
  desenvolvimento preparado para PostgreSQL via `DATABASE_URL`.
- **Frontend**: templates Jinja2 + Tailwind CSS via CDN + JavaScript vanilla
  + Chart.js para gráficos. Sem build step.
- **Agente**: SDK oficial `anthropic`, modelo `claude-sonnet-4-6`, API key
  via variável de ambiente `ANTHROPIC_API_KEY` (usar `python-dotenv`;
  `.env.example` versionado, `.env` nunca commitado).
- **Validação de saída do agente**: `pydantic`.
- **Autenticação**: Flask-Login para o papel `designer`.
- **Exportação de relatório**: WeasyPrint (PDF), com fallback HTML
  print-friendly caso a instalação seja problemática no ambiente.
- **Testes**: pytest.

## Estrutura de pastas

```
sistema_juliane/
├── CLAUDE.md
├── README.md
├── documentacao-tecnica.md
├── prompt-claude-code.md
├── requirements.txt
├── .env.example
├── .gitignore
├── app/
│   ├── __init__.py               # app factory
│   ├── models.py                 # SQLAlchemy: entidades
│   ├── seed.py                   # carga inicial: indicadores, matriz, cenários
│   ├── routes/
│   │   ├── publico.py            # questionário (colaborador)
│   │   ├── designer.py           # painel do DI
│   │   └── api.py                # endpoints JSON
│   ├── services/
│   │   ├── calculo.py            # escores, faixas, ranking PA
│   │   ├── matriz.py             # aplicação determinística da matriz
│   │   ├── agente.py             # chamada à Claude API + parsing
│   │   └── relatorio.py          # workflow de estados + exportação
│   ├── prompts/
│   │   └── agente_sistema.md     # prompt de sistema do agente (versionado)
│   ├── templates/                # Jinja2
│   └── static/
├── tests/
│   ├── test_calculo.py
│   ├── test_matriz.py
│   └── test_workflow.py
└── docs/
```

> Nota: por instrução explícita do `prompt-claude-code.md`, o arquivo
> `documentacao-tecnica.md` permanece na raiz do projeto (não em `docs/`).

## Convenções

- **Código e comentários em português.** Nomes de variáveis, funções e
  classes de domínio em português (ex.: `escore_indicador`, `faixa_co`,
  `Consolidacao`). Termos técnicos amplamente consolidados em inglês (ex.:
  `token`, `payload`, `schema`) podem ser mantidos quando não houver
  tradução natural.
- **Nomes de entidades em português**, alinhados ao modelo de dados da
  seção 6 da documentação (`Dimensao`, `Indicador`, `AcaoEducacional`,
  `Resposta`, `MatrizDecisao`, `Consolidacao`, `Relatorio`,
  `AuditoriaEdicao`, `Usuario`).
- **Commits convencionais em português** (ex.: `feat: adiciona motor de
  cálculo de escores`, `fix: corrige arredondamento na classificação`,
  `test: cobre limites de faixa CO/AA`).
- Textos de interface, mensagens de erro e conteúdo do relatório sempre em
  português brasileiro.
- Sem build step no frontend — Tailwind e Chart.js via CDN.

## Como rodar o projeto

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
pip install -r requirements.txt
cp .env.example .env          # preencher ANTHROPIC_API_KEY (opcional em modo demonstração)
flask --app app:create_app seed   # popula o banco (a partir da Fase 1)
flask --app app:create_app run
```

## Como rodar os testes

```bash
pytest
```
