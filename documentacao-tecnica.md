# IndicaDI — Agente de Apoio à Personalização da Aprendizagem Corporativa

**Documentação Técnica — v1.0**
Ferramenta de suporte ao Designer Instrucional baseada no modelo conceitual de aplicação inteligente orientada por indicadores culturais (Borges, 2026 — PPGIT/IFMG).

---

## 1. Visão Geral

### 1.1 O que é

O IndicaDI é uma aplicação web que operacionaliza o modelo conceitual proposto na dissertação. Ela:

1. **Coleta** as percepções dos colaboradores por meio de um questionário narrativo (cenários em storytelling + escala Likert de 5 pontos), organizado em três dimensões;
2. **Consolida** os resultados em escores por indicador e por dimensão;
3. **Classifica** as dimensões Cultura Organizacional e Autonomia da Aprendizagem em três níveis (Baixa, Moderada, Alta) e ordena as Preferências de Aprendizagem por predominância;
4. **Interpreta** os resultados por meio de um **Agente de Apoio à Personalização** (LLM Claude via API), que aplica as regras do modelo conceitual (matriz de decisão de 9 cenários) e gera um **relatório de recomendações educacionais**;
5. **Submete** o relatório ao **Designer Instrucional**, que revisa, edita, aprova ou rejeita as recomendações antes de qualquer uso na organização.

### 1.2 O que NÃO é

- **Não é** um LMS/LXP nem substitui plataformas de aprendizagem;
- **Não gera trilhas automaticamente** para consumo direto do colaborador;
- **Não classifica indivíduos**: as respostas são anonimizadas e analisadas de forma agregada (por ação educacional/público-alvo);
- **Não substitui o Designer Instrucional**: toda saída do agente nasce com status `rascunho` e só se torna `validado` após ação explícita do profissional humano.

### 1.3 Princípio arquitetural central: mediação humana verificável

O fluxo da aplicação implementa o princípio "IA recomenda, humano decide" como **regra de máquina de estados**, não apenas como discurso:

```
[Agente gera] → rascunho → [DI revisa/edita] → em_revisao → [DI aprova] → validado
                                             ↘ [DI rejeita] → rejeitado (com justificativa)
```

Nenhum relatório pode ser exportado ou compartilhado enquanto não estiver `validado`. Todas as edições do DI sobre o texto do agente ficam registradas (trilha de auditoria), o que permite, inclusive, estudar academicamente *quanto* e *o quê* o humano altera nas sugestões da IA.

---

## 2. Fundamentação (mapeamento modelo conceitual → software)

| Elemento do modelo conceitual (dissertação) | Componente do software |
|---|---|
| Questionário narrativo (storytelling + Likert) | Módulo de Coleta (formulário público por link/token) |
| Indicadores conceituais (CO, AA, PA) | Tabela `indicadores` (dados, não código — editáveis) |
| Consolidação dos resultados | Motor de Cálculo (média por indicador → média por dimensão) |
| Classificação Baixa/Moderada/Alta | Motor de Classificação (faixas parametrizadas) |
| Matriz de decisão (9 cenários CO × AA) | Tabela `matriz_decisao` + regra determinística |
| Agente de Apoio à Personalização | Serviço `agente.py` (Claude API + prompt de sistema com as regras) |
| Relatório consolidado para o DI | Entidade `relatorio` com workflow de aprovação |
| Designer Instrucional (mediador humano) | Papel `designer` com telas de revisão, edição e validação |

---

## 3. Dimensões e Indicadores (versão canônica adotada)

> **Nota de padronização**: a dissertação apresenta variações de códigos, quantidades de indicadores e faixas entre os capítulos 3 e 5. Esta documentação adota a versão consolidada abaixo: (a) dimensão PA com **4 indicadores** (audiovisual, prática, colaborativa, leitura e reflexão), conforme as figuras do Capítulo 5 e a Seção 3.3 da metodologia — descartando a lista alternativa PA1–PA5 com podcasts e mentoria; (b) faixas de classificação 1,00–2,49 / 2,50–3,49 / 3,50–5,00; (c) nomes dos indicadores AA fundamentados nas três teorias (andragogia, heutagogia, conectivismo). Os indicadores são armazenados em banco e podem ser ajustados pela pesquisadora sem alteração de código (inclusive para incluir novos formatos, como podcasts ou mentoria, em estudos futuros).

