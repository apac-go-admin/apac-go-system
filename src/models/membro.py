from src.models import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class Membro(db.Model):
    __tablename__ = 'membro'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Dados pessoais
    nome = db.Column(db.String(150), nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    telefone = db.Column(db.String(20))
    cpf = db.Column(db.String(14), unique=True)
    rg = db.Column(db.String(20))
    data_nascimento = db.Column(db.String(10))
    profissao = db.Column(db.String(100))
    
    # Endereço
    endereco = db.Column(db.String(255))
    numero = db.Column(db.String(20))
    complemento = db.Column(db.String(255))
    bairro = db.Column(db.String(100))
    cidade = db.Column(db.String(100))
    estado = db.Column(db.String(2))
    cep = db.Column(db.String(10))
    
    # Autenticação
    senha_hash = db.Column(db.String(255))
    
    # Status e controle
    ativo = db.Column(db.Boolean, default=True, index=True)
    aprovado = db.Column(db.Boolean, default=False, index=True)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    data_aprovacao = db.Column(db.DateTime)
    aprovado_por = db.Column(db.Integer, db.ForeignKey('admin.id'))
    
    # Observações
    observacoes = db.Column(db.Text)
    
    # Relacionamentos
    documentos = db.relationship('Documento', backref='membro', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, senha):
        """Criptografa e armazena a senha"""
        if senha:
            self.senha_hash = generate_password_hash(senha)
    
    def check_password(self, senha):
        """Verifica se a senha está correta"""
        if not self.senha_hash:
            return False
        return check_password_hash(self.senha_hash, senha)
    
    def to_dict(self, incluir_endereco=True):
        data = {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'telefone': self.telefone,
            'cpf': self.cpf,
            'rg': self.rg,
            'data_nascimento': self.data_nascimento,
            'profissao': self.profissao,
            'ativo': self.ativo,
            'aprovado': self.aprovado,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'data_aprovacao': self.data_aprovacao.isoformat() if self.data_aprovacao else None,
            'aprovado_por': self.aprovado_por,
            'observacoes': self.observacoes
        }
        
        if incluir_endereco:
            data.update({
                'endereco': self.endereco,
                'numero': self.numero,
                'complemento': self.complemento,
                'bairro': self.bairro,
                'cidade': self.cidade,
                'estado': self.estado,
                'cep': self.cep
            })
        
        return data
    
    def __repr__(self):
        return f'<Membro {self.nome}>'
