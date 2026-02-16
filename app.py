import os
import sys
from flask import Flask, send_from_directory, jsonify, session, request
from datetime import timedelta

# Adicionar diretório ao path
sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.admin import Admin
from src.models.membro import Membro
from src.models.noticia import Noticia
from src.models.documento import Documento
from src.models.password_reset import PasswordResetToken

def create_app():
    """Factory para criar a aplicação Flask"""
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'src/static'))
    
    # Configurações
    app.config['SECRET_KEY'] = 'apac_go_secret_key_2025_secure_random_string_v2'
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'src/database/apac_go.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = False
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max upload
    
    # Garantir que o diretório do banco de dados exista
    db_path = os.path.join(os.path.dirname(__file__), 'src/database')
    if not os.path.exists(db_path):
        os.makedirs(db_path)
        
    # Inicializar banco de dados
    db.init_app(app)
    
    # Criar tabelas e dados iniciais
    with app.app_context():
        db.create_all()
        
        # Criar super administrador padrão se não existir
        if not Admin.query.filter_by(email='sivierojf@gmail.com').first():
            super_admin = Admin(
                nome='Super Administrador',
                email='sivierojf@gmail.com',
                is_super_admin=True,
                ativo=True
            )
            super_admin.set_password('Admin@2025')
            db.session.add(super_admin)
            db.session.commit()
            print('✓ Super administrador criado: sivierojf@gmail.com / Admin@2025')
    
    # Registrar rotas
    from src.routes.auth import auth_bp
    from src.routes.membros import membros_bp
    from src.routes.noticias import noticias_bp
    from src.routes.admins import admins_bp
    from src.routes.exportar import exportar_bp
    from src.routes.publico import publico_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(membros_bp, url_prefix='/api')
    app.register_blueprint(noticias_bp, url_prefix='/api')
    app.register_blueprint(admins_bp, url_prefix='/api')
    app.register_blueprint(exportar_bp, url_prefix='/api')
    app.register_blueprint(publico_bp)
    
    # Rota para servir arquivos estáticos
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve(path):
        static_folder = app.static_folder
        if path and os.path.exists(os.path.join(static_folder, path)):
            return send_from_directory(static_folder, path)
        else:
            index_path = os.path.join(static_folder, 'index.html')
            if os.path.exists(index_path):
                return send_from_directory(static_folder, 'index.html')
            return "Not found", 404
    
    # Tratamento de erros
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Não encontrado'}), 404
    
    @app.errorhandler(500)
    def server_error(error):
        return jsonify({'error': 'Erro interno do servidor'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
