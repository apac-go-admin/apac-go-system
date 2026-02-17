from src.models import db
from datetime import datetime

class Noticia(db.Model):
    __tablename__ = 'noticia'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False, index=True)
    subtitulo = db.Column(db.String(255))
    conteudo = db.Column(db.Text, nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=False)
    
    publicada = db.Column(db.Boolean, default=False, index=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    data_publicacao = db.Column(db.DateTime)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    visualizacoes = db.Column(db.Integer, default=0)
    imagem = db.Column(db.String(500))  # Caminho da imagem
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'subtitulo': self.subtitulo,
            'conteudo': self.conteudo,
            'autor_id': self.autor_id,
            'publicada': self.publicada,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_publicacao': self.data_publicacao.isoformat() if self.data_publicacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'visualizacoes': self.visualizacoes,
            'imagem': self.imagem
        }
    
    def __repr__(self):
        return f'<Noticia {self.titulo}>'
