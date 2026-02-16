from flask import Blueprint, request, jsonify, session
from src.models import db
from src.models.membro import Membro
from src.models.admin import Admin
from datetime import datetime
import secrets
import string

membros_bp = Blueprint('membros', __name__)

def require_admin():
    """Verifica se o usuário é administrador"""
    if 'admin_id' not in session:
        return None, (jsonify({'error': 'Autenticação necessária'}), 401)
    return Admin.query.get(session['admin_id']), None

@membros_bp.route('/membros', methods=['GET'])
def listar_membros():
    """Lista todos os membros"""
    admin, error = require_admin()
    if error:
        return error
    
    # Filtros
    ativo = request.args.get('ativo')
    aprovado = request.args.get('aprovado')
    busca = request.args.get('busca')
    
    query = Membro.query
    
    if ativo is not None:
        query = query.filter_by(ativo=(ativo.lower() == 'true'))
    
    if aprovado is not None:
        query = query.filter_by(aprovado=(aprovado.lower() == 'true'))
    
    if busca:
        query = query.filter(
            (Membro.nome.ilike(f'%{busca}%')) |
            (Membro.email.ilike(f'%{busca}%')) |
            (Membro.cpf.ilike(f'%{busca}%'))
        )
    
    membros = query.order_by(Membro.nome).all()
    return jsonify([m.to_dict() for m in membros]), 200

@membros_bp.route('/membros/<int:id>', methods=['GET'])
def obter_membro(id):
    """Obtém detalhes de um membro"""
    admin, error = require_admin()
    if error:
        return error
    
    membro = Membro.query.get(id)
    if not membro:
        return jsonify({'error': 'Membro não encontrado'}), 404
    
    return jsonify(membro.to_dict()), 200

@membros_bp.route('/membros', methods=['POST'])
def criar_membro():
    """Cria um novo membro (por admin)"""
    admin, error = require_admin()
    if error:
        return error
    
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
        ativo=data.get('ativo', True),
        aprovado=data.get('aprovado', False),
        observacoes=data.get('observacoes')
    )
    
    db.session.add(membro)
    db.session.commit()
    
    return jsonify(membro.to_dict()), 201

@membros_bp.route('/membros/<int:id>', methods=['PUT'])
def atualizar_membro(id):
    """Atualiza um membro"""
    admin, error = require_admin()
    if error:
        return error
    
    membro = Membro.query.get(id)
    if not membro:
        return jsonify({'error': 'Membro não encontrado'}), 404
    
    data = request.get_json()
    
    # Validar email único
    if data.get('email') and data.get('email') != membro.email:
        if Membro.query.filter_by(email=data.get('email')).first():
            return jsonify({'error': 'Email já cadastrado'}), 400
    
    # Validar CPF único
    if data.get('cpf') and data.get('cpf') != membro.cpf:
        if Membro.query.filter_by(cpf=data.get('cpf')).first():
            return jsonify({'error': 'CPF já cadastrado'}), 400
    
    # Atualizar campos
    membro.nome = data.get('nome', membro.nome)
    membro.email = data.get('email', membro.email)
    membro.telefone = data.get('telefone', membro.telefone)
    membro.cpf = data.get('cpf', membro.cpf)
    membro.rg = data.get('rg', membro.rg)
    membro.data_nascimento = data.get('data_nascimento', membro.data_nascimento)
    membro.profissao = data.get('profissao', membro.profissao)
    membro.endereco = data.get('endereco', membro.endereco)
    membro.numero = data.get('numero', membro.numero)
    membro.complemento = data.get('complemento', membro.complemento)
    membro.bairro = data.get('bairro', membro.bairro)
    membro.cidade = data.get('cidade', membro.cidade)
    membro.estado = data.get('estado', membro.estado)
    membro.cep = data.get('cep', membro.cep)
    membro.ativo = data.get('ativo', membro.ativo)
    membro.observacoes = data.get('observacoes', membro.observacoes)
    
    db.session.commit()
    
    return jsonify(membro.to_dict()), 200

@membros_bp.route('/membros/<int:id>', methods=['DELETE'])
def deletar_membro(id):
    """Deleta um membro"""
    admin, error = require_admin()
    if error:
        return error
    
    membro = Membro.query.get(id)
    if not membro:
        return jsonify({'error': 'Membro não encontrado'}), 404
    
    db.session.delete(membro)
    db.session.commit()
    
    return jsonify({'message': 'Membro deletado com sucesso'}), 200

@membros_bp.route('/membros/pendentes', methods=['GET'])
def listar_pendentes():
    """Lista membros pendentes de aprovação"""
    admin, error = require_admin()
    if error:
        return error
    
    if not admin.is_super_admin:
        return jsonify({'error': 'Apenas super administradores podem acessar'}), 403
    
    membros = Membro.query.filter_by(aprovado=False).order_by(Membro.data_cadastro.desc()).all()
    return jsonify([m.to_dict() for m in membros]), 200

@membros_bp.route('/membros/<int:id>/aprovar', methods=['POST'])
def aprovar_membro(id):
    """Aprova um membro pendente"""
    admin, error = require_admin()
    if error:
        return error
    
    if not admin.is_super_admin:
        return jsonify({'error': 'Apenas super administradores podem aprovar'}), 403
    
    membro = Membro.query.get(id)
    if not membro:
        return jsonify({'error': 'Membro não encontrado'}), 404
    
    if membro.aprovado:
        return jsonify({'error': 'Membro já está aprovado'}), 400
    
    # Gerar senha temporária
    caracteres = string.ascii_letters + string.digits
    senha_temporaria = ''.join(secrets.choice(caracteres) for _ in range(10))
    
    membro.aprovado = True
    membro.ativo = True
    membro.data_aprovacao = datetime.utcnow()
    membro.aprovado_por = admin.id
    membro.set_password(senha_temporaria)
    
    db.session.commit()
    
    # TODO: Enviar email com credenciais
    
    return jsonify({
        'message': 'Membro aprovado com sucesso',
        'membro': membro.to_dict(),
        'senha_temporaria': senha_temporaria  # Remover em produção
    }), 200

@membros_bp.route('/membros/<int:id>/rejeitar', methods=['POST'])
def rejeitar_membro(id):
    """Rejeita um membro pendente"""
    admin, error = require_admin()
    if error:
        return error
    
    if not admin.is_super_admin:
        return jsonify({'error': 'Apenas super administradores podem rejeitar'}), 403
    
    membro = Membro.query.get(id)
    if not membro:
        return jsonify({'error': 'Membro não encontrado'}), 404
    
    if membro.aprovado:
        return jsonify({'error': 'Não é possível rejeitar membro já aprovado'}), 400
    
    db.session.delete(membro)
    db.session.commit()
    
    return jsonify({'message': 'Cadastro rejeitado e removido'}), 200

@membros_bp.route('/membros/stats', methods=['GET'])
def stats_membros():
    """Retorna estatísticas de membros"""
    admin, error = require_admin()
    if error:
        return error
    
    total = Membro.query.count()
    ativos = Membro.query.filter_by(ativo=True).count()
    inativos = Membro.query.filter_by(ativo=False).count()
    aprovados = Membro.query.filter_by(aprovado=True).count()
    pendentes = Membro.query.filter_by(aprovado=False).count()
    
    return jsonify({
        'total': total,
        'ativos': ativos,
        'inativos': inativos,
        'aprovados': aprovados,
        'pendentes': pendentes
    }), 200
