from flask import Blueprint, request, jsonify, session
from src.models import db
from src.models.admin import Admin
from src.models.membro import Membro
from src.models.password_reset import PasswordResetToken
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login de administrador"""
    data = request.get_json()
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email e senha são obrigatórios'}), 400
    
    admin = Admin.query.filter_by(email=data.get('email')).first()
    
    if not admin or not admin.check_password(data.get('password')):
        return jsonify({'error': 'Email ou senha inválidos'}), 401
    
    if not admin.ativo:
        return jsonify({'error': 'Administrador inativo'}), 403
    
    # Atualizar último acesso
    admin.ultimo_acesso = datetime.utcnow()
    db.session.commit()
    
    # Armazenar na sessão
    session['admin_id'] = admin.id
    session.permanent = True
    
    return jsonify({
        'message': 'Login realizado com sucesso',
        'admin': admin.to_dict()
    }), 200

@auth_bp.route('/login-membro', methods=['POST'])
def login_membro():
    """Login de membro"""
    data = request.get_json()
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email e senha são obrigatórios'}), 400
    
    membro = Membro.query.filter_by(email=data.get('email')).first()
    
    if not membro or not membro.check_password(data.get('password')):
        return jsonify({'error': 'Email ou senha inválidos'}), 401
    
    if not membro.aprovado:
        return jsonify({'error': 'Cadastro ainda não foi aprovado'}), 403
    
    if not membro.ativo:
        return jsonify({'error': 'Membro inativo'}), 403
    
    # Armazenar na sessão
    session['membro_id'] = membro.id
    session.permanent = True
    
    return jsonify({
        'message': 'Login realizado com sucesso',
        'membro': membro.to_dict()
    }), 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout"""
    session.clear()
    return jsonify({'message': 'Logout realizado com sucesso'}), 200

@auth_bp.route('/check-auth', methods=['GET'])
def check_auth():
    """Verifica autenticação atual"""
    if 'admin_id' in session:
        admin = Admin.query.get(session['admin_id'])
        if admin:
            return jsonify({
                'authenticated': True,
                'tipo': 'admin',
                'admin': admin.to_dict()
            }), 200
    
    if 'membro_id' in session:
        membro = Membro.query.get(session['membro_id'])
        if membro:
            return jsonify({
                'authenticated': True,
                'tipo': 'membro',
                'membro': membro.to_dict()
            }), 200
    
    return jsonify({
        'authenticated': False
    }), 200

@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """Altera senha do administrador logado"""
    if 'admin_id' not in session:
        return jsonify({'error': 'Autenticação necessária'}), 401
    
    data = request.get_json()
    admin = Admin.query.get(session['admin_id'])
    
    if not admin:
        return jsonify({'error': 'Administrador não encontrado'}), 404
    
    if not admin.check_password(data.get('senha_atual')):
        return jsonify({'error': 'Senha atual inválida'}), 401
    
    if not data.get('nova_senha'):
        return jsonify({'error': 'Nova senha é obrigatória'}), 400
    
    admin.set_password(data.get('nova_senha'))
    db.session.commit()
    
    return jsonify({'message': 'Senha alterada com sucesso'}), 200

@auth_bp.route('/request-password-reset', methods=['POST'])
def request_password_reset():
    """Solicita recuperação de senha"""
    data = request.get_json()
    email = data.get('email')
    tipo = data.get('tipo', 'admin')  # 'admin' ou 'membro'
    
    if not email:
        return jsonify({'error': 'Email é obrigatório'}), 400
    
    if tipo == 'admin':
        user = Admin.query.filter_by(email=email).first()
    else:
        user = Membro.query.filter_by(email=email).first()
    
    if not user:
        # Não revelar se o email existe ou não (segurança)
        return jsonify({'message': 'Se o email estiver registrado, você receberá um link de recuperação'}), 200
    
    # Criar token de recuperação
    token = PasswordResetToken.gerar_token()
    reset_token = PasswordResetToken(
        email=email,
        token=token,
        tipo=tipo
    )
    db.session.add(reset_token)
    db.session.commit()
    
    # TODO: Enviar email com link de recuperação
    # Por enquanto, retornar o token para teste
    return jsonify({
        'message': 'Link de recuperação enviado',
        'token': token  # Remover em produção
    }), 200

@auth_bp.route('/reset-password/<token>', methods=['POST'])
def reset_password(token):
    """Reseta a senha usando o token"""
    data = request.get_json()
    nova_senha = data.get('nova_senha')
    
    if not nova_senha:
        return jsonify({'error': 'Nova senha é obrigatória'}), 400
    
    reset_token = PasswordResetToken.query.filter_by(token=token).first()
    
    if not reset_token or not reset_token.is_valido():
        return jsonify({'error': 'Token inválido ou expirado'}), 400
    
    if reset_token.tipo == 'admin':
        user = Admin.query.filter_by(email=reset_token.email).first()
    else:
        user = Membro.query.filter_by(email=reset_token.email).first()
    
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404
    
    user.set_password(nova_senha)
    reset_token.marcar_como_utilizado()
    db.session.commit()
    
    return jsonify({'message': 'Senha alterada com sucesso'}), 200

@auth_bp.route('/verify-reset-token/<token>', methods=['GET'])
def verify_reset_token(token):
    """Verifica se um token de recuperação é válido"""
    reset_token = PasswordResetToken.query.filter_by(token=token).first()
    
    if not reset_token or not reset_token.is_valido():
        return jsonify({'valid': False}), 200
    
    return jsonify({
        'valid': True,
        'email': reset_token.email,
        'tipo': reset_token.tipo
    }), 200
