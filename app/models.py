"""Entidades SQLAlchemy do IndicaDI (seção 6 da documentação técnica)."""
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


def _agora():
    return datetime.now(timezone.utc)


class Dimensao(db.Model):
    """Dimensão do modelo conceitual: 'CO', 'AA' ou 'PA'."""

    __tablename__ = "dimensoes"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(2), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    tipo_analise = db.Column(db.String(20), nullable=False)  # 'classificacao' | 'predominancia'

    indicadores = db.relationship(
        "Indicador", back_populates="dimensao", order_by="Indicador.ordem"
    )

    def __repr__(self):
        return f"<Dimensao {self.codigo}>"


class Indicador(db.Model):
    """Indicador de um cartão narrativo (dado editável pela pesquisadora)."""

    __tablename__ = "indicadores"

    id = db.Column(db.Integer, primary_key=True)
    dimensao_id = db.Column(db.Integer, db.ForeignKey("dimensoes.id"), nullable=False)
    codigo = db.Column(db.String(4), unique=True, nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    base_teorica = db.Column(db.String(200))
    cenario_narrativo = db.Column(db.Text, nullable=False)
    afirmacao = db.Column(db.Text, nullable=False)
    ordem = db.Column(db.Integer, nullable=False, default=0)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    dimensao = db.relationship("Dimensao", back_populates="indicadores")
    respostas = db.relationship("Resposta", back_populates="indicador")

    def __repr__(self):
        return f"<Indicador {self.codigo}>"


class Usuario(UserMixin, db.Model):
    """Usuário do sistema (papel 'designer' ou 'admin')."""

    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    papel = db.Column(db.String(20), nullable=False, default="designer")

    def definir_senha(self, senha_texto_plano):
        self.senha_hash = generate_password_hash(senha_texto_plano)

    def check_senha(self, senha_texto_plano):
        return check_password_hash(self.senha_hash, senha_texto_plano)

    def __repr__(self):
        return f"<Usuario {self.email}>"


class AcaoEducacional(db.Model):
    """Ação educacional: campanha de diagnóstico de um público-alvo."""

    __tablename__ = "acoes_educacionais"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    publico_alvo = db.Column(db.String(200))
    token_acesso = db.Column(db.String(64), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="coletando")  # 'coletando' | 'encerrada'
    criada_em = db.Column(db.DateTime, nullable=False, default=_agora)
    designer_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    designer = db.relationship("Usuario")
    respostas = db.relationship("Resposta", back_populates="acao")
    consolidacoes = db.relationship("Consolidacao", back_populates="acao")

    def __repr__(self):
        return f"<AcaoEducacional {self.titulo}>"


class Resposta(db.Model):
    """Resposta anônima de um colaborador a um indicador (item Likert 1-5)."""

    __tablename__ = "respostas"

    id = db.Column(db.Integer, primary_key=True)
    acao_id = db.Column(db.Integer, db.ForeignKey("acoes_educacionais.id"), nullable=False)
    sessao_uuid = db.Column(db.String(36), nullable=False)
    indicador_id = db.Column(db.Integer, db.ForeignKey("indicadores.id"), nullable=False)
    valor = db.Column(db.Integer, nullable=False)
    respondido_em = db.Column(db.DateTime, nullable=False, default=_agora)

    __table_args__ = (
        db.CheckConstraint("valor BETWEEN 1 AND 5", name="ck_resposta_valor_likert"),
    )

    acao = db.relationship("AcaoEducacional", back_populates="respostas")
    indicador = db.relationship("Indicador", back_populates="respostas")

    def __repr__(self):
        return f"<Resposta acao={self.acao_id} indicador={self.indicador_id} valor={self.valor}>"


class MatrizDecisao(db.Model):
    """Linha da matriz de decisão determinística (9 cenários CO x AA)."""

    __tablename__ = "matriz_decisao"

    id = db.Column(db.Integer, primary_key=True)
    faixa_co = db.Column(db.String(10), nullable=False)  # 'Baixa' | 'Moderada' | 'Alta'
    faixa_aa = db.Column(db.String(10), nullable=False)
    estrategia = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("faixa_co", "faixa_aa", name="uq_matriz_decisao_cenario"),
    )

    def __repr__(self):
        return f"<MatrizDecisao {self.faixa_co}x{self.faixa_aa}>"


class Consolidacao(db.Model):
    """Snapshot imutável dos escores, faixas, ranking e cenário no encerramento."""

    __tablename__ = "consolidacoes"

    id = db.Column(db.Integer, primary_key=True)
    acao_id = db.Column(db.Integer, db.ForeignKey("acoes_educacionais.id"), nullable=False)
    n_respondentes = db.Column(db.Integer, nullable=False)
    escores_json = db.Column(db.Text, nullable=False)
    faixa_co = db.Column(db.String(10), nullable=False)
    faixa_aa = db.Column(db.String(10), nullable=False)
    ranking_pa = db.Column(db.Text, nullable=False)
    cenario_id = db.Column(db.Integer, db.ForeignKey("matriz_decisao.id"), nullable=False)
    gerada_em = db.Column(db.DateTime, nullable=False, default=_agora)

    acao = db.relationship("AcaoEducacional", back_populates="consolidacoes")
    cenario = db.relationship("MatrizDecisao")
    relatorios = db.relationship("Relatorio", back_populates="consolidacao")

    def __repr__(self):
        return f"<Consolidacao acao={self.acao_id}>"


class Relatorio(db.Model):
    """Relatório do agente e workflow de mediação humana."""

    __tablename__ = "relatorios"

    id = db.Column(db.Integer, primary_key=True)
    consolidacao_id = db.Column(db.Integer, db.ForeignKey("consolidacoes.id"), nullable=False)
    conteudo_agente = db.Column(db.Text, nullable=False)  # JSON original, imutável
    conteudo_atual = db.Column(db.Text, nullable=False)  # JSON editado pelo DI
    status = db.Column(db.String(20), nullable=False, default="rascunho")
    # 'rascunho' | 'em_revisao' | 'validado' | 'rejeitado'
    justificativa = db.Column(db.Text)
    validado_por = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    validado_em = db.Column(db.DateTime)

    consolidacao = db.relationship("Consolidacao", back_populates="relatorios")
    validador = db.relationship("Usuario")
    edicoes = db.relationship("AuditoriaEdicao", back_populates="relatorio")

    def __repr__(self):
        return f"<Relatorio {self.id} status={self.status}>"


class AuditoriaEdicao(db.Model):
    """Registro de cada edição do DI sobre o conteúdo do relatório do agente."""

    __tablename__ = "auditoria_edicoes"

    id = db.Column(db.Integer, primary_key=True)
    relatorio_id = db.Column(db.Integer, db.ForeignKey("relatorios.id"), nullable=False)
    campo = db.Column(db.String(100), nullable=False)
    valor_antes = db.Column(db.Text)
    valor_depois = db.Column(db.Text)
    editado_em = db.Column(db.DateTime, nullable=False, default=_agora)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    relatorio = db.relationship("Relatorio", back_populates="edicoes")
    usuario = db.relationship("Usuario")

    def __repr__(self):
        return f"<AuditoriaEdicao relatorio={self.relatorio_id} campo={self.campo}>"
