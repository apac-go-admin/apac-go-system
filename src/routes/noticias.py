from flask import Blueprint, request, jsonify, session
from src.models import db
from src.models.noticia import Noticia
from src.models.admin import Admin
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from PIL import Image
import io

noticias_bp = Blueprint('noticias', __name__)

# Configurações de upload
UPLOAD_FOLDER = 'src/static/uploads/noticias'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file):
    """Salva a imagem otimizada no servidor"""
    if file and allowed_file(file.filename):
        if len(file.read()) > MAX_FILE_SIZE:
            file.seek(0)
            return None
        
        file.seek(0)
        filename = secure_filename(file.filename)
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        # Otimizar imagem
        try:
            img = Image.open(file)
            img.thumbnail((800, 600))
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            img.save(filepath, 'JPEG', quality=85)
            return f'/static/uploads/noticias/{filename}'
        except:
            return None
    return None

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
    """Cria uma nova notícia com imagem"""
    admin, error = require_admin()
    if error:
        return error
    
    # Verificar se é form-data (com arquivo) ou JSON
    if 'titulo' in request.form:
        # Form-data com arquivo
        titulo = request.form.get('titulo')
        subtitulo = request.form.get('subtitulo')
        conteudo = request.form.get('conteudo')
        publicada = request.form.get('publicada', 'false').lower() == 'true'
        imagem_path = None
        
        if 'imagem' in request.files:
            file = request.files['imagem']
            imagem_path = save_image(file)
    else:
        # JSON
        data = request.get_json()
        titulo = data.get('titulo')
        subtitulo = data.get('subtitulo')
        conteudo = data.get('conteudo')
        publicada = data.get('publicada', False)
        imagem_path = data.get('imagem')
    
    if not titulo or not conteudo:
        return jsonify({'error': 'Título e conteúdo são obrigatórios'}), 400
    
    noticia = Noticia(
        titulo=titulo,
        subtitulo=subtitulo,
        conteudo=conteudo,
        autor_id=admin.id,
        publicada=publicada,
        imagem=imagem_path
    )
    
    if publicada:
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
    
    if 'titulo' in request.form:
        noticia.titulo = request.form.get('titulo', noticia.titulo)
        noticia.subtitulo = request.form.get('subtitulo', noticia.subtitulo)
        noticia.conteudo = request.form.get('conteudo', noticia.conteudo)
        publicada = request.form.get('publicada', 'false').lower() == 'true'
        
        if 'imagem' in request.files:
            file = request.files['imagem']
            imagem_path = save_image(file)
            if imagem_path:
                noticia.imagem = imagem_path
    else:
        data = request.get_json()
        noticia.titulo = data.get('titulo', noticia.titulo)
        noticia.subtitulo = data.get('subtitulo', noticia.subtitulo)
        noticia.conteudo = data.get('conteudo', noticia.conteudo)
        publicada = data.get('publicada', noticia.publicada)
        
        if 'imagem' in data:
            noticia.imagem = data.get('imagem')
    
    if publicada and not noticia.publicada:
        noticia.publicada = True
        noticia.data_publicacao = datetime.utcnow()
    elif not publicada and noticia.publicada:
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
