# Prompts para o Claude Code — Construção do IndicaDI

> **Como usar**: abra o Claude Code na pasta vazia do projeto (`mkdir indicadi && cd indicadi && claude`).
> Cole primeiro o **Prompt Mestre (Fase 0)**. Depois execute as fases 1 a 5, uma por vez,
> validando o resultado de cada fase antes de seguir. Mantenha o arquivo
> `documentacao-tecnica.md` na raiz do projeto — os prompts fazem referência a ele.

---

## FASE 0 — Prompt Mestre (contexto + CLAUDE.md)

```
Você vai construir o IndicaDI, um protótipo acadêmico funcional de apoio ao
Designer Instrucional, baseado no modelo conceitual de uma dissertação de
mestrado (aplicação inteligente orientada por indicadores culturais para
personalização da aprendizagem corporativa).

Leia integralmente o arquivo `documentacao-tecnica.md` na raiz deste projeto.
Ele é a fonte da verdade para: dimensões e indicadores (CO1–CO4, AA1–AA3,
PA1–PA4), faixas de classificação (1,00–2,49 Baixa; 2,50–3,49 Moderada;
3,50–5,00 Alta), matriz de decisão de 9 cenários, modelo de dados, contratos
de entrada/saída do agente e workflow de validação humana.

PRINCÍPIOS INEGOCIÁVEIS DO PROJETO:
1. A IA recomenda, o humano decide: todo relatório do agente nasce com status
   "rascunho" e só pode ser exportado após validação explícita do Designer
   Instrucional. Implemente isso como máquina de estados no backend.
2. A matriz de decisão (CO × AA → estratégia) é aplicada de forma
   DETERMINÍSTICA em Python, ANTES da chamada ao LLM. O agente recebe o
   cenário pronto e não pode alterá-lo.
3. Respostas dos colaboradores são ANÔNIMAS (sem nome, e-mail ou matrícula).
4. Indicadores, cenários narrativos e matriz vivem no BANCO DE DADOS (seed),
   nunca hardcoded na lógica — a pesquisadora precisa poder ajustá-los.
5. Todo o texto da interface e do relatório em português brasileiro.

STACK (não substitua sem me perguntar):
- Python 3.11+, Flask com app factory, SQLAlchemy, SQLite (dev) preparado
  para PostgreSQL via DATABASE_URL
- Frontend: templates Jinja2 + Tailwind CSS via CDN + JavaScript vanilla +
  Chart.js para gráficos (sem build step)
- Agente: SDK oficial `anthropic`, modelo "claude-sonnet-4-6", API key via
  variável de ambiente ANTHROPIC_API_KEY (use python-dotenv; crie .env.example
  e NUNCA commite .env)
- Testes: pytest

AGORA, nesta fase, faça apenas:
a) Crie o arquivo CLAUDE.md do projeto contendo: resumo do domínio, os 5
   princípios inegociáveis acima, a stack, a estrutura de pastas prevista na
   documentação (seção 5.3), convenções (código e comentários em português,
   nomes de entidades em português, commits convencionais em português) e o
   comando para rodar o projeto e os testes.
b) Crie a estrutura de pastas, requirements.txt, .env.example, .gitignore e
   um README.md inicial.
c) Inicialize o git com o primeiro commit.
Não implemente lógica ainda. Ao final, mostre a árvore de arquivos criada.
```

---

## FASE 1 — Modelo de dados + seed