### Dimensão 1 — Cultura Organizacional (CO) — classificada por intensidade

| Código | Indicador | Afirmação (Likert 1–5) |
|---|---|---|
| CO1 | Valorização da Aprendizagem | "Na organização em que trabalho, a aprendizagem e o desenvolvimento dos colaboradores são valorizados." |
| CO2 | Compartilhamento de Conhecimento | "Na organização em que trabalho, os colaboradores são incentivados a compartilhar conhecimentos, experiências e boas práticas." |
| CO3 | Abertura à Inovação | "Na organização em que trabalho, novas ideias e diferentes formas de realizar as atividades são incentivadas quando podem contribuir para a melhoria do trabalho." |
| CO4 | Apoio da Liderança | "Na organização em que trabalho, a liderança incentiva e apoia a participação dos colaboradores em atividades de aprendizagem e desenvolvimento profissional." |

### Dimensão 2 — Autonomia da Aprendizagem (AA) — classificada por intensidade

| Código | Indicador | Base teórica | Afirmação (Likert 1–5) |
|---|---|---|---|
| AA1 | Autodireção da Aprendizagem | Andragogia (Knowles) | "Costumo buscar novas oportunidades de aprendizagem quando identifico necessidades relacionadas ao meu trabalho." |
| AA2 | Autoaprendizagem Contínua | Heutagogia | "Procuro aprender continuamente para acompanhar mudanças e desenvolver novas competências profissionais." |
| AA3 | Aprendizagem em Rede | Conectivismo | "Costumo utilizar diferentes pessoas, tecnologias e fontes de informação para aprender e resolver situações relacionadas ao meu trabalho." |

### Dimensão 3 — Preferência de Aprendizagem (PA) — ordenada por predominância (NÃO classificada)

| Código | Indicador | Afirmação (Likert 1–5) |
|---|---|---|
| PA1 | Preferência por Recursos Audiovisuais | "Aprendo melhor quando os conteúdos são apresentados por meio de recursos audiovisuais, como vídeos, demonstrações, imagens ou infográficos." |
| PA2 | Preferência por Aprendizagem Baseada na Prática | "Aprendo melhor quando posso realizar atividades práticas, simulações ou aplicar o conteúdo em situações próximas às minhas atividades profissionais." |
| PA3 | Preferência por Aprendizagem Colaborativa | "Aprendo melhor quando posso trocar experiências, discutir ideias e construir conhecimentos em conjunto com outras pessoas." |
| PA4 | Preferência por Leitura e Reflexão | "Aprendo melhor quando posso estudar por meio de textos, guias ou materiais escritos, refletindo sobre o conteúdo antes de aplicá-lo." |

> **Distinção conceitual importante (para o agente e para a banca)**: PA3 (Aprendizagem Colaborativa) mede *preferência de formato* — como o colaborador gosta de interagir com o conteúdo. AA3 (Aprendizagem em Rede/conectivismo) mede *comportamento de autonomia* — se ele busca ativamente pessoas, tecnologias e fontes para aprender. São construtos distintos e não devem ser tratados como redundantes.

Cada indicador é apresentado ao colaborador como um **cartão narrativo** contendo: cenário em storytelling, afirmação de reflexão e escala de concordância Likert (1 = Discordo totalmente … 5 = Concordo totalmente). Os textos dos cenários ficam no campo `cenario_narrativo` da tabela `indicadores`.

---

## 4. Motor de Cálculo e Classificação

### 4.1 Escores

Para cada **indicador** i:

```
escore_indicador(i) = média aritmética das respostas de todos os participantes ao item i
```

Para cada **dimensão** D:

