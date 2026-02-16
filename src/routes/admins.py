from flask import Blueprint, request, jsonify, session
from src.models import db
from src.models.admin import Admin

admins_bp = Blueprint('admins', __name__)

def require_super_admin():
    """Verifica se o usuário é super administrador"""
    if 'admin_id' not in session:
        return None, (jsonify({'error': 'Autenticação necessária'}), 401)
    
    admin = Admin.query.get(session['admin_id'])
    if not admin or not admin.is_super_admin:
        return None, (jsonify({'error': 'Apenas super administradores podem acessar'}), 403)
    
    return admin, None

@admins_bp.route('/admins', methods=['GET'])
def listar_admins():
    """Lista todos os administradores"""
    admin, error = require_super_admin()
    if error:
        return error
    
    admins = Admin.query.order_by(Admin.nome).all()
    return jsonify([a.to_dict() for a in admins]), 200

@admins_bp.route('/admins/<int:id>', methods=['GET'])
def obter_admin(id):
    """Obtém detalhes de um administrador"""
    admin, error = require_super_admin()
    if error:
        return error
    
    admin_obj = Admin.query.get(id)
    if not admin_obj:
        return jsonify({'error': 'Administrador não encontrado'}), 404
    
    return jsonify(admin_obj.to_dict()), 200

@admins_bp.route('/admins', methods=['POST'])
def criar_admin():
    """Cria um novo administrador"""
    admin, error = require_super_admin()
    if error:
        return error
    
    data = request.get_json()
    
    if not data.get('nome') or not data.get('email') or not data.get('senha'):
        return jsonify({'error': 'Nome, email e senha são obrigatórios'}), 400
    
    # Validar email único
    if Admin.query.filter_by(email=data.get('email')).first():
        return jsonify({'error': 'Email já cadastrado'}), 400
    
    novo_admin = Admin(
        nome=data.get('nome'),
        email=data.get('email'),
        is_super_admin=data.get('is_super_admin', False),
        ativo=data.get('ativo', True)
    )
    novo_admin.set_password(data.get('senha'))
    
    db.session.add(novo_admin)
    db.session.commit()
    
    return jsonify(novo_admin.to_dict()), 201

@admins_bp.route('/admins/<int:id>', methods=['PUT'])
def atualizar_admin(id):
    """Atualiza um administrador"""
    admin, error = require_super_admin()
    if error:
        return error
    
    admin_obj = Admin.query.get(id)
    if not admin_obj:
        return jsonify({'error': 'Administrador não encontrado'}), 404
    
    data = request.get_json()
    
    # Validar email único
    if data.get('email') and data.get('email') != admin_obj.email:
        if Admin.query.filter_by(email=data.get('email')).first():
            return jsonify({'error': 'Email já cadastrado'}), 400
    
    admin_obj.nome = data.get('nome', admin_obj.nome)
    admin_obj.email = data.get('email', admin_obj.email)
    admin_obj.is_super_admin = data.get('is_super_admin', admin_obj.is_super_admin)
    admin_obj.ativo = data.get('ativo', admin_obj.ativo)
    
    if data.get('senha'):
        admin_obj.set_password(data.get('senha'))
    
    db.session.commit()
    
    return jsonify(admin_obj.to_dict()), 200

@admins_bp.route('/admins/<int:id>', methods=['DELETE'])
def deletar_admin(id):
    """Deleta um administrador"""
    admin, error = require_super_admin()
    if error:
        return error
    
    # Não permitir deletar a si mesmo
    if id == admin.id:
        return jsonify({'error': 'Você não pode deletar a si mesmo'}), 400
    
    admin_obj = Admin.query.get(id)
    if not admin_obj:
        return jsonify({'error': 'Administrador não encontrado'}), 404
    
    db.session.delete(admin_obj)
    db.session.commit()
    
    return jsonify({'message': 'Administrador deletado com sucesso'}), 200

@admins_bp.route('/admins/stats', methods=['GET'])
def stats_admins():
    """Retorna estatísticas de administradores"""
    admin, error = require_super_admin()
    if error:
        return error
    
    total = Admin.query.count()
    super_admins = Admin.query.filter_by(is_super_admin=True).count()
    ativos = Admin.query.filter_by(ativo=True).count()
    
    return jsonify({
        'total': total,
        'super_admins': super_admins,
        'ativos': ativos
    }), 200
