"""Testes de integridade do seed (dimensões, indicadores, matriz e usuário demo)."""
from app.models import Dimensao, Indicador, MatrizDecisao, Usuario
from app.seed import EMAIL_DESIGNER_DEMO, SENHA_DESIGNER_DEMO, popular_banco


def test_seed_cria_tres_dimensoes(app):
    popular_banco()
    dimensoes = Dimensao.query.all()
    assert len(dimensoes) == 3

    por_codigo = {d.codigo: d for d in dimensoes}
    assert por_codigo["CO"].tipo_analise == "classificacao"
    assert por_codigo["AA"].tipo_analise == "classificacao"
    assert por_codigo["PA"].tipo_analise == "predominancia"


def test_seed_cria_onze_indicadores_distribuidos_por_dimensao(app):
    popular_banco()
    indicadores = Indicador.query.all()
    assert len(indicadores) == 11

    contagem_por_dimensao = {"CO": 0, "AA": 0, "PA": 0}
    codigos = set()
    for indicador in indicadores:
        contagem_por_dimensao[indicador.dimensao.codigo] += 1
        codigos.add(indicador.codigo)
        assert indicador.cenario_narrativo.strip() != ""
        assert indicador.afirmacao.strip() != ""

    assert contagem_por_dimensao == {"CO": 4, "AA": 3, "PA": 4}
    assert codigos == {
        "CO1", "CO2", "CO3", "CO4",
        "AA1", "AA2", "AA3",
        "PA1", "PA2", "PA3", "PA4",
    }


def test_seed_indicadores_aa_tem_base_teorica(app):
    popular_banco()
    aa1 = Indicador.query.filter_by(codigo="AA1").first()
    aa2 = Indicador.query.filter_by(codigo="AA2").first()
    aa3 = Indicador.query.filter_by(codigo="AA3").first()
    assert aa1.base_teorica == "Andragogia (Knowles)"
    assert aa2.base_teorica == "Heutagogia"
    assert aa3.base_teorica == "Conectivismo"


def test_seed_matriz_decisao_cobre_as_nove_combinacoes(app):
    popular_banco()
    linhas = MatrizDecisao.query.all()
    assert len(linhas) == 9

    faixas = {"Baixa", "Moderada", "Alta"}
    combinacoes = {(linha.faixa_co, linha.faixa_aa) for linha in linhas}
    assert combinacoes == {(co, aa) for co in faixas for aa in faixas}

    for linha in linhas:
        assert linha.estrategia.strip() != ""
        assert linha.descricao.strip() != ""


def test_seed_cria_usuario_designer_demo_com_senha_com_hash(app):
    popular_banco()
    designer = Usuario.query.filter_by(email=EMAIL_DESIGNER_DEMO).first()

    assert designer is not None
    assert designer.papel == "designer"
    assert designer.senha_hash != SENHA_DESIGNER_DEMO
    assert designer.check_senha(SENHA_DESIGNER_DEMO)
    assert not designer.check_senha("senha-errada")


def test_seed_e_idempotente(app):
    popular_banco()
    popular_banco()

    assert Dimensao.query.count() == 3
    assert Indicador.query.count() == 11
    assert MatrizDecisao.query.count() == 9
    assert Usuario.query.filter_by(email=EMAIL_DESIGNER_DEMO).count() == 1
