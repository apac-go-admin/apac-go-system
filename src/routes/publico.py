from flask import Blueprint, request, jsonify
from src.models import db
from src.models.membro import Membro
from src.models.password_reset import PasswordResetToken

publico_bp = Blueprint('publico', __name__)

@publico_bp.route('/api/public/cadastro', methods=['POST'])
def cadastro_publico():
    """Cadastro público de novo membro"""
    data = request.get_json()
    
    if not data.get('nome') or not data.get('email'):
        return jsonify({'error': 'Nome e email são obrigatórios'}), 400
    
    # Validar email único
    if Membro.query.filter_by(email=data.get('email')).first():
        return jsonify({'error': 'Email já cadastrado'}), 400
    
    # Validar CPF único
    if data.get('cpf') and Membro.query.filter_by(cpf=data.get('cpf')).first():
        return jsonify({'error': 'CPF já cadastrado'}), 400
    
    membro = Membro(
        nome=data.get('nome'),
        email=data.get('email'),
        telefone=data.get('telefone'),
        cpf=data.get('cpf'),
        rg=data.get('rg'),
        data_nascimento=data.get('data_nascimento'),
        profissao=data.get('profissao'),
        endereco=data.get('endereco'),
        numero=data.get('numero'),
        complemento=data.get('complemento'),
        bairro=data.get('bairro'),
        cidade=data.get('cidade'),
        estado=data.get('estado'),
        cep=data.get('cep'),
        ativo=True,
        aprovado=False  # Pendente de aprovação
    )
    
    db.session.add(membro)
    db.session.commit()
    
    # TODO: Enviar email de confirmação
    
    return jsonify({
        'message': 'Cadastro realizado com sucesso. Aguarde aprovação do administrador.',
        'membro_id': membro.id
    }), 201

@publico_bp.route('/api/public/noticias', methods=['GET'])
def listar_noticias_publicas():
    """Lista notícias publicadas (público)"""
    from src.models.noticia import Noticia
    
    noticias = Noticia.query.filter_by(publicada=True).order_by(Noticia.data_publicacao.desc()).all()
    return jsonify([n.to_dict() for n in noticias]), 200

@publico_bp.route('/api/public/noticias/<int:id>', methods=['GET'])
def obter_noticia_publica(id):
    """Obtém uma notícia publicada (público)"""
    from src.models.noticia import Noticia
    
    noticia = Noticia.query.get(id)
    if not noticia or not noticia.publicada:
        return jsonify({'error': 'Notícia não encontrada'}), 404
    
    # Incrementar visualizações
    noticia.visualizacoes += 1
    db.session.commit()
    
    return jsonify(noticia.to_dict()), 200