```
Implemente o modelo de dados descrito na seção 6 da documentacao-tecnica.md
usando SQLAlchemy (app/models.py), com as entidades: Dimensao, Indicador,
AcaoEducacional, Resposta, MatrizDecisao, Consolidacao, Relatorio,
AuditoriaEdicao e Usuario.

Depois crie app/seed.py que popula:
1. As 3 dimensões (CO e AA com tipo_analise='classificacao'; PA com
   tipo_analise='predominancia').
2. Os 11 indicadores (4 CO + 3 AA + 4 PA) com código, nome, base teórica, afirmação Likert
   (textos exatos da seção 3 da documentação) e um cenário narrativo em
   storytelling para cada um. Para os cenários, escreva 3–5 frases no padrão:
   "Imagine a seguinte situação: [situação de trabalho concreta]... Em algumas
   organizações [comportamento é incentivado]; em outras, [não é]. Agora,
   reflita sobre como situações semelhantes acontecem na organização em que
   você trabalha." Adapte o miolo a cada indicador.
3. As 9 linhas da matriz de decisão (tabela da seção 4.4), incluindo no campo
   `descricao` uma orientação de 2–3 frases sobre o que a estratégia implica
   (nível de mediação, grau de estrutura, papel do DI).
4. Um usuário designer de demonstração (designer@demo.com / senha definida
   no seed, com hash).

Crie também um comando CLI (flask seed) e testes básicos de integridade do
seed. Rode os testes e mostre o resultado.
```

---

## FASE 2 — Coleta anônima (questionário narrativo)

```
Implemente o módulo de coleta:

1. Rota pública GET /q/<token>: valida o token da ação educacional (status
   'coletando'), exibe tela inicial explicando o objetivo e garantindo o
   anonimato, e apresenta os 11 indicadores como CARTÕES NARRATIVOS, um por
   vez, com: título do indicador, cenário em storytelling, afirmação de
   reflexão em destaque e escala Likert de 5 pontos com rótulos ("Discordo
   totalmente" ... "Concordo totalmente"), além de barra de progresso.
   Navegação anterior/próximo; envio único ao final.
2. POST /api/respostas: recebe o conjunto de respostas com um sessao_uuid
   gerado no cliente, valida (todos os itens respondidos, valores 1–5,
   ação ainda 'coletando') e persiste. Sem cookies de identificação, sem IP
   armazenado.
3. Tela de agradecimento ao final.

Design: limpo e acolhedor, paleta azul/verde institucional, tipografia legível,
mobile-first (colaboradores responderão pelo celular). Use Tailwind via CDN.
Escreva testes para a validação do POST. Rode e mostre.
```

---

## FASE 3 — Motor de cálculo, matriz e dashboard do DI

```
Implemente:

1. app/services/calculo.py — funções puras e testáveis:
   - escores_por_indicador(acao_id) -> dict
   - escores_por_dimensao(escores_indicadores) -> dict
   - classificar(escore) -> 'Baixa' | 'Moderada' | 'Alta'
     (limites: <=2.49 Baixa; <=3.49 Moderada; >=3.50 Alta; arredondamento
     half-up com Decimal para 2 casas ANTES de classificar)
   - ranking_pa(escores_indicadores) -> lista ordenada decrescente,
     marcando empates
2. app/services/matriz.py — obter_cenario(faixa_co, faixa_aa) consultando a
   tabela matriz_decisao. Erro explícito se a combinação não existir.
3. Endpoint POST /api/acoes/<id>/encerrar — muda status para 'encerrada',
   executa o cálculo e grava a Consolidacao (snapshot imutável com
   escores_json, faixas, ranking e cenário).
4. Painel do DI (autenticado com Flask-Login):
   - lista de ações educacionais com status e nº de respondentes;
   - criação de ação (gera token e exibe o link público para copiar);
   - dashboard da consolidação: gráfico de barras por indicador (Chart.js),
     medidores das dimensões CO e AA exibindo escore + faixa com cor
     (vermelho/âmbar/verde), ranking PA em pódio, e um cartão de destaque
     com o cenário da matriz e a estratégia educacional.

Testes obrigatórios: limites de faixa (2.49, 2.50, 3.49, 3.50), as 9
combinações da matriz, empate no ranking PA. Rode e mostre.
```

---

## FASE 4 — Agente de Apoio à Personalização