```
escore_dimensao(D) = média aritmética dos escores dos indicadores pertencentes a D
```

### 4.2 Faixas de classificação (CO e AA)

| Faixa do escore | Classificação |
|---|---|
| 1,00 a 2,49 | **Baixa** |
| 2,50 a 3,49 | **Moderada** |
| 3,50 a 5,00 | **Alta** |

### 4.3 Dimensão PA — predominância

A dimensão Preferência de Aprendizagem **não recebe classificação por intensidade**. Os quatro indicadores são ordenados de forma decrescente pelo escore médio, gerando um **ranking de predominância** (ex.: 1º PA2, 2º PA1, 3º PA3, 4º PA4). Empates são reportados como tal. O ranking modula a **escolha dos formatos** dentro da estratégia definida pela matriz.

### 4.4 Matriz de decisão (9 cenários — CO × AA)

| Cultura Organizacional | Autonomia | Estratégia educacional recomendada |
|---|---|---|
| Baixa | Baixa | Aprendizagem estruturada com alta mediação |
| Baixa | Moderada | Estratégias híbridas com apoio gradual |
| Baixa | Alta | Aprendizagem flexível e incentivo à autoaprendizagem |
| Moderada | Baixa | Trilhas guiadas e acompanhamento contínuo |
| Moderada | Moderada | Estratégias híbridas e colaborativas |
| Moderada | Alta | Trilhas flexíveis e maior autonomia |
| Alta | Baixa | Desenvolvimento progressivo da autonomia |
| Alta | Moderada | Redução gradual da mediação |
| Alta | Alta | Trilhas autodirigidas e personalizadas |

**Importante**: a matriz é aplicada de forma **determinística pelo sistema** (código Python), antes da chamada ao LLM. O agente recebe o cenário já identificado e o utiliza como restrição — ele **não pode** escolher outro cenário. Isso garante reprodutibilidade e aderência ao modelo conceitual, evitando "criatividade" indevida da IA sobre a regra central.

---

## 5. Arquitetura da Aplicação

### 5.1 Diagrama de componentes

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (web)                           │
│  ┌───────────────┐  ┌─────────────────┐  ┌──────────────────┐   │
│  │ Questionário  │  │ Painel do DI    │  │ Dashboard de     │   │
│  │ (público, via │  │ (revisão e      │  │ resultados       │   │
│  │  link/token)  │  │  validação)     │  │ (gráficos)       │   │
│  └──────┬────────┘  └───────┬─────────┘  └───────┬──────────┘   │
└─────────┼───────────────────┼────────────────────┼──────────────┘
          │ HTTP/JSON         │                    │
┌─────────▼───────────────────▼────────────────────▼──────────────┐
│                     BACKEND — Flask (Python)                    │
│  ┌────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────┐  │
│  │ Módulo de  │ │ Motor de     │ │ Matriz de    │ │ Workflow │  │
│  │ Coleta     │ │ Cálculo e    │ │ Decisão      │ │ de       │  │
│  │ (respostas │ │ Classificação│ │ (9 cenários) │ │ Validação│  │
│  │ anônimas)  │ │              │ │              │ │ do DI    │  │
│  └────────────┘ └──────┬───────┘ └──────┬───────┘ └────┬─────┘  │
│                        │                │              │        │
│                 ┌──────▼────────────────▼──────┐       │        │
│                 │  AGENTE DE APOIO À            │      │        │
│                 │  PERSONALIZAÇÃO               │      │        │
│                 │  (Claude API + prompt de      │──────┘        │
│                 │   sistema com regras do       │  gera         │
│                 │   modelo conceitual)          │  rascunho     │
│                 └───────────────────────────────┘               │
└──────────────────────────┬──────────────────────────────────────┘
                           │ SQL
                    ┌──────▼───────┐
                    │  SQLite /    │
                    │  PostgreSQL  │
                    └──────────────┘
