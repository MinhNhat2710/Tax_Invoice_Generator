from flask import Flask, render_template, request, redirect, url_for, send_file, session
from datetime import datetime
from werkzeug.utils import secure_filename
import json
import os
from simple_pdf_generator import generate_simple_pdf_invoice

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('invoice_form.html')

@app.route('/generate_invoice', methods=['POST'])
def generate_invoice():
    # Handle logo upload
    logo_filename = None
    if 'company_logo' in request.files:
        file = request.files['company_logo']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Create unique filename to avoid conflicts
            logo_filename = f"logo_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], logo_filename))
    
    # Get form data
    invoice_data = {
        # Seller Information
        'company_name': request.form.get('company_name'),
        'company_address': request.form.get('company_address'),
        'abn_number': request.form.get('abn_number'),
        'logo_filename': logo_filename,  # Add logo filename to data
        
        # Customer Information
        'customer_name': request.form.get('customer_name'),
        'customer_address': request.form.get('customer_address'),
        
        # Invoice Details
        'invoice_number': request.form.get('invoice_number'),
        'invoice_date': request.form.get('invoice_date'),
        'payment_method': request.form.get('payment_method'),
        'card_type': request.form.get('card_type'),
        'card_last4': request.form.get('card_last4'),
        
        # Order Details
        'products': []
    }
    
    # Debug print to see what card data we're getting
    print(f"DEBUG - Payment method: {invoice_data['payment_method']}")
    print(f"DEBUG - Card type: {invoice_data['card_type']}")
    print(f"DEBUG - Card last4: {invoice_data['card_last4']}")
    print(f"DEBUG - Logo filename: {logo_filename}")
    
    # Process product lines
    product_descriptions = request.form.getlist('product_description[]')
    imei_serials = request.form.getlist('imei_serial[]')
    quantities = request.form.getlist('quantity[]')
    unit_prices = request.form.getlist('unit_price[]')
    
    subtotal = 0
    
    for i in range(len(product_descriptions)):
        if product_descriptions[i] and quantities[i] and unit_prices[i]:
            qty = float(quantities[i])
            price = float(unit_prices[i])
            line_total = qty * price
            
            product = {
                'description': product_descriptions[i],
                'imei_serial': imei_serials[i] if i < len(imei_serials) else '',
                'quantity': qty,
                'unit_price': price,
                'line_total': line_total
            }
            
            invoice_data['products'].append(product)
            subtotal += line_total
    
    # Calculate GST (10% for Australia)
    gst_rate = 0.10
    gst_amount = subtotal * gst_rate
    total_amount = subtotal + gst_amount
    
    invoice_data['subtotal'] = subtotal
    invoice_data['gst_rate'] = gst_rate * 100  # Convert to percentage
    invoice_data['gst_amount'] = gst_amount
    invoice_data['total_amount'] = total_amount
    
    # Store invoice data in session for PDF generation
    session['current_invoice'] = invoice_data
    
    return render_template('invoice_display.html', invoice=invoice_data)

@app.route('/download_pdf')
def download_pdf():
    # Get invoice data from session
    invoice_data = session.get('current_invoice')
    if not invoice_data:
        return redirect(url_for('index'))
    
    try:
        # Generate PDF
        pdf_buffer = generate_simple_pdf_invoice(invoice_data)
        
        # Create filename
        filename = f"Tax_Invoice_{invoice_data['invoice_number']}.pdf"
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    except Exception as e:
        # Print detailed error for debugging
        print(f"PDF Generation Error: {str(e)}")
        import traceback
        print("Full traceback:")
        print(traceback.format_exc())
        
        # Return a user-friendly error
        return f"<h1>PDF Generation Error</h1><p>Error: {str(e)}</p><p><a href='/'>Back to form</a></p>", 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

if __name__ == '__main__':
    app.run(debug=True)