import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
import io

def gerar_xml_membros(membros, titulo="Relatório de Membros APAC-GO"):
    """Gera XML com lista de membros"""
    root = ET.Element('relatorio')
    root.set('titulo', titulo)
    root.set('organizacao', 'APAC-GO')
    root.set('data_geracao', datetime.now().isoformat())
    
    # Metadados
    metadata = ET.SubElement(root, 'metadata')
    ET.SubElement(metadata, 'total_membros').text = str(len(membros))
    ET.SubElement(metadata, 'membros_aprovados').text = str(len([m for m in membros if m.aprovado]))
    ET.SubElement(metadata, 'membros_pendentes').text = str(len([m for m in membros if not m.aprovado]))
    ET.SubElement(metadata, 'membros_ativos').text = str(len([m for m in membros if m.ativo]))
    
    # Membros
    membros_elem = ET.SubElement(root, 'membros')
    for membro in membros:
        membro_elem = ET.SubElement(membros_elem, 'membro')
        membro_elem.set('id', str(membro.id))
        
        # Dados pessoais
        dados = ET.SubElement(membro_elem, 'dados_pessoais')
        ET.SubElement(dados, 'nome').text = membro.nome or ''
        ET.SubElement(dados, 'email').text = membro.email or ''
        ET.SubElement(dados, 'telefone').text = membro.telefone or ''
        ET.SubElement(dados, 'cpf').text = membro.cpf or ''
        ET.SubElement(dados, 'rg').text = membro.rg or ''
        ET.SubElement(dados, 'data_nascimento').text = membro.data_nascimento or ''
        ET.SubElement(dados, 'profissao').text = membro.profissao or ''
        
        # Endereço
        endereco = ET.SubElement(membro_elem, 'endereco')
        ET.SubElement(endereco, 'logradouro').text = membro.endereco or ''
        ET.SubElement(endereco, 'numero').text = membro.numero or ''
        ET.SubElement(endereco, 'complemento').text = membro.complemento or ''
        ET.SubElement(endereco, 'bairro').text = membro.bairro or ''
        ET.SubElement(endereco, 'cidade').text = membro.cidade or ''
        ET.SubElement(endereco, 'estado').text = membro.estado or ''
        ET.SubElement(endereco, 'cep').text = membro.cep or ''
        
        # Status
        status = ET.SubElement(membro_elem, 'status')
        ET.SubElement(status, 'ativo').text = 'true' if membro.ativo else 'false'
        ET.SubElement(status, 'aprovado').text = 'true' if membro.aprovado else 'false'
        ET.SubElement(status, 'data_cadastro').text = membro.data_cadastro.isoformat() if membro.data_cadastro else ''
        ET.SubElement(status, 'data_aprovacao').text = membro.data_aprovacao.isoformat() if membro.data_aprovacao else ''
        
        if membro.observacoes:
            ET.SubElement(membro_elem, 'observacoes').text = membro.observacoes
    
    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    buffer = io.BytesIO(xml_str.encode('utf-8'))
    buffer.seek(0)
    return buffer


def gerar_xml_membro_detalhado(membro):
    """Gera XML com detalhes de um membro"""
    root = ET.Element('membro')
    root.set('id', str(membro.id))
    root.set('data_exportacao', datetime.now().isoformat())
    
    # Dados pessoais
    dados = ET.SubElement(root, 'dados_pessoais')
    ET.SubElement(dados, 'nome').text = membro.nome or ''
    ET.SubElement(dados, 'email').text = membro.email or ''
    ET.SubElement(dados, 'telefone').text = membro.telefone or ''
    ET.SubElement(dados, 'cpf').text = membro.cpf or ''
    ET.SubElement(dados, 'rg').text = membro.rg or ''
    ET.SubElement(dados, 'data_nascimento').text = membro.data_nascimento or ''
    ET.SubElement(dados, 'profissao').text = membro.profissao or ''
    
    # Endereço
    endereco = ET.SubElement(root, 'endereco')
    ET.SubElement(endereco, 'logradouro').text = membro.endereco or ''
    ET.SubElement(endereco, 'numero').text = membro.numero or ''
    ET.SubElement(endereco, 'complemento').text = membro.complemento or ''
    ET.SubElement(endereco, 'bairro').text = membro.bairro or ''
    ET.SubElement(endereco, 'cidade').text = membro.cidade or ''
    ET.SubElement(endereco, 'estado').text = membro.estado or ''
    ET.SubElement(endereco, 'cep').text = membro.cep or ''
    
    # Status
    status = ET.SubElement(root, 'status')
    ET.SubElement(status, 'ativo').text = 'true' if membro.ativo else 'false'
    ET.SubElement(status, 'aprovado').text = 'true' if membro.aprovado else 'false'
    ET.SubElement(status, 'data_cadastro').text = membro.data_cadastro.isoformat() if membro.data_cadastro else ''
    ET.SubElement(status, 'data_aprovacao').text = membro.data_aprovacao.isoformat() if membro.data_aprovacao else ''
    
    if membro.observacoes:
        ET.SubElement(root, 'observacoes').text = membro.observacoes
    
    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    buffer = io.BytesIO(xml_str.encode('utf-8'))
    buffer.seek(0)
    return buffer
