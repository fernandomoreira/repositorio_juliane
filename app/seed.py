"""Carga inicial do banco: dimensões, indicadores, matriz de decisão e
usuário designer de demonstração (seções 3, 4.4 e 6 da documentação técnica).
"""
import click

from app import db
from app.models import Dimensao, Indicador, MatrizDecisao, Usuario

EMAIL_DESIGNER_DEMO = "designer@demo.com"
SENHA_DESIGNER_DEMO = "IndicaDI@2026"

DIMENSOES = [
    {"codigo": "CO", "nome": "Cultura Organizacional", "tipo_analise": "classificacao"},
    {"codigo": "AA", "nome": "Autonomia da Aprendizagem", "tipo_analise": "classificacao"},
    {"codigo": "PA", "nome": "Preferência de Aprendizagem", "tipo_analise": "predominancia"},
]

INDICADORES = [
    # --- Cultura Organizacional (CO1-CO4) ---
    {
        "codigo": "CO1",
        "dimensao": "CO",
        "nome": "Valorização da Aprendizagem",
        "base_teorica": None,
        "ordem": 1,
        "cenario_narrativo": (
            "Imagine a seguinte situação: um colaborador identifica uma lacuna em suas "
            "competências e pergunta ao seu gestor se pode participar de um curso ou "
            "treinamento. Em algumas organizações, o tempo e o investimento em "
            "aprendizagem são tratados como prioridade e o pedido é prontamente apoiado; "
            "em outras, a solicitação é vista como dispensável diante das demandas do dia "
            "a dia e acaba sendo adiada indefinidamente. Agora, reflita sobre como "
            "situações semelhantes acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Na organização em que trabalho, a aprendizagem e o desenvolvimento dos "
            "colaboradores são valorizados."
        ),
    },
    {
        "codigo": "CO2",
        "dimensao": "CO",
        "nome": "Compartilhamento de Conhecimento",
        "base_teorica": None,
        "ordem": 2,
        "cenario_narrativo": (
            "Imagine a seguinte situação: uma colaboradora experiente descobre um atalho "
            "que resolve um problema recorrente no seu setor e decide compartilhar essa "
            "solução com os colegas. Em algumas organizações, esse tipo de troca é "
            "incentivado por meio de reuniões, murais ou canais internos, e quem "
            "compartilha é reconhecido por isso; em outras, o conhecimento fica restrito "
            "a quem o descobriu, seja por falta de espaço para isso, seja por receio de "
            "perder relevância. Agora, reflita sobre como situações semelhantes acontecem "
            "na organização em que você trabalha."
        ),
        "afirmacao": (
            "Na organização em que trabalho, os colaboradores são incentivados a "
            "compartilhar conhecimentos, experiências e boas práticas."
        ),
    },
    {
        "codigo": "CO3",
        "dimensao": "CO",
        "nome": "Abertura à Inovação",
        "base_teorica": None,
        "ordem": 3,
        "cenario_narrativo": (
            "Imagine a seguinte situação: um colaborador percebe que um processo poderia "
            "ser feito de forma mais eficiente e propõe uma mudança na maneira como a "
            "equipe realiza uma atividade rotineira. Em algumas organizações, essa "
            "iniciativa é ouvida com atenção e testada, mesmo que represente sair do "
            "padrão estabelecido; em outras, a sugestão esbarra na resistência de "
            "'sempre foi feito assim' e não avança. Agora, reflita sobre como situações "
            "semelhantes acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Na organização em que trabalho, novas ideias e diferentes formas de "
            "realizar as atividades são incentivadas quando podem contribuir para a "
            "melhoria do trabalho."
        ),
    },
    {
        "codigo": "CO4",
        "dimensao": "CO",
        "nome": "Apoio da Liderança",
        "base_teorica": None,
        "ordem": 4,
        "cenario_narrativo": (
            "Imagine a seguinte situação: um colaborador é convidado para um workshop "
            "que ocorre durante o horário de expediente e precisa da autorização e do "
            "apoio do seu líder para participar. Em algumas organizações, a liderança "
            "reorganiza a agenda da equipe e incentiva ativamente essa participação; em "
            "outras, a liderança trata a ausência como um problema operacional e "
            "desestimula, ainda que veladamente, esse tipo de investimento em "
            "desenvolvimento. Agora, reflita sobre como situações semelhantes acontecem "
            "na organização em que você trabalha."
        ),
        "afirmacao": (
            "Na organização em que trabalho, a liderança incentiva e apoia a "
            "participação dos colaboradores em atividades de aprendizagem e "
            "desenvolvimento profissional."
        ),
    },
    # --- Autonomia da Aprendizagem (AA1-AA3) ---
    {
        "codigo": "AA1",
        "dimensao": "AA",
        "nome": "Autodireção da Aprendizagem",
        "base_teorica": "Andragogia (Knowles)",
        "ordem": 1,
        "cenario_narrativo": (
            "Imagine a seguinte situação: durante a execução de uma tarefa, um "
            "colaborador percebe que não domina totalmente uma ferramenta ou um "
            "conceito necessário para concluí-la bem. Algumas pessoas, diante dessa "
            "lacuna, tomam a iniciativa de buscar por conta própria um vídeo, um curso "
            "ou um material que resolva a necessidade identificada; outras preferem "
            "esperar que a empresa ofereça um treinamento formal para isso. Agora, "
            "reflita sobre como situações semelhantes acontecem na organização em que "
            "você trabalha."
        ),
        "afirmacao": (
            "Costumo buscar novas oportunidades de aprendizagem quando identifico "
            "necessidades relacionadas ao meu trabalho."
        ),
    },
    {
        "codigo": "AA2",
        "dimensao": "AA",
        "nome": "Autoaprendizagem Contínua",
        "base_teorica": "Heutagogia",
        "ordem": 2,
        "cenario_narrativo": (
            "Imagine a seguinte situação: uma mudança de sistema, processo ou "
            "tecnologia é anunciada no setor de um colaborador, exigindo novas "
            "competências num prazo relativamente curto. Algumas pessoas passam a "
            "estudar por iniciativa própria, de forma contínua e autodirigida, mesmo "
            "sem cobrança explícita; outras só se atualizam quando são formalmente "
            "convocadas para um treinamento. Agora, reflita sobre como situações "
            "semelhantes acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Procuro aprender continuamente para acompanhar mudanças e desenvolver "
            "novas competências profissionais."
        ),
    },
    {
        "codigo": "AA3",
        "dimensao": "AA",
        "nome": "Aprendizagem em Rede",
        "base_teorica": "Conectivismo",
        "ordem": 3,
        "cenario_narrativo": (
            "Imagine a seguinte situação: um colaborador enfrenta um problema de "
            "trabalho que nunca havia visto antes e não sabe, de imediato, como "
            "resolvê-lo. Algumas pessoas recorrem a uma rede diversificada de colegas, "
            "fóruns, comunidades on-line e outras fontes de informação para montar a "
            "solução; outras se limitam a insistir sozinhas ou a esperar que alguém "
            "lhes diga o que fazer. Agora, reflita sobre como situações semelhantes "
            "acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Costumo utilizar diferentes pessoas, tecnologias e fontes de informação "
            "para aprender e resolver situações relacionadas ao meu trabalho."
        ),
    },
    # --- Preferência de Aprendizagem (PA1-PA4) ---
    {
        "codigo": "PA1",
        "dimensao": "PA",
        "nome": "Preferência por Recursos Audiovisuais",
        "base_teorica": None,
        "ordem": 1,
        "cenario_narrativo": (
            "Imagine a seguinte situação: uma colaboradora precisa aprender a operar "
            "um novo equipamento ou sistema e recebe, ao mesmo tempo, um manual em "
            "texto e um vídeo demonstrativo sobre o mesmo assunto. Para algumas "
            "pessoas, assistir à demonstração em vídeo, com imagens e narração, torna "
            "o aprendizado muito mais claro e rápido; para outras, esse formato não "
            "faz tanta diferença. Agora, reflita sobre como situações semelhantes "
            "acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Aprendo melhor quando os conteúdos são apresentados por meio de recursos "
            "audiovisuais, como vídeos, demonstrações, imagens ou infográficos."
        ),
    },
    {
        "codigo": "PA2",
        "dimensao": "PA",
        "nome": "Preferência por Aprendizagem Baseada na Prática",
        "base_teorica": None,
        "ordem": 2,
        "cenario_narrativo": (
            "Imagine a seguinte situação: um colaborador participa de um treinamento "
            "sobre uma nova ferramenta e, ao final da explicação teórica, tem a "
            "oportunidade de simular ou aplicar o conteúdo em uma situação parecida "
            "com o seu dia a dia de trabalho. Para algumas pessoas, é exatamente esse "
            "momento de colocar a mão na massa que faz o conteúdo realmente ficar "
            "claro; para outras, a parte prática pesa menos do que a explicação em si. "
            "Agora, reflita sobre como situações semelhantes acontecem na organização "
            "em que você trabalha."
        ),
        "afirmacao": (
            "Aprendo melhor quando posso realizar atividades práticas, simulações ou "
            "aplicar o conteúdo em situações próximas às minhas atividades "
            "profissionais."
        ),
    },
    {
        "codigo": "PA3",
        "dimensao": "PA",
        "nome": "Preferência por Aprendizagem Colaborativa",
        "base_teorica": None,
        "ordem": 3,
        "cenario_narrativo": (
            "Imagine a seguinte situação: durante um treinamento, os participantes "
            "são divididos em pequenos grupos para discutir um caso, trocar "
            "experiências e construir juntos uma solução antes de apresentá-la para o "
            "restante da turma. Para algumas pessoas, esse momento de troca com os "
            "colegas é o que mais contribui para o aprendizado; para outras, esse "
            "formato é menos relevante do que estudar individualmente. Agora, reflita "
            "sobre como situações semelhantes acontecem na organização em que você "
            "trabalha."
        ),
        "afirmacao": (
            "Aprendo melhor quando posso trocar experiências, discutir ideias e "
            "construir conhecimentos em conjunto com outras pessoas."
        ),
    },
    {
        "codigo": "PA4",
        "dimensao": "PA",
        "nome": "Preferência por Leitura e Reflexão",
        "base_teorica": None,
        "ordem": 4,
        "cenario_narrativo": (
            "Imagine a seguinte situação: antes de aplicar um novo procedimento no "
            "trabalho, um colaborador recebe um material escrito — um guia, um manual "
            "ou um texto explicativo — para estudar com calma antes de colocar em "
            "prática. Para algumas pessoas, esse tempo de leitura individual e "
            "reflexão sobre o conteúdo é o que garante um aprendizado mais sólido; "
            "para outras, esse formato é menos importante do que a experiência direta "
            "ou a interação com outras pessoas. Agora, reflita sobre como situações "
            "semelhantes acontecem na organização em que você trabalha."
        ),
        "afirmacao": (
            "Aprendo melhor quando posso estudar por meio de textos, guias ou "
            "materiais escritos, refletindo sobre o conteúdo antes de aplicá-lo."
        ),
    },
]