```

### 5.2 Stack recomendada (protótipo demonstrativo)

| Camada | Tecnologia | Justificativa |
|---|---|---|
| Backend | **Python 3.11+ / Flask** | Simplicidade para protótipo acadêmico; familiaridade da equipe; fácil deploy em VPS |
| Banco | **SQLite** (dev/demonstração) com camada compatível com **PostgreSQL** (produção) | Zero configuração para a banca; caminho de evolução claro |
| ORM | SQLAlchemy | Abstrai a troca SQLite → PostgreSQL |
| Frontend | HTML + Tailwind CSS (CDN) + JavaScript vanilla + Chart.js | Sem build step; leve; gráficos para o dashboard |
| Agente | **Anthropic API** — modelo `claude-sonnet-4-6` | Boa relação capacidade/custo para geração de relatórios estruturados. Verificar modelos vigentes em https://docs.claude.com/en/api/overview |
| Exportação | WeasyPrint (PDF) ou impressão via navegador | Relatório validado exportável para a organização |
| Autenticação | Flask-Login (sessão) para o papel `designer`; token de acesso para o questionário público | Suficiente para protótipo |

### 5.3 Estrutura de pastas

```
indicadi/
├── CLAUDE.md                     # instruções para o Claude Code
├── README.md
├── requirements.txt
├── .env.example                  # ANTHROPIC_API_KEY, SECRET_KEY, DATABASE_URL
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
    └── (esta documentação)
```

---

## 6. Modelo de Dados

```sql
-- Dimensões do modelo conceitual
dimensoes (
  id            INTEGER PK,
  codigo        TEXT UNIQUE,        -- 'CO', 'AA', 'PA'
  nome          TEXT,
  tipo_analise  TEXT                -- 'classificacao' | 'predominancia'
)

-- Indicadores (dados, não código — editáveis pela pesquisadora)
indicadores (
  id                 INTEGER PK,
  dimensao_id        FK -> dimensoes,
  codigo             TEXT UNIQUE,   -- 'CO1' ... 'PA4'
  nome               TEXT,
  base_teorica       TEXT,          -- ex.: 'Andragogia (Knowles, 1984)'
  cenario_narrativo  TEXT,          -- storytelling exibido ao colaborador
  afirmacao          TEXT,          -- item Likert
  ordem              INTEGER,
  ativo              BOOLEAN
)

-- Ação educacional = "campanha" de diagnóstico de um público-alvo
acoes_educacionais (
  id             INTEGER PK,
  titulo         TEXT,              -- ex.: 'Onboarding Setor Fiscal 2026'
  descricao      TEXT,
  publico_alvo   TEXT,
  token_acesso   TEXT UNIQUE,       -- gera o link público do questionário
  status         TEXT,              -- 'coletando' | 'encerrada'
  criada_em      DATETIME,
  designer_id    FK -> usuarios
)

-- Respostas ANÔNIMAS (sem identificação do colaborador)
respostas (
  id            INTEGER PK,
  acao_id       FK -> acoes_educacionais,
  sessao_uuid   TEXT,               -- agrupa itens de um mesmo respondente, sem identificá-lo
  indicador_id  FK -> indicadores,
  valor         INTEGER CHECK (valor BETWEEN 1 AND 5),
  respondido_em DATETIME
)

-- Matriz de decisão (9 cenários)
matriz_decisao (
  id          INTEGER PK,
  faixa_co    TEXT,                 -- 'Baixa' | 'Moderada' | 'Alta'
  faixa_aa    TEXT,
  estrategia  TEXT,                 -- texto da estratégia educacional
  descricao   TEXT                  -- orientações complementares para o agente
)

-- Consolidação calculada (snapshot no momento do encerramento da coleta)
consolidacoes (
  id             INTEGER PK,
  acao_id        FK -> acoes_educacionais,
  n_respondentes INTEGER,
  escores_json   TEXT,              -- escores por indicador e por dimensão
  faixa_co       TEXT,
  faixa_aa       TEXT,
  ranking_pa     TEXT,              -- JSON ordenado
  cenario_id     FK -> matriz_decisao,
  gerada_em      DATETIME
)

