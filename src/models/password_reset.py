from src.models import db
from datetime import datetime, timedelta
import secrets

class PasswordResetToken(db.Model):
    __tablename__ = 'password_reset_token'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    token = db.Column(db.String(255), unique=True, nullable=False, index=True)
    tipo = db.Column(db.String(20), nullable=False)  # 'admin' ou 'membro'
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    expira_em = db.Column(db.DateTime, default=lambda: datetime.utcnow() + timedelta(hours=24))
    utilizado = db.Column(db.Boolean, default=False)
    
    @staticmethod
    def gerar_token():
        """Gera um token seguro aleatório"""
        return secrets.token_urlsafe(32)
    
    def is_valido(self):
        """Verifica se o token ainda é válido"""
        return not self.utilizado and datetime.utcnow() < self.expira_em
    
    def marcar_como_utilizado(self):
        """Marca o token como utilizado"""
        self.utilizado = True
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'tipo': self.tipo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'expira_em': self.expira_em.isoformat() if self.expira_em else None,
            'utilizado': self.utilizado,
            'valido': self.is_valido()
        }
    
    def __repr__(self):
        return f'<PasswordResetToken {self.email}>'