MATRIZ_DECISAO = [
    {
        "faixa_co": "Baixa",
        "faixa_aa": "Baixa",
        "estrategia": "Aprendizagem estruturada com alta mediação",
        "descricao": (
            "O ambiente organizacional oferece pouco suporte à aprendizagem e o público "
            "apresenta baixa autonomia, exigindo um desenho fortemente estruturado, com "
            "etapas bem definidas e checkpoints frequentes. O Designer Instrucional deve "
            "atuar como principal referência de mediação, oferecendo instruções claras, "
            "feedback constante e reduzindo ao máximo a ambiguidade nas atividades "
            "propostas."
        ),
    },
    {
        "faixa_co": "Baixa",
        "faixa_aa": "Moderada",
        "estrategia": "Estratégias híbridas com apoio gradual",
        "descricao": (
            "Mesmo com autonomia intermediária do público, a cultura pouco favorável à "
            "aprendizagem exige que o suporte institucional seja compensado por um "
            "desenho instrucional que combine momentos guiados com espaços de "
            "exploração mais livre. O DI deve equilibrar estrutura e liberdade, "
            "retirando gradualmente o apoio conforme o colaborador demonstra progresso."
        ),
    },
    {
        "faixa_co": "Baixa",
        "faixa_aa": "Alta",
        "estrategia": "Aprendizagem flexível e incentivo à autoaprendizagem",
        "descricao": (
            "O público já demonstra autonomia elevada, mas a cultura organizacional "
            "oferece pouco incentivo formal à aprendizagem, o que pode desmotivar a "
            "iniciativa individual. O DI deve priorizar formatos flexíveis e "
            "autodirigidos, ao mesmo tempo em que sinaliza, ao restante da organização, "
            "o valor dessas iniciativas para fortalecer o suporte institucional."
        ),
    },
    {
        "faixa_co": "Moderada",
        "faixa_aa": "Baixa",
        "estrategia": "Trilhas guiadas e acompanhamento contínuo",
        "descricao": (
            "A cultura organizacional já oferece algum suporte à aprendizagem, mas o "
            "público ainda depende fortemente de direcionamento externo. O DI deve "
            "construir trilhas guiadas, com sequência clara de etapas e acompanhamento "
            "próximo, aproveitando o ambiente mais favorável para reforçar a confiança "
            "do colaborador em seu próprio processo de aprendizagem."
        ),
    },
    {
        "faixa_co": "Moderada",
        "faixa_aa": "Moderada",
        "estrategia": "Estratégias híbridas e colaborativas",
        "descricao": (
            "Tanto a cultura quanto a autonomia estão em nível intermediário, o que "
            "abre espaço para um desenho equilibrado entre mediação e liberdade. O DI "
            "pode explorar formatos colaborativos e híbridos, alternando momentos "
            "estruturados com atividades que estimulem a troca entre pares e a tomada "
            "de iniciativa."
        ),
    },
    {
        "faixa_co": "Moderada",
        "faixa_aa": "Alta",
        "estrategia": "Trilhas flexíveis e maior autonomia",
        "descricao": (
            "O público apresenta autonomia elevada e conta com uma cultura "
            "organizacional razoavelmente favorável, permitindo trilhas mais "
            "flexíveis, com menos etapas obrigatórias. O papel do DI se volta para "
            "curar boas opções de conteúdo e formato, deixando ao colaborador a "
            "definição do ritmo e da ordem de consumo."
        ),
    },
    {
        "faixa_co": "Alta",
        "faixa_aa": "Baixa",
        "estrategia": "Desenvolvimento progressivo da autonomia",
        "descricao": (
            "A organização já valoriza fortemente a aprendizagem, mas o público ainda "
            "não desenvolveu plena autonomia para conduzir seu próprio processo. O DI "
            "deve desenhar uma jornada com mediação inicialmente mais próxima, "
            "reduzindo-a de forma progressiva e deliberada, para desenvolver a "
            "autonomia do colaborador aproveitando o suporte institucional já "
            "existente."
        ),
    },
    {
        "faixa_co": "Alta",
        "faixa_aa": "Moderada",
        "estrategia": "Redução gradual da mediação",
        "descricao": (
            "Com uma cultura organizacional forte e autonomia intermediária, o cenário "
            "favorece uma transição gradual de um modelo mais mediado para um modelo "
            "mais autodirigido. O DI deve planejar pontos de checagem que vão se "
            "espaçando ao longo da trilha, transferindo progressivamente a "
            "responsabilidade pelo processo ao colaborador."
        ),
    },
    {
        "faixa_co": "Alta",
        "faixa_aa": "Alta",
        "estrategia": "Trilhas autodirigidas e personalizadas",
        "descricao": (
            "Tanto a cultura organizacional quanto a autonomia do público estão em "
            "nível elevado, criando as condições ideais para trilhas autodirigidas e "
            "altamente personalizadas. O papel do DI se concentra em curar um "
            "repertório rico de recursos e formatos, deixando ao colaborador a máxima "
            "liberdade para definir seu próprio percurso de aprendizagem."
        ),
    },
]