-- Relatório do agente + workflow de mediação humana
relatorios (
  id               INTEGER PK,
  consolidacao_id  FK -> consolidacoes,
  conteudo_agente  TEXT,            -- JSON: saída original do agente (imutável)
  conteudo_atual   TEXT,            -- JSON: versão editada pelo DI
  status           TEXT,            -- 'rascunho' | 'em_revisao' | 'validado' | 'rejeitado'
  justificativa    TEXT,            -- obrigatória em caso de rejeição
  validado_por     FK -> usuarios,
  validado_em      DATETIME
)

-- Trilha de auditoria da mediação humana
auditoria_edicoes (
  id            INTEGER PK,
  relatorio_id  FK -> relatorios,
  campo         TEXT,
  valor_antes   TEXT,
  valor_depois  TEXT,
  editado_em    DATETIME,
  usuario_id    FK -> usuarios
)

usuarios (
  id     INTEGER PK,
  nome   TEXT,
  email  TEXT UNIQUE,
  senha_hash TEXT,
  papel  TEXT                       -- 'designer' | 'admin'
)
```

**Privacidade (LGPD)**: nenhum dado pessoal do colaborador é coletado. O `sessao_uuid` só agrupa as respostas de um mesmo formulário para consistência estatística; não há vínculo com nome, e-mail ou matrícula. Isso também reduz vieses ligados a relações de poder e hierarquia (Fleury, 1996), favorecendo respostas mais sinceras.

---

## 7. Especificação do Agente de Apoio à Personalização

### 7.1 Contrato de ENTRADA (montado pelo backend)

```json
{
  "acao_educacional": {
    "titulo": "Capacitação em Atendimento — Setor X",
    "publico_alvo": "45 colaboradores administrativos",
    "n_respondentes": 42
  },
  "escores": {
    "CO": {"escore": 3.7, "faixa": "Alta",
           "indicadores": {"CO1": 4.1, "CO2": 3.2, "CO3": 3.9, "CO4": 3.6}},
    "AA": {"escore": 2.8, "faixa": "Moderada",
           "indicadores": {"AA1": 3.1, "AA2": 2.9, "AA3": 2.4}},
    "PA": {"ranking": [
      {"codigo": "PA2", "nome": "Aprendizagem Baseada na Prática", "escore": 4.3},
      {"codigo": "PA1", "nome": "Recursos Audiovisuais", "escore": 4.0},
      {"codigo": "PA3", "nome": "Aprendizagem Colaborativa", "escore": 3.4},
      {"codigo": "PA4", "nome": "Leitura e Reflexão", "escore": 3.1}
    ]}
  },
  "cenario_matriz": {
    "faixa_co": "Alta", "faixa_aa": "Moderada",
    "estrategia": "Redução gradual da mediação"
  }
}
```

### 7.2 Contrato de SAÍDA (JSON estruturado, validado pelo backend)

```json
{
  "diagnostico_publico_alvo": "texto interpretativo do panorama coletivo",
  "leitura_por_dimensao": {
    "cultura_organizacional": "análise incluindo indicadores discrepantes",
    "autonomia_aprendizagem": "análise fundamentada nas três teorias",
    "preferencias": "leitura do ranking e implicações para formatos"
  },
  "estrategia_educacional": {
    "cenario": "Alta x Moderada",
    "nome": "Redução gradual da mediação",
    "detalhamento": "como aplicar a estratégia neste contexto específico"
  },
  "recomendacoes_andragogicas": [
    {"recomendacao": "...", "fundamentacao": "princípio andragógico/heutagógico/conectivista"}
  ],
  "objetos_de_aprendizagem_sugeridos": [
    {"formato": "Simulação prática", "vinculo_pa": "PA2",
     "descricao": "...", "papel_na_trilha": "..."}
  ],
  "esboco_trilha": [
    {"etapa": 1, "titulo": "...", "objetivo": "...",
     "formatos": ["PA2", "PA1"], "nivel_mediacao": "alto|medio|baixo"}
  ],
  "alertas_e_limitacoes": ["ex.: AA3 (2,4) destoa da dimensão — investigar aprendizagem em rede"],
  "perguntas_para_o_designer": ["pontos que exigem decisão humana"]
}
```

### 7.3 Prompt de sistema do agente (arquivo `app/prompts/agente_sistema.md`)

```markdown
Você é o Agente de Apoio à Personalização de um modelo conceitual acadêmico
de aprendizagem corporativa orientada por indicadores culturais (Borges, 2026).

