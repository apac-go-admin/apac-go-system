from flask import Blueprint, request, jsonify, session, send_file
from src.models import db
from src.models.membro import Membro
from src.models.admin import Admin
from src.utils.export_pdf import gerar_pdf_membros, gerar_pdf_membro_detalhado
from src.utils.export_xml import gerar_xml_membros, gerar_xml_membro_detalhado
from datetime import datetime

exportar_bp = Blueprint('exportar', __name__)

def require_admin():
    """Verifica se o usuário é administrador"""
    if 'admin_id' not in session:
        return None, (jsonify({'error': 'Autenticação necessária'}), 401)
    return Admin.query.get(session['admin_id']), None

@exportar_bp.route('/exportar/membros/pdf', methods=['GET'])
def exportar_membros_pdf():
    """Exporta lista de membros em PDF"""
    admin, error = require_admin()
    if error:
        return error
    
    try:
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
        
        # Gerar PDF
        pdf_buffer = gerar_pdf_membros(membros)
        
        # Preparar resposta
        data_hora = datetime.now().strftime('%d_%m_%Y_%H_%M_%S')
        filename = f'membros_apac_go_{data_hora}.pdf'
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@exportar_bp.route('/exportar/membros/xml', methods=['GET'])
def exportar_membros_xml():
    """Exporta lista de membros em XML"""
    admin, error = require_admin()
    if error:
        return error
    
    try:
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
        
        # Gerar XML
        xml_buffer = gerar_xml_membros(membros)
        
        # Preparar resposta
        data_hora = datetime.now().strftime('%d_%m_%Y_%H_%M_%S')
        filename = f'membros_apac_go_{data_hora}.xml'
        
        return send_file(
            xml_buffer,
            mimetype='application/xml',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@exportar_bp.route('/exportar/membro/<int:id>/pdf', methods=['GET'])
def exportar_membro_pdf(id):
    """Exporta detalhes de um membro em PDF"""
    admin, error = require_admin()
    if error:
        return error
    
    try:
        membro = Membro.query.get(id)
        if not membro:
            return jsonify({'error': 'Membro não encontrado'}), 404
        
        # Gerar PDF
        pdf_buffer = gerar_pdf_membro_detalhado(membro)
        
        # Preparar resposta
        filename = f'membro_{membro.nome.replace(" ", "_")}_{datetime.now().strftime("%d_%m_%Y")}.pdf'
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@exportar_bp.route('/exportar/membro/<int:id>/xml', methods=['GET'])
def exportar_membro_xml(id):
    """Exporta detalhes de um membro em XML"""
    admin, error = require_admin()
    if error:
        return error
    
    try:
        membro = Membro.query.get(id)
        if not membro:
            return jsonify({'error': 'Membro não encontrado'}), 404
        
        # Gerar XML
        xml_buffer = gerar_xml_membro_detalhado(membro)
        
        # Preparar resposta
        filename = f'membro_{membro.nome.replace(" ", "_")}_{datetime.now().strftime("%d_%m_%Y")}.xml'
        
        return send_file(
            xml_buffer,
            mimetype='application/xml',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