def _seed_dimensoes():
    dimensoes = {}
    for dados in DIMENSOES:
        dimensao = Dimensao.query.filter_by(codigo=dados["codigo"]).first()
        if dimensao is None:
            dimensao = Dimensao(**dados)
            db.session.add(dimensao)
        dimensoes[dados["codigo"]] = dimensao
    db.session.flush()
    return dimensoes


def _seed_indicadores(dimensoes):
    for dados in INDICADORES:
        if Indicador.query.filter_by(codigo=dados["codigo"]).first():
            continue
        campos = {chave: valor for chave, valor in dados.items() if chave != "dimensao"}
        db.session.add(Indicador(dimensao=dimensoes[dados["dimensao"]], **campos))


def _seed_matriz_decisao():
    for dados in MATRIZ_DECISAO:
        existe = MatrizDecisao.query.filter_by(
            faixa_co=dados["faixa_co"], faixa_aa=dados["faixa_aa"]
        ).first()
        if existe:
            continue
        db.session.add(MatrizDecisao(**dados))


def _seed_usuario_designer():
    if Usuario.query.filter_by(email=EMAIL_DESIGNER_DEMO).first():
        return
    designer = Usuario(
        nome="Designer Demonstração",
        email=EMAIL_DESIGNER_DEMO,
        papel="designer",
    )
    designer.definir_senha(SENHA_DESIGNER_DEMO)
    db.session.add(designer)


def popular_banco():
    """Popula o banco de forma idempotente (seguro rodar mais de uma vez)."""
    dimensoes = _seed_dimensoes()
    _seed_indicadores(dimensoes)
    _seed_matriz_decisao()
    _seed_usuario_designer()
    db.session.commit()


def registrar_comando_seed(app):
    @app.cli.command("seed")
    def seed_cli():
        """Popula o banco com dimensões, indicadores, matriz e usuário demo."""
        db.create_all()
        popular_banco()
        click.echo("Banco populado com sucesso.")
        click.echo(f"Designer demo: {EMAIL_DESIGNER_DEMO} / {SENHA_DESIGNER_DEMO}")
