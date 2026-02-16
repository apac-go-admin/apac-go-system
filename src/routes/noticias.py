from flask import Blueprint, request, jsonify, session
from src.models import db
from src.models.noticia import Noticia
from src.models.admin import Admin
from datetime import datetime

noticias_bp = Blueprint('noticias', __name__)

def require_admin():
    """Verifica se o usuário é administrador"""
    if 'admin_id' not in session:
        return None, (jsonify({'error': 'Autenticação necessária'}), 401)
    return Admin.query.get(session['admin_id']), None

@noticias_bp.route('/noticias', methods=['GET'])
def listar_noticias():
    """Lista notícias"""
    publicadas = request.args.get('publicadas')
    
    query = Noticia.query
    
    if publicadas is not None:
        query = query.filter_by(publicada=(publicadas.lower() == 'true'))
    
    noticias = query.order_by(Noticia.data_criacao.desc()).all()
    return jsonify([n.to_dict() for n in noticias]), 200

@noticias_bp.route('/noticias/<int:id>', methods=['GET'])
def obter_noticia(id):
    """Obtém uma notícia específica"""
    noticia = Noticia.query.get(id)
    if not noticia:
        return jsonify({'error': 'Notícia não encontrada'}), 404
    
    # Incrementar visualizações
    noticia.visualizacoes += 1
    db.session.commit()
    
    return jsonify(noticia.to_dict()), 200

@noticias_bp.route('/noticias', methods=['POST'])
def criar_noticia():
    """Cria uma nova notícia"""
    admin, error = require_admin()
    if error:
        return error
    
    data = request.get_json()
    
    if not data.get('titulo') or not data.get('conteudo'):
        return jsonify({'error': 'Título e conteúdo são obrigatórios'}), 400
    
    noticia = Noticia(
        titulo=data.get('titulo'),
        subtitulo=data.get('subtitulo'),
        conteudo=data.get('conteudo'),
        autor_id=admin.id,
        publicada=data.get('publicada', False)
    )
    
    if data.get('publicada'):
        noticia.data_publicacao = datetime.utcnow()
    
    db.session.add(noticia)
    db.session.commit()
    
    return jsonify(noticia.to_dict()), 201

@noticias_bp.route('/noticias/<int:id>', methods=['PUT'])
def atualizar_noticia(id):
    """Atualiza uma notícia"""
    admin, error = require_admin()
    if error:
        return error
    
    noticia = Noticia.query.get(id)
    if not noticia:
        return jsonify({'error': 'Notícia não encontrada'}), 404
    
    data = request.get_json()
    
    noticia.titulo = data.get('titulo', noticia.titulo)
    noticia.subtitulo = data.get('subtitulo', noticia.subtitulo)
    noticia.conteudo = data.get('conteudo', noticia.conteudo)
    
    # Se publicar
    if data.get('publicada') and not noticia.publicada:
        noticia.publicada = True
        noticia.data_publicacao = datetime.utcnow()
    elif not data.get('publicada') and noticia.publicada:
        noticia.publicada = False
        noticia.data_publicacao = None
    
    db.session.commit()
    
    return jsonify(noticia.to_dict()), 200

@noticias_bp.route('/noticias/<int:id>', methods=['DELETE'])
def deletar_noticia(id):
    """Deleta uma notícia"""
    admin, error = require_admin()
    if error:
        return error
    
    noticia = Noticia.query.get(id)
    if not noticia:
        return jsonify({'error': 'Notícia não encontrada'}), 404
    
    db.session.delete(noticia)
    db.session.commit()
    
    return jsonify({'message': 'Notícia deletada com sucesso'}), 200