```
Implemente o agente:

1. Crie app/prompts/agente_sistema.md com EXATAMENTE o prompt de sistema da
   seção 7.3 da documentacao-tecnica.md.
2. app/services/agente.py:
   - montar_payload(consolidacao) seguindo o contrato de ENTRADA (seção 7.1);
   - gerar_relatorio(payload): chamada ao modelo "claude-sonnet-4-6" via SDK
     anthropic, max_tokens=4000, system = conteúdo do arquivo de prompt;
   - validação estrita da SAÍDA contra o schema da seção 7.2 (use pydantic);
     em JSON inválido, UMA retentativa anexando o erro; falhando de novo,
     registrar em log e retornar erro amigável ao DI;
   - persistir Relatorio com conteudo_agente (imutável) = conteudo_atual e
     status='rascunho'.
3. Endpoint POST /api/acoes/<id>/gerar-relatorio (somente ação encerrada e
   consolidada; se já existir rascunho, perguntar antes de regenerar).
4. Modo demonstração: se ANTHROPIC_API_KEY ausente, usar um relatório de
   exemplo fixo (fixtures/relatorio_demo.json) coerente com o schema, marcado
   visivelmente como "DEMONSTRAÇÃO — sem chamada à IA". Isso permite
   apresentar o protótipo à banca sem depender de rede.
5. Teste com mock da API cobrindo: payload correto, parsing feliz, retry e
   falha definitiva.

Rode os testes e mostre.
```

---

## FASE 5 — Mediação humana (revisão, validação e exportação)

```
Implemente o workflow de mediação humana — o coração conceitual do projeto:

1. Tela de revisão do relatório (rota do DI): layout em duas colunas —
   esquerda: rascunho original do agente (somente leitura); direita: campos
   editáveis por seção do JSON (diagnóstico, leitura por dimensão, estratégia,
   recomendações andragógicas, objetos de aprendizagem, esboço da trilha,
   alertas, perguntas ao DI). Botões: "Salvar edição", "Validar relatório",
   "Rejeitar".
2. Regras de estado (backend, não apenas UI):
   rascunho -> em_revisao (primeira edição salva)
   rascunho|em_revisao -> validado (registra validado_por e validado_em)
   rascunho|em_revisao -> rejeitado (justificativa obrigatória; permite gerar
   novo rascunho)
   validado -> imutável.
3. Cada edição grava AuditoriaEdicao (campo, valor_antes, valor_depois,
   usuário, timestamp). Adicione na tela um contador discreto: "N alterações
   humanas sobre a sugestão da IA".
4. Exportação GET /api/relatorios/<id>/export.pdf — SOMENTE se validado.
   O PDF traz cabeçalho da ação educacional, os escores e o cenário, o
   conteúdo validado e o selo: "Recomendações geradas por agente de IA e
   validadas pelo Designer Instrucional [nome] em [data]". Use WeasyPrint;
   se a instalação for problemática no ambiente, gere uma página HTML
   print-friendly como alternativa e me avise.
5. Testes: transições de estado válidas e inválidas, bloqueio de exportação
   sem validação, justificativa obrigatória na rejeição, registro de auditoria.

Ao final: rode a suíte completa, suba o servidor, e me entregue um roteiro de
demonstração de 10 passos (criar ação -> responder questionário -> encerrar ->
gerar relatório -> revisar -> validar -> exportar) para eu apresentar à banca.
```

---

## Dicas de condução no Claude Code

- **Uma fase por vez**: valide o resultado (rode `pytest` e abra o app) antes de colar a fase seguinte. Se algo sair errado, corrija na mesma conversa antes de avançar.
- **`/clear` entre fases longas** se o contexto ficar pesado — o `CLAUDE.md` criado na Fase 0 garante que o Claude Code reencontre as regras do projeto.
- **Commits por fase**: peça "faça o commit desta fase com mensagem convencional" ao final de cada uma.
- **Custo da API**: para desenvolver e demonstrar sem gastar tokens, use o modo demonstração da Fase 4 (sem `ANTHROPIC_API_KEY`); configure a chave real apenas para a validação final com o agente de verdade.
- Documentação oficial do Claude Code: https://docs.claude.com/en/docs/claude-code/overview
