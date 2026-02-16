from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io

def gerar_pdf_membros(membros, titulo="Relatório de Membros APAC-GO"):
    """Gera PDF com lista de membros"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1B5E20'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    elements = []
    elements.append(Paragraph(titulo, title_style))
    elements.append(Paragraph("APAC-GO - Associação de Projeto e Apoio à Comunidade Goianense", styles['Normal']))
    elements.append(Paragraph(f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Estatísticas
    total = len(membros)
    aprovados = len([m for m in membros if m.aprovado])
    ativos = len([m for m in membros if m.ativo])
    
    stats = f"<b>Total:</b> {total} | <b>Aprovados:</b> {aprovados} | <b>Ativos:</b> {ativos}"
    elements.append(Paragraph(stats, styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Tabela
    if membros:
        data = [['ID', 'Nome', 'Email', 'CPF', 'Telefone', 'Cidade/UF', 'Aprovado']]
        for m in membros:
            data.append([
                str(m.id),
                m.nome[:25],
                m.email[:20],
                m.cpf if m.cpf else '-',
                m.telefone if m.telefone else '-',
                f"{m.cidade}/{m.estado}" if m.cidade and m.estado else '-',
                'Sim' if m.aprovado else 'Não'
            ])
        
        table = Table(data, colWidths=[0.5*inch, 1.3*inch, 1.2*inch, 1*inch, 1*inch, 1*inch, 0.8*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1B5E20')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')])
        ]))
        elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def gerar_pdf_membro_detalhado(membro):
    """Gera PDF com detalhes completos de um membro"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.HexColor('#1B5E20'),
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    label_style = ParagraphStyle(
        'Label',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1B5E20'),
        fontName='Helvetica-Bold'
    )
    
    elements = []
    elements.append(Paragraph("FICHA DE MEMBRO", title_style))
    elements.append(Paragraph("APAC-GO", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Dados pessoais
    elements.append(Paragraph("DADOS PESSOAIS", label_style))
    dados = [
        ('Nome:', membro.nome),
        ('Email:', membro.email),
        ('Telefone:', membro.telefone or '-'),
        ('CPF:', membro.cpf or '-'),
        ('RG:', membro.rg or '-'),
        ('Data Nascimento:', membro.data_nascimento or '-'),
        ('Profissão:', membro.profissao or '-'),
    ]
    for label, valor in dados:
        elements.append(Paragraph(f"<b>{label}</b> {valor}", styles['Normal']))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Endereço
    elements.append(Paragraph("ENDEREÇO", label_style))
    endereco = [
        ('Logradouro:', membro.endereco or '-'),
        ('Número:', membro.numero or '-'),
        ('Complemento:', membro.complemento or '-'),
        ('Bairro:', membro.bairro or '-'),
        ('Cidade:', membro.cidade or '-'),
        ('Estado:', membro.estado or '-'),
        ('CEP:', membro.cep or '-'),
    ]
    for label, valor in endereco:
        elements.append(Paragraph(f"<b>{label}</b> {valor}", styles['Normal']))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Status
    elements.append(Paragraph("STATUS", label_style))
    status = [
        ('Ativo:', 'Sim' if membro.ativo else 'Não'),
        ('Aprovado:', 'Sim' if membro.aprovado else 'Não'),
        ('Data Cadastro:', membro.data_cadastro.strftime('%d/%m/%Y %H:%M') if membro.data_cadastro else '-'),
        ('Data Aprovação:', membro.data_aprovacao.strftime('%d/%m/%Y %H:%M') if membro.data_aprovacao else '-'),
    ]
    for label, valor in status:
        elements.append(Paragraph(f"<b>{label}</b> {valor}", styles['Normal']))
    
    if membro.observacoes:
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph("OBSERVAÇÕES", label_style))
        elements.append(Paragraph(membro.observacoes, styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
