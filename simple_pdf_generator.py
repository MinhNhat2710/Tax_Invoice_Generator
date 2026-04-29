from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
import os
from PIL import Image as PILImage

def generate_simple_pdf_invoice(invoice_data):
    """Generate a simpler PDF invoice to avoid complex errors"""
    buffer = BytesIO()
    
    # Create PDF
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Set up margins
    margin = 50
    y_position = height - margin
    
    try:
        # Add logo if exists - improved version with proper image handling
        logo_path = None
        
        # Check for uploaded logo first
        if invoice_data.get('logo_filename'):
            logo_path = os.path.join('uploads', invoice_data['logo_filename'])
        # Fallback to default logo.png
        elif os.path.exists('logo.png'):
            logo_path = 'logo.png'
        
        if logo_path and os.path.exists(logo_path):
            try:
                # Get image dimensions to maintain aspect ratio
                with PILImage.open(logo_path) as img:
                    img_width, img_height = img.size
                    
                    # Ensure RGB mode for proper display (avoid black image)
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                        # Save temporary RGB version
                        temp_logo = logo_path.replace('.png', '_temp.png').replace('.jpg', '_temp.jpg').replace('.jpeg', '_temp.jpeg')
                        img.save(temp_logo)
                        logo_path = temp_logo
                    
                    # Target height between 60-80px
                    target_height = 70
                    # Calculate width maintaining aspect ratio
                    aspect_ratio = img_width / img_height
                    target_width = target_height * aspect_ratio
                    
                    # Center the logo horizontally
                    logo_x = (width - target_width) / 2
                    logo_y = y_position - target_height
                    
                    # Draw logo with proper sizing
                    p.drawImage(logo_path, logo_x, logo_y, 
                              width=target_width, height=target_height, mask='auto')
                    
                    # Update y_position to be below logo with proper spacing
                    y_position = logo_y - 20
                    
                    print(f"Logo loaded successfully: {logo_path}")
                    
            except Exception as logo_error:
                print(f"Error loading logo {logo_path}: {logo_error}")
                # Continue without logo, no error thrown
                pass
    except Exception as e:
        print(f"Logo processing error: {e}")
        # Continue without logo
        pass
    
    # Title - Black & White
    p.setFont("Helvetica-Bold", 24)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawCentredString(width/2, y_position, "TAX INVOICE")
    y_position -= 30
    
    p.setFont("Helvetica", 12)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawCentredString(width/2, y_position, "Australian GST Compliant Invoice")
    y_position -= 50
    
    # Company info - Black & White
    p.setFont("Helvetica-Bold", 12)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, "From (Seller):")
    y_position -= 20
    
    p.setFont("Helvetica", 10)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, invoice_data['company_name'])
    y_position -= 15
    
    # Handle address with line breaks
    address_lines = invoice_data['company_address'].replace('\n', '||').replace('\r\n', '||').split('||')
    for line in address_lines:
        if line.strip():
            p.drawString(margin, y_position, line.strip())
            y_position -= 15
    
    p.drawString(margin, y_position, f"ABN: {invoice_data['abn_number']}")
    y_position -= 30
    
    # Customer info - Black & White
    p.setFont("Helvetica-Bold", 12)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, "To (Customer):")
    y_position -= 20
    
    p.setFont("Helvetica", 10)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, invoice_data['customer_name'])
    y_position -= 15
    
    customer_address_lines = invoice_data['customer_address'].replace('\n', '||').replace('\r\n', '||').split('||')
    for line in customer_address_lines:
        if line.strip():
            p.drawString(margin, y_position, line.strip())
            y_position -= 15
    
    y_position -= 20
    
    # Invoice details - Black & White
    p.setFont("Helvetica-Bold", 12)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, f"Invoice Number: {invoice_data['invoice_number']}")
    p.drawString(margin + 200, y_position, f"Invoice Date: {invoice_data['invoice_date']}")
    y_position -= 30
    
    # Products table - Black & White style
    p.setFont("Helvetica-Bold", 10)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin, y_position, "Description")
    p.drawString(margin + 250, y_position, "Qty")
    p.drawString(margin + 300, y_position, "Unit Price (inc GST)")
    p.drawString(margin + 400, y_position, "Amount (inc GST)")
    y_position -= 20

    # Draw thin black line
    p.setStrokeColorRGB(0, 0, 0)  # Black line
    p.setLineWidth(0.5)  # Thin line
    p.line(margin, y_position, width - margin, y_position)
    y_position -= 10

    p.setFont("Helvetica", 9)
    for product in invoice_data['products']:
        p.drawString(margin, y_position, product['description'][:40])  # Truncate if too long
        if product.get('imei_serial'):
            y_position -= 12
            p.setFont("Helvetica-Oblique", 8)
            p.drawString(margin + 10, y_position, f"IMEI/S.N.: {product['imei_serial']}")
            p.setFont("Helvetica", 9)
        
        # Calculate GST-inclusive prices for Australian display
        unit_price_inc_gst = product['unit_price'] * (1 + invoice_data['gst_rate'] / 100)
        line_total_inc_gst = product['line_total'] * (1 + invoice_data['gst_rate'] / 100)
        
        p.drawRightString(margin + 280, y_position, f"{product['quantity']:.2f}")
        p.drawRightString(margin + 380, y_position, f"A${unit_price_inc_gst:.2f}")
        p.drawRightString(margin + 450, y_position, f"A${line_total_inc_gst:.2f}")
        y_position -= 20

    # Draw bottom line for table
    y_position -= 10
    p.setLineWidth(0.5)  # Thin line
    p.line(margin, y_position, width - margin, y_position)
    y_position -= 25

    # Total (Australian format - Clear black & white)
    p.setFont("Helvetica-Bold", 14)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawRightString(margin + 350, y_position, "Total:")
    p.drawRightString(margin + 450, y_position, f"A${invoice_data['total_amount']:.2f}")
    y_position -= 18
    
    # GST included note (smaller gray text)
    p.setFont("Helvetica", 9)
    p.setFillColorRGB(0.4, 0.4, 0.4)  # Dark gray for note
    p.drawRightString(margin + 450, y_position, f"(Includes GST of A${invoice_data['gst_amount']:.2f})")
    p.setFillColorRGB(0, 0, 0)  # Reset to black
    y_position -= 35
    
    # Payment method - Black & White
    payment_display = invoice_data['payment_method']
    if (invoice_data['payment_method'] in ['Credit Card', 'Debit Card'] and 
        invoice_data.get('card_type') and 
        invoice_data.get('card_last4')):
        payment_display += f" ({invoice_data['card_type']} •••• {invoice_data['card_last4']})"
    
    p.setFont("Helvetica-Bold", 10)
    p.setFillColorRGB(0, 0, 0)  # Black text
    p.drawString(margin + 150, y_position, "Payment Method:")
    p.setFont("Helvetica", 10)
    p.drawString(margin + 270, y_position, payment_display)
    y_position -= 40
    
    # GST Notice - Black & White
    p.setFont("Helvetica", 8)
    p.setFillColorRGB(0, 0, 0)  # Black text
    notice_text = (f"GST Notice: This is a tax invoice for GST purposes. "
                  f"The ABN of the supplier is {invoice_data['abn_number']}. "
                  f"GST included in the total amount is A${invoice_data['gst_amount']:.2f}.")
    
    # Word wrap for notice
    lines = []
    words = notice_text.split()
    current_line = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        if p.stringWidth(test_line, "Helvetica", 8) < (width - 2 * margin):
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    for line in lines:
        p.drawString(margin, y_position, line)
        y_position -= 12
    
    # Thank you footer - Centered
    y_position -= 20
    p.setFont("Helvetica-Oblique", 10)
    p.setFillColorRGB(0.3, 0.3, 0.3)  # Light gray for thank you
    p.drawCentredString(width/2, y_position, "Thank you for your purchase.")
    
    # Save PDF
    p.showPage()
    p.save()
    
    # Clean up temporary files
    try:
        temp_files = ['logo_temp.png', 'logo_temp.jpg', 'logo_temp.jpeg']
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                os.remove(temp_file)
    except Exception:
        pass  # Ignore cleanup errors
    
    buffer.seek(0)
    return buffer