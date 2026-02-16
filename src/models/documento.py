from src.models import db
from datetime import datetime

class Documento(db.Model):
    __tablename__ = 'documento'
    
    id = db.Column(db.Integer, primary_key=True)
    membro_id = db.Column(db.Integer, db.ForeignKey('membro.id'), nullable=False, index=True)
    
    nome = db.Column(db.String(255), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # RG, CPF, Certidão, etc
    arquivo = db.Column(db.String(500), nullable=False)  # Nome do arquivo salvo
    tamanho = db.Column(db.Integer)  # Tamanho em bytes
    
    data_upload = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'membro_id': self.membro_id,
            'nome': self.nome,
            'tipo': self.tipo,
            'arquivo': self.arquivo,
            'tamanho': self.tamanho,
            'data_upload': self.data_upload.isoformat() if self.data_upload else None
        }
    
    def __repr__(self):
        return f'<Documento {self.nome}>'
