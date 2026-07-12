# 🎓 IndicaDI

**Agente de Apoio à Personalização da Aprendizagem Corporativa**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Claude](https://img.shields.io/badge/Agente-Claude%20API-D97757?logo=anthropic&logoColor=white)
![Licença](https://img.shields.io/badge/uso-acadêmico-blue)
![Status](https://img.shields.io/badge/status-protótipo%20funcional-success)

Protótipo acadêmico funcional que operacionaliza o modelo conceitual de uma
dissertação de mestrado — *aplicação inteligente orientada por indicadores
culturais para personalização da aprendizagem corporativa*
(Borges, 2026, PPGIT/IFMG).

Este README foi pensado para ser lido de cima a baixo por qualquer pessoa —
banca, orientador(a) ou desenvolvedor(a) — sem precisar abrir o código antes.
Para o detalhamento técnico completo (contratos de dados, schemas, prompt do
agente), veja [`documentacao-tecnica.md`](./documentacao-tecnica.md).

---

## Sumário

- [Visão geral](#visão-geral)
- [Como funciona — o ciclo completo](#como-funciona--o-ciclo-completo)
- [Princípios inegociáveis](#princípios-inegociáveis)
- [Arquitetura](#arquitetura)
- [Modelo de dados](#modelo-de-dados)
- [Dimensões, indicadores e faixas](#dimensões-indicadores-e-faixas)
- [Matriz de decisão](#matriz-de-decisão)
- [O agente de IA](#o-agente-de-ia)
- [Workflow de mediação humana](#workflow-de-mediação-humana)
- [Como rodar o projeto](#como-rodar-o-projeto)
- [Estrutura de pastas](#estrutura-de-pastas)
- [Rotas da aplicação](#rotas-da-aplicação)
- [Testes](#testes)
- [Perguntas frequentes](#perguntas-frequentes)
- [Roteiro de demonstração](#roteiro-de-demonstração)
- [Referências e créditos](#referências-e-créditos)

---

## Visão geral

O IndicaDI ajuda um(a) **Designer Instrucional (DI)** a personalizar ações de
aprendizagem corporativa a partir da forma como as pessoas de um grupo
enxergam três coisas:

| Dimensão | Sigla | O que mede |
|---|---|---|
| Cultura Organizacional | **CO** | O quanto o ambiente valoriza, apoia e incentiva aprender |
| Autonomia da Aprendizagem | **AA** | O quanto as pessoas já buscam aprender por conta própria |
| Preferência de Aprendizagem | **PA** | Que formatos de conteúdo o grupo prefere (vídeo, prática, colaboração, leitura) |

A partir dessas três leituras, o sistema **não decide sozinho**: ele calcula
escores, aplica uma regra determinística (a matriz de decisão) e só então
aciona um agente de IA para *redigir* uma sugestão de recomendações. Essa
sugestão nasce como rascunho e só vira uma recomendação oficial depois que o
Designer Instrucional revisa, edita se quiser, e valida.

> Em uma frase: **a IA escreve, a matriz decide, e o humano aprova.**

---

## Como funciona — o ciclo completo

```mermaid
flowchart TD
    A["DI cria uma ação educacional"] --> B["Link público único é gerado"]
    B --> C["Colaboradores respondem o<br/>questionário narrativo (anônimo)"]
    C --> D["DI encerra a coleta"]
    D --> E["Motor de Cálculo:<br/>escores por indicador e dimensão"]
    E --> F["Matriz de Decisão:<br/>CO × AA → estratégia (determinístico)"]
    F --> G["DI aciona o Agente de IA"]
    G --> H["Relatório nasce como RASCUNHO"]
    H --> I["DI revisa lado a lado<br/>e edita o que quiser"]
    I --> J{"DI decide"}
    J -->|Valida| K["Relatório VALIDADO<br/>(imutável a partir daqui)"]
    J -->|Rejeita + justificativa| L["Relatório REJEITADO"]
    K --> M["Exportação em PDF/HTML<br/>com selo de validação humana"]
    L -.->|pode gerar novo rascunho| G
```

Cada seta desse diagrama é uma tela ou uma chamada de API real do sistema —
nada aqui é conceitual apenas. O [roteiro de demonstração](#roteiro-de-demonstração)
no final deste documento percorre exatamente este caminho, passo a passo.

---

## Princípios inegociáveis

Estas cinco regras estão implementadas como **comportamento do backend**, não
apenas como boas intenções de interface:

1. **A IA recomenda, o humano decide.** Todo relatório nasce `rascunho` e só
   pode ser exportado depois de `validado` — isso é uma máquina de estados no
   servidor, não uma checagem visual.
2. **A matriz de decisão é determinística.** CO × AA → estratégia é resolvido
   em Python puro, *antes* de qualquer chamada à IA. O agente recebe o
   cenário já definido e não pode escolher outro.
3. **Respostas são anônimas.** Nenhum nome, e-mail, matrícula ou IP é
   armazenado — só um UUID de sessão gerado no navegador do respondente, que
   apenas agrupa os itens de um mesmo formulário.
4. **Indicadores e matriz vivem no banco**, não no código. A pesquisadora
   pode ajustar cenários narrativos e textos sem mexer em uma linha de
   Python.
5. **Toda a interface e o relatório são em português brasileiro.**

---

## Arquitetura

```mermaid
flowchart LR
    subgraph Navegador
        Q["Questionário público<br/>/q/&lt;token&gt;"]
        P["Painel do DI<br/>/designer"]
    end

    subgraph Servidor["Backend Flask"]
        Coleta["Módulo de Coleta"]
        Calc["Motor de Cálculo"]
        Matriz["Matriz de Decisão"]
        Agente["Serviço do Agente"]
        Workflow["Workflow de Validação"]
    end

    DB[("SQLite (dev)<br/>PostgreSQL (produção)")]
    Claude["Claude API<br/>(claude-sonnet-4-6)"]

    Q -->|POST /api/respostas| Coleta
    P -->|encerrar / gerar-relatorio| Calc
    Calc --> Matriz
    Matriz --> Agente
    Agente -->|"chamada real ou modo demonstração"| Claude
    Agente --> Workflow
    Workflow --> P

    Coleta --> DB
    Calc --> DB
    Workflow --> DB
```

Sem build step no frontend: HTML + Jinja2, Tailwind via CDN, JavaScript
puro e Chart.js para os gráficos do dashboard.

---

## Modelo de dados

```mermaid
erDiagram
    DIMENSAO ||--o{ INDICADOR : possui
    INDICADOR ||--o{ RESPOSTA : recebe
    ACAO_EDUCACIONAL ||--o{ RESPOSTA : coleta
    ACAO_EDUCACIONAL ||--o{ CONSOLIDACAO : gera
    MATRIZ_DECISAO ||--o{ CONSOLIDACAO : define
    CONSOLIDACAO ||--o{ RELATORIO : origina
    RELATORIO ||--o{ AUDITORIA_EDICAO : registra
    USUARIO ||--o{ ACAO_EDUCACIONAL : cria
    USUARIO ||--o{ AUDITORIA_EDICAO : assina
    USUARIO ||--o{ RELATORIO : valida
```

<details>
<summary><strong>O que cada entidade guarda, em uma frase (clique para expandir)</strong></summary>

| Entidade | O que é |
|---|---|
| `Dimensao` | CO, AA ou PA — se é classificada por faixa ou ordenada por predominância |
| `Indicador` | Um cartão narrativo: cenário em storytelling + afirmação Likert |
| `Usuario` | O Designer Instrucional (papel `designer`) |
| `AcaoEducacional` | Uma campanha de diagnóstico — tem um token público único |
| `Resposta` | Um valor de 1 a 5 de um respondente anônimo a um indicador |
| `MatrizDecisao` | As 9 combinações possíveis de faixa CO × faixa AA → estratégia |
| `Consolidacao` | Uma "foto" imutável dos escores no momento em que a coleta foi encerrada |
| `Relatorio` | O texto gerado pela IA + o texto atual (editado), com status e workflow |
| `AuditoriaEdicao` | Um registro de "o campo X mudou de Y para Z, feito por fulano, em tal hora" |

</details>

---

## Dimensões, indicadores e faixas

Cada indicador vira um cartão narrativo respondido em escala Likert (1 =
Discordo totalmente … 5 = Concordo totalmente).

<details>
<summary><strong>Ver os 11 indicadores (4 CO + 3 AA + 4 PA)</strong></summary>

| Código | Indicador | Dimensão | Base teórica |
|---|---|---|---|
| CO1 | Valorização da Aprendizagem | Cultura Organizacional | — |
| CO2 | Compartilhamento de Conhecimento | Cultura Organizacional | — |
| CO3 | Abertura à Inovação | Cultura Organizacional | — |
| CO4 | Apoio da Liderança | Cultura Organizacional | — |
| AA1 | Autodireção da Aprendizagem | Autonomia da Aprendizagem | Andragogia (Knowles) |
| AA2 | Autoaprendizagem Contínua | Autonomia da Aprendizagem | Heutagogia |
| AA3 | Aprendizagem em Rede | Autonomia da Aprendizagem | Conectivismo |
| PA1 | Preferência por Recursos Audiovisuais | Preferência de Aprendizagem | — |
| PA2 | Preferência por Aprendizagem Baseada na Prática | Preferência de Aprendizagem | — |
| PA3 | Preferência por Aprendizagem Colaborativa | Preferência de Aprendizagem | — |
| PA4 | Preferência por Leitura e Reflexão | Preferência de Aprendizagem | — |

> ⚠️ Não confunda **PA3** (preferência por formato colaborativo) com **AA3**
> (comportamento de buscar redes para aprender). São construtos diferentes —
> o próprio prompt do agente é instruído a não misturá-los.

</details>

O **escore de um indicador** é a média das respostas recebidas; o **escore de
uma dimensão** é a média dos escores dos seus indicadores. CO e AA são então
classificadas em faixas:

| Faixa do escore | Classificação |
|---|---|
| 1,00 a 2,49 | 🔴 Baixa |
| 2,50 a 3,49 | 🟡 Moderada |
| 3,50 a 5,00 | 🟢 Alta |

PA **não** é classificada — os quatro indicadores são apenas ordenados por
predominância (com empates marcados explicitamente).

---

## Matriz de decisão

O coração determinístico do sistema. Nove combinações possíveis de
CO × AA, cada uma resolvendo para uma estratégia educacional fixa — calculada
**em Python, antes de qualquer chamada à IA**:

| CO \ AA | Baixa | Moderada | Alta |
|---|---|---|---|
| **Baixa** | Aprendizagem estruturada com alta mediação | Estratégias híbridas com apoio gradual | Aprendizagem flexível e incentivo à autoaprendizagem |
| **Moderada** | Trilhas guiadas e acompanhamento contínuo | Estratégias híbridas e colaborativas | Trilhas flexíveis e maior autonomia |
| **Alta** | Desenvolvimento progressivo da autonomia | Redução gradual da mediação | Trilhas autodirigidas e personalizadas |

Essas nove linhas vivem na tabela `matriz_decisao` do banco — a pesquisadora
pode reescrever os textos de estratégia sem tocar em código
(`app/services/matriz.py` apenas *consulta* a matriz; quem a define é o seed).

---

## O agente de IA

Depois que a matriz já decidiu a estratégia, o **Agente de Apoio à
Personalização** (`app/services/agente.py`) monta um payload com os escores,
faixas, ranking PA e o cenário já resolvido, e pede para o modelo
`claude-sonnet-4-6` (via SDK oficial `anthropic`) escrever um relatório
estruturado — diagnóstico, leitura por dimensão, detalhamento da estratégia,
recomendações andragógicas, objetos de aprendizagem sugeridos, esboço de
trilha, alertas e perguntas abertas ao DI.

```mermaid
sequenceDiagram
    participant DI as Designer Instrucional
    participant App as Backend Flask
    participant Claude as Claude API

    DI->>App: POST /api/acoes/<id>/gerar-relatorio
    App->>App: monta payload (escores + cenário já decidido)
    App->>Claude: chamada com prompt de sistema fixo
    Claude-->>App: JSON estruturado
    App->>App: valida contra o schema (Pydantic)
    alt JSON inválido
        App->>Claude: 1 retentativa com o erro anexado
        Claude-->>App: nova tentativa
    end
    App->>App: grava Relatorio (status = rascunho)
    App-->>DI: relatório pronto para revisão
```

A saída é **validada estritamente com Pydantic** contra o schema esperado.
Se vier inválida, o sistema faz **uma retentativa** anexando o erro à
pergunta; se falhar de novo, registra em log e devolve um erro amigável — o
DI nunca vê um JSON quebrado na tela.

**Sem `ANTHROPIC_API_KEY` configurada, o sistema roda em modo demonstração**:
devolve um relatório de exemplo fixo (coerente com o schema, marcado com
`[DEMONSTRAÇÃO — sem chamada à IA]`), sem nenhuma chamada de rede. Isso
permite apresentar o protótipo à banca sem depender de internet ou de uma
chave paga.

---

## Workflow de mediação humana

Este é o princípio central da dissertação materializado em código — uma
máquina de estados de verdade, não apenas uma convenção de interface:

```mermaid
stateDiagram-v2
    [*] --> rascunho: Agente gera o relatório
    rascunho --> em_revisao: DI salva uma edição
    rascunho --> validado: DI valida
    em_revisao --> validado: DI valida
    rascunho --> rejeitado: DI rejeita (justificativa obrigatória)
    em_revisao --> rejeitado: DI rejeita (justificativa obrigatória)
    validado --> [*]: imutável — não aceita mais edição, validação ou rejeição
    rejeitado --> [*]: permite gerar um novo rascunho
```

Cada edição salva pelo DI é comparada campo a campo com a versão anterior;
toda mudança real vira um registro em `AuditoriaEdicao` (campo, valor antes,
valor depois, quem editou, quando). A tela de revisão mostra um contador
discreto — *"N alterações humanas sobre a sugestão da IA"* — que é, na
prática, um dado empírico sobre o quanto a IA precisou ser corrigida.

Só um relatório com status `validado` pode ser exportado. A exportação traz
o selo:

> *"Recomendações geradas por agente de IA e validadas pelo Designer
> Instrucional [nome] em [data]."*

A exportação usa **WeasyPrint** para gerar PDF; se a instalação nativa do
WeasyPrint não estiver disponível no ambiente (comum no Windows, que exige
bibliotecas GTK/Pango separadas), o sistema detecta a falha automaticamente e
serve uma página **HTML print-friendly** equivalente, com aviso visível e
pronta para "Salvar como PDF" pelo navegador — sem quebrar o fluxo.

---

## Como rodar o projeto

```bash
# 1. Crie e ative o ambiente virtual
python -m venv .venv
.venv/Scripts/activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure o ambiente
cp .env.example .env
# preencha ANTHROPIC_API_KEY (opcional — sem ela, roda em modo demonstração)

# 4. Popule o banco (dimensões, indicadores, matriz, usuário demo)
flask --app app:create_app seed

# 5. Rode o servidor
flask --app app:create_app run
```

Acesse `http://127.0.0.1:5000/designer/login` e entre com o usuário criado
pelo seed:

| Campo | Valor |
|---|---|
| E-mail | `designer@demo.com` |
| Senha | `IndicaDI@2026` |

<details>
<summary><strong>Rodando no Windows sem GTK instalado (WeasyPrint)</strong></summary>

Se você ver um aviso do WeasyPrint no console ao rodar `flask seed` ou
`flask run`, não é um erro do sistema — é o WeasyPrint avisando que não
encontrou as bibliotecas nativas do GTK/Pango/Cairo. O IndicaDI já trata isso
automaticamente: a exportação de relatório cai para uma página HTML
print-friendly em vez de travar. Para ter PDF nativo, siga as instruções de
instalação em
[doc.courtbouillon.org/weasyprint](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation).

</details>

---

## Estrutura de pastas

```
sistema_juliane/
├── CLAUDE.md                     # regras de projeto para o Claude Code
├── documentacao-tecnica.md       # fonte da verdade: schemas e contratos
├── app/
│   ├── __init__.py               # app factory
│   ├── models.py                 # entidades SQLAlchemy
│   ├── seed.py                   # carga inicial (dimensões, indicadores, matriz)
│   ├── routes/
│   │   ├── publico.py            # questionário (colaborador, anônimo)
│   │   ├── designer.py           # painel do DI (HTML)
│   │   └── api.py                # endpoints JSON
│   ├── services/
│   │   ├── calculo.py            # escores, faixas, ranking PA
│   │   ├── matriz.py             # aplicação determinística da matriz
│   │   ├── agente.py             # chamada à Claude API + validação
│   │   └── relatorio.py          # workflow de estados do relatório
│   ├── prompts/
│   │   └── agente_sistema.md     # prompt de sistema do agente (versionado)
│   ├── fixtures/
│   │   └── relatorio_demo.json   # relatório de exemplo (modo demonstração)
│   ├── templates/                # Jinja2 (público + painel do DI)
│   └── static/
└── tests/                        # pytest — mais de 70 testes automatizados
```

---

## Rotas da aplicação

<details open>
<summary><strong>Público (sem login)</strong></summary>

| Método | Rota | Descrição |
|---|---|---|
| GET | `/q/<token>` | Questionário narrativo do colaborador |
| POST | `/api/respostas` | Grava respostas anônimas de uma sessão |

</details>

<details>
<summary><strong>Painel do Designer Instrucional (autenticado, telas HTML)</strong></summary>

| Método | Rota | Descrição |
|---|---|---|
| GET/POST | `/designer/login` | Login |
| GET | `/designer/logout` | Logout |
| GET | `/designer/` | Lista de ações educacionais |
| GET/POST | `/designer/acoes/nova` | Cria ação e gera o link público |
| GET | `/designer/acoes/<id>` | Dashboard da ação (escores, cenário, ranking) |
| GET | `/designer/relatorios/<id>` | Tela de revisão do relatório |

</details>

<details>
<summary><strong>API JSON (autenticada, exceto onde marcado)</strong></summary>

| Método | Rota | Descrição | Acesso |
|---|---|---|---|
| POST | `/api/acoes/<id>/encerrar` | Encerra a coleta e gera a consolidação | DI |
| POST | `/api/acoes/<id>/gerar-relatorio` | Aciona o agente e cria o rascunho | DI |
| PUT | `/api/relatorios/<id>` | Edita seções do relatório | DI |
| POST | `/api/relatorios/<id>/validar` | Valida o relatório | DI |
| POST | `/api/relatorios/<id>/rejeitar` | Rejeita com justificativa | DI |
| GET | `/api/relatorios/<id>/export.pdf` | Exporta (só se `validado`) | DI |

</details>

---

## Testes

```bash
pytest -v
```

Mais de 70 testes automatizados cobrindo:

- limites exatos das faixas de classificação (2,49 → Baixa; 2,50 → Moderada; 3,49 → Moderada; 3,50 → Alta);
- as 9 combinações da matriz de decisão;
- ranking PA com empate;
- validação e persistência de respostas anônimas (sem cookies, sem IP);
- geração do relatório com mock da API (payload correto, parsing feliz, retry em JSON inválido, falha definitiva);
- transições de estado válidas e inválidas do relatório;
- justificativa obrigatória na rejeição e registro de auditoria por campo;
- bloqueio de exportação de relatório não validado;
- integridade do seed (idempotência, contagens, faixas).

---

## Perguntas frequentes

<details>
<summary><strong>Não tenho uma chave da Anthropic. O sistema funciona mesmo assim?</strong></summary>

Sim. Sem `ANTHROPIC_API_KEY` no `.env`, o serviço do agente entra
automaticamente em **modo demonstração** e devolve um relatório de exemplo
fixo (coerente com o schema, claramente identificado como demonstração), sem
nenhuma chamada de rede. Todo o resto do sistema — coleta, cálculo, matriz,
workflow de validação e exportação — funciona normalmente sobre esse
conteúdo de exemplo.

</details>

<details>
<summary><strong>As respostas dos colaboradores podem ser rastreadas até uma pessoa?</strong></summary>

Não. Não é coletado nome, e-mail, matrícula ou IP. O único identificador é um
`sessao_uuid` gerado no navegador do respondente no momento em que ele começa
o questionário — ele só serve para agrupar as 11 respostas de uma mesma
pessoa em uma mesma sessão, sem vínculo com identidade real.

</details>

<details>
<summary><strong>Por que a estratégia educacional não é decidida pela própria IA?</strong></summary>

Porque isso comprometeria a reprodutibilidade e a aderência ao modelo
conceitual da dissertação. A matriz de decisão é resolvida em código Python
determinístico *antes* de qualquer chamada ao modelo de linguagem — o agente
recebe o cenário já definido e é instruído a apenas detalhar como aplicá-lo,
nunca a propor outro.

</details>

<details>
<summary><strong>Posso mudar os textos dos cenários narrativos ou da matriz sem programar?</strong></summary>

Sim. Indicadores, cenários narrativos e a matriz de decisão vivem no banco de
dados (carregados por `flask seed`), não em código. Ajustar os textos é uma
alteração de dados, não uma alteração de software.

</details>

<details>
<summary><strong>Um relatório validado pode ser corrigido depois?</strong></summary>

Não pelo fluxo normal. `validado` é um estado terminal e imutável — nem
edição, nem nova validação, nem rejeição são aceitas depois disso. Se algo
precisar mudar, o caminho é gerar uma nova consolidação e um novo relatório.
Essa rigidez é intencional: o selo de validação precisa continuar
significando exatamente o que diz.

</details>

---

## Roteiro de demonstração

Um caminho de 10 passos para apresentar o sistema de ponta a ponta:

1. **Login** em `/designer/login` com as credenciais de demonstração.
2. **Criar uma ação educacional** — copiar o link público gerado.
3. **Responder o questionário** pelo link (destacar o aviso de anonimato e a
   navegação por cartões narrativos).
4. **Encerrar a coleta** no painel do DI.
5. **Explorar o dashboard** — escores por indicador, medidores CO/AA
   coloridos por faixa, pódio do ranking PA, cenário decidido pela matriz.
6. **Gerar o relatório de recomendações** (modo demonstração ou chamada real
   à Claude API, se houver chave configurada).
7. **Revisar lado a lado** — editar um campo e observar o status mudar para
   *em_revisao* e o contador de alterações subir.
8. **Validar o relatório** — destacar que a partir daqui ele é imutável.
9. **Exportar** — mostrar o selo *"gerado por IA, validado por [nome] em
   [data]"*.
10. **Fechar o argumento**: o contador de alterações humanas é evidência
    concreta do princípio *"a IA recomenda, o humano decide"*.

---

## Referências e créditos

- Modelo conceitual: **Borges, 2026** — dissertação de mestrado, PPGIT/IFMG.
- Bases teóricas do agente: andragogia (Knowles), heutagogia, conectivismo,
  cultura organizacional (Schein; Fleury), Design Instrucional (Filatro;
  Alves).
- Documentação técnica completa: [`documentacao-tecnica.md`](./documentacao-tecnica.md)
- Regras de condução do desenvolvimento: [`CLAUDE.md`](./CLAUDE.md) e
  [`prompt-claude-code.md`](./prompt-claude-code.md)
