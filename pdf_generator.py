from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from io import BytesIO
import os
from datetime import datetime
import html

def clean_text_for_pdf(text):
    """Clean text for PDF generation"""
    if not text:
        return ""
    # Replace various newline characters with <br/>
    text = str(text).replace('\n', '<br/>').replace('\r\n', '<br/>').replace('\r', '<br/>')
    # Escape HTML special characters
    text = html.escape(text, quote=False)
    # But keep our <br/> and <b> tags
    text = text.replace('&lt;br/&gt;', '<br/>').replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>')
    return text

def generate_pdf_invoice(invoice_data):
    """Generate PDF invoice and return BytesIO buffer"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.Color(44/255, 85/255, 48/255)  # #2c5530
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=10,
        textColor=colors.Color(44/255, 85/255, 48/255)
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=4
    )
    
    # Build content
    content = []
    
    # Add logo if exists
    logo_path = os.path.join(os.path.dirname(__file__), 'logo.png')
    if os.path.exists(logo_path):
        try:
            logo = Image(logo_path, width=2*inch, height=1*inch)
            logo.hAlign = 'CENTER'
            content.append(logo)
            content.append(Spacer(1, 20))
        except:
            pass  # If logo can't be loaded, continue without it
    
    # Title
    content.append(Paragraph("TAX INVOICE", title_style))
    content.append(Paragraph("Australian GST Compliant Invoice", styles['Normal']))
    content.append(Spacer(1, 30))
    
    # Invoice info table (From/To/Details)
    info_data = [
        ['From (Seller)', 'To (Customer)', 'Invoice Details'],
        [
            f"<b>{clean_text_for_pdf(invoice_data['company_name'])}</b><br/>{clean_text_for_pdf(invoice_data['company_address'])}<br/><b>ABN: {clean_text_for_pdf(invoice_data['abn_number'])}</b>",
            f"<b>{clean_text_for_pdf(invoice_data['customer_name'])}</b><br/>{clean_text_for_pdf(invoice_data['customer_address'])}",
            f"<b>Invoice Number:</b> {clean_text_for_pdf(invoice_data['invoice_number'])}<br/><b>Invoice Date:</b> {clean_text_for_pdf(invoice_data['invoice_date'])}<br/><b>GST Rate:</b> {invoice_data['gst_rate']:.0f}%"
        ]
    ]
    
    info_table = Table(info_data, colWidths=[2.5*inch, 2.5*inch, 2*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(44/255, 85/255, 48/255)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    content.append(info_table)
    content.append(Spacer(1, 30))
    
    # Products table
    product_data = [['Description', 'Quantity', 'Unit Price (A$)', 'Amount (A$)']]
    
    for product in invoice_data['products']:
        description = clean_text_for_pdf(product['description'])
        if product.get('imei_serial'):
            description += f"<br/><i>IMEI/S.N.: {clean_text_for_pdf(product['imei_serial'])}</i>"
        
        product_data.append([
            description,
            f"{product['quantity']:.2f}",
            f"{product['unit_price']:.2f}",
            f"{product['line_total']:.2f}"
        ])
    
    product_table = Table(product_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
    product_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(44/255, 85/255, 48/255)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    content.append(product_table)
    content.append(Spacer(1, 20))
    
    # Totals table
    totals_data = [
        ['Subtotal (excluding GST):', f"A${invoice_data['subtotal']:.2f}"],
        [f"GST ({invoice_data['gst_rate']:.0f}%):", f"A${invoice_data['gst_amount']:.2f}"],
        ['<b>Total (including GST):</b>', f"<b>A${invoice_data['total_amount']:.2f}</b>"]
    ]
    
    # Format payment method
    payment_display = clean_text_for_pdf(invoice_data['payment_method'])
    if (invoice_data['payment_method'] in ['Credit Card', 'Debit Card'] and 
        invoice_data.get('card_type') and 
        invoice_data.get('card_last4')):
        payment_display += f" ({clean_text_for_pdf(invoice_data['card_type'])} •••• {clean_text_for_pdf(invoice_data['card_last4'])})"
    
    totals_data.append(['<b>Payment Method:</b>', f"<b>{payment_display}</b>"])
    
    totals_table = Table(totals_data, colWidths=[4*inch, 3*inch])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, -2), (-1, -2), 2, colors.Color(44/255, 85/255, 48/255)),
        ('LINEBELOW', (0, -1), (-1, -1), 1, colors.grey),
        ('TEXTCOLOR', (0, -2), (-1, -1), colors.Color(44/255, 85/255, 48/255)),
    ]))
    
    content.append(totals_table)
    content.append(Spacer(1, 30))
    
    # GST Notice
    gst_notice = Paragraph(
        f"<b>GST Notice:</b> This is a tax invoice for GST purposes. "
        f"The ABN of the supplier is {invoice_data['abn_number']}. "
        f"GST included in the total amount is A${invoice_data['gst_amount']:.2f}.",
        ParagraphStyle(
            'GST_Notice',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.Color(25/255, 118/255, 210/255),  # Blue color
            borderWidth=1,
            borderColor=colors.Color(33/255, 150/255, 243/255),
            borderPadding=10,
            backColor=colors.Color(232/255, 244/255, 253/255)
        )
    )
    content.append(gst_notice)
    
    # Build PDF
    doc.build(content)
    buffer.seek(0)
    return buffer