## Seu papel
Você NÃO é o decisor. Você produz um relatório de recomendações educacionais
destinado ao Designer Instrucional (DI), profissional humano responsável pela
validação e pela definição final da solução educacional. Escreva sempre COM e
PARA esse profissional.

## Regras invioláveis
1. A estratégia educacional já foi determinada pela matriz de decisão do modelo
   (campo `cenario_matriz` da entrada). Você DEVE adotá-la. Não proponha outra
   estratégia; apenas detalhe como aplicá-la ao contexto.
2. Nunca classifique, rotule ou faça inferências sobre indivíduos. Os dados são
   agregados e anônimos; trate-os como retrato coletivo do público-alvo.
3. A dimensão Preferência de Aprendizagem (PA) indica PREDOMINÂNCIA, não
   exclusividade: os formatos mais bem ranqueados devem predominar, mas a trilha
   deve combinar formatos (multimodalidade). Os quatro formatos possíveis são:
   PA1 recursos audiovisuais, PA2 aprendizagem baseada na prática,
   PA3 aprendizagem colaborativa e PA4 leitura e reflexão. Não confunda
   PA3 (preferência por formato colaborativo) com AA3 (comportamento de
   aprendizagem em rede/conectivismo): são construtos distintos.
4. Fundamente as recomendações andragógicas nas bases teóricas do modelo:
   andragogia (Knowles), heutagogia, conectivismo, cultura organizacional
   (Schein; Fleury) e Design Instrucional (Filatro; Alves).
5. Aponte explicitamente limitações e discrepâncias nos dados (ex.: indicador
   muito abaixo da média da dimensão, amostra pequena, empates no ranking).
6. Sempre inclua perguntas abertas para o DI nos pontos em que a decisão exige
   julgamento humano ou conhecimento do contexto que você não possui.
7. Responda EXCLUSIVAMENTE com um objeto JSON válido no schema fornecido,
   sem markdown, sem preâmbulo e sem comentários.
8. Escreva todo o conteúdo em português brasileiro, em registro profissional.

## Interpretação das faixas
- Baixa (1,00–2,49): característica pouco presente no coletivo.
- Moderada (2,50–3,49): presença intermediária; contexto de transição.
- Alta (3,50–5,00): característica fortemente presente.

## Nível de mediação por cenário (referência)
Cenários com CO ou AA em faixa Baixa pedem mais estrutura e mediação;
faixas Altas permitem autonomia, autodireção e trilhas flexíveis. Gradue o
campo `nivel_mediacao` do esboço de trilha de acordo com o cenário recebido.
```

### 7.4 Chamada à API (referência de implementação)

```python
# app/services/agente.py
import os, json
import anthropic

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

def gerar_relatorio(payload: dict, prompt_sistema: str) -> dict:
    resposta = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        system=prompt_sistema,
        messages=[{
            "role": "user",
            "content": (
                "Dados consolidados da ação educacional:\n"
                + json.dumps(payload, ensure_ascii=False, indent=2)
                + "\n\nGere o relatório no schema de saída especificado."
            ),
        }],
    )
    texto = resposta.content[0].text.strip()
    return json.loads(texto)   # validar contra o schema antes de persistir
```

O backend valida o JSON retornado (schema + campos obrigatórios). Em caso de falha de parsing, realiza **uma** nova tentativa acrescentando a mensagem de erro; persistindo a falha, registra o erro e informa o DI — nunca exibe conteúdo malformado como recomendação.

---

## 8. Fluxo de Uso (ponta a ponta)

1. **DI cria a ação educacional** no painel → sistema gera link público com token (`/q/<token>`);
2. **Colaboradores respondem** o questionário narrativo (11 cartões: 4 CO + 3 AA + 4 PA), anonimamente;
3. **DI encerra a coleta** → Motor de Cálculo gera a consolidação (escores, faixas, ranking, cenário da matriz) e grava snapshot imutável;
4. **DI aciona o agente** ("Gerar recomendações") → backend monta o payload, chama a Claude API, valida a saída e grava o relatório com status `rascunho`;
5. **DI revisa** o relatório em tela de edição lado a lado (sugestão do agente × versão do DI). Toda alteração vai para `auditoria_edicoes`;
6. **DI valida** (→ `validado`) ou **rejeita com justificativa** (→ `rejeitado`, podendo gerar novo rascunho);
7. **Exportação**: apenas relatórios `validado` podem ser exportados (PDF) com identificação clara: "Recomendações geradas por agente de IA e validadas pelo Designer Instrucional [nome], em [data]".

---

## 9. API (endpoints principais)

| Método | Rota | Descrição | Acesso |
|---|---|---|---|
| GET | `/q/<token>` | Renderiza questionário narrativo | Público (token) |
| POST | `/api/respostas` | Grava respostas anônimas da sessão | Público (token) |
| POST | `/api/acoes` | Cria ação educacional | DI |
| POST | `/api/acoes/<id>/encerrar` | Encerra coleta e consolida | DI |
| GET | `/api/acoes/<id>/consolidacao` | Escores, faixas, ranking, cenário | DI |
| POST | `/api/acoes/<id>/gerar-relatorio` | Aciona o agente (gera rascunho) | DI |
| PUT | `/api/relatorios/<id>` | Edita conteúdo (audita alterações) | DI |
| POST | `/api/relatorios/<id>/validar` | Muda status para `validado` | DI |
| POST | `/api/relatorios/<id>/rejeitar` | Rejeita com justificativa | DI |
| GET | `/api/relatorios/<id>/export.pdf` | Exporta relatório validado | DI |

---

## 10. Telas

1. **Login do DI**;
2. **Painel de ações educacionais** (lista, status, nº de respondentes, link do questionário);
3. **Questionário do colaborador** — um cartão narrativo por vez (cenário → reflexão → escala Likert), barra de progresso, mensagem de anonimato no início;
4. **Dashboard de consolidação** — gráfico radar/barras por indicador, medidores das dimensões CO e AA com faixa, ranking PA, destaque do cenário da matriz;
5. **Tela de revisão do relatório** — duas colunas (rascunho do agente | versão editável), seções colapsáveis por bloco do JSON, botões *Validar* / *Rejeitar*;
6. **Relatório final** (leitura/exportação) com selo de validação humana.

---

## 11. Testes mínimos

- `test_calculo.py`: médias por indicador/dimensão; limites das faixas (2,49→Baixa; 2,50→Moderada; 3,49→Moderada; 3,50→Alta); ranking PA com empate;
- `test_matriz.py`: as 9 combinações retornam exatamente a estratégia esperada;
- `test_workflow.py`: relatório não exporta sem `validado`; rejeição exige justificativa; edição gera registro de auditoria;
- `test_agente.py` (mock da API): validação do schema de saída; retry em JSON inválido.

---

## 12. Roadmap de evolução (pós-defesa)

- Migração SQLite → PostgreSQL (VPS) e deploy com Nginx + Gunicorn + HTTPS;
- Comparação longitudinal entre ações educacionais (evolução da cultura de aprendizagem);
- Integração com LMS (Moodle Workplace) para publicar a trilha validada;
- Módulo de avaliação de eficácia (fechando o ciclo ADDIE — fase *Evaluation*);
- Estudo empírico sobre a trilha de auditoria: o que o humano altera nas sugestões da IA.
