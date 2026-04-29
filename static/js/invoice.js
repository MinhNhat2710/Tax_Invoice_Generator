// JavaScript for dynamic invoice calculations and form handling

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Set today's date as default
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('invoice_date').value = today;
    
    // Add event listeners to existing product row
    addCalculationListeners();
    
    // Initial calculation
    updateTotals();
    
    // Handle payment method change
    const paymentMethodSelect = document.getElementById('payment_method');
    const cardDetailsGroup = document.getElementById('card_details_group');
    const cardTypeSelect = document.getElementById('card_type');
    const cardLast4Input = document.getElementById('card_last4');
    
    paymentMethodSelect.addEventListener('change', function() {
        if (this.value === 'Credit Card' || this.value === 'Debit Card') {
            cardDetailsGroup.style.display = 'block';
            // Make card fields required when card payment is selected
            cardTypeSelect.required = true;
            cardLast4Input.required = true;
        } else {
            cardDetailsGroup.style.display = 'none';
            // Remove required when not card payment
            cardTypeSelect.required = false;
            cardLast4Input.required = false;
            // Clear values
            cardTypeSelect.value = 'Visa';
            cardLast4Input.value = '';
        }
    });
    
    // Validate card last 4 digits input
    cardLast4Input.addEventListener('input', function(e) {
        // Only allow numbers
        e.target.value = e.target.value.replace(/\D/g, '');
    });
    
    // Handle logo upload preview
    const logoInput = document.getElementById('company_logo');
    logoInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            // Check file size (5MB max)
            if (file.size > 5 * 1024 * 1024) {
                alert('File size must be less than 5MB');
                e.target.value = '';
                return;
            }
            
            // Check file type
            const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif'];
            if (!allowedTypes.includes(file.type)) {
                alert('Please select a PNG, JPG, JPEG, or GIF image');
                e.target.value = '';
                return;
            }
            
            // Show preview (optional)
            const reader = new FileReader();
            reader.onload = function(e) {
                console.log('Logo selected:', file.name, 'Size:', (file.size / 1024 / 1024).toFixed(2) + 'MB');
                // Could add preview here if needed
            };
            reader.readAsDataURL(file);
        }
    });
});

// Add calculation listeners to quantity and price inputs
function addCalculationListeners() {
    const rows = document.querySelectorAll('.product-row');
    rows.forEach(row => {
        const quantityInput = row.querySelector('input[name="quantity[]"]');
        const priceInput = row.querySelector('input[name="unit_price[]"]');
        
        if (quantityInput && priceInput) {
            quantityInput.addEventListener('input', function() {
                calculateLineTotal(row);
                updateTotals();
            });
            
            priceInput.addEventListener('input', function() {
                calculateLineTotal(row);
                updateTotals();
            });
        }
    });
}

// Calculate line total for a specific row
function calculateLineTotal(row) {
    const quantityInput = row.querySelector('input[name="quantity[]"]');
    const priceInput = row.querySelector('input[name="unit_price[]"]');
    const lineTotalSpan = row.querySelector('.line-total');
    
    const quantity = parseFloat(quantityInput.value) || 0;
    const price = parseFloat(priceInput.value) || 0;
    const lineTotal = quantity * price;
    
    lineTotalSpan.textContent = 'A$' + lineTotal.toFixed(2);
}

// Update all totals (subtotal, GST, total)
function updateTotals() {
    let subtotal = 0;
    
    // Calculate subtotal from all product rows
    const rows = document.querySelectorAll('.product-row');
    rows.forEach(row => {
        const quantityInput = row.querySelector('input[name="quantity[]"]');
        const priceInput = row.querySelector('input[name="unit_price[]"]');
        
        const quantity = parseFloat(quantityInput.value) || 0;
        const price = parseFloat(priceInput.value) || 0;
        subtotal += quantity * price;
    });
    
    // Calculate GST (10% for Australia)
    const gstRate = 0.10;
    const gstAmount = subtotal * gstRate;
    const totalIncGST = subtotal + gstAmount;
    
    // Update display
    document.getElementById('totalExGST').textContent = 'A$' + subtotal.toFixed(2);
    document.getElementById('gstAmount').textContent = 'A$' + gstAmount.toFixed(2);
    document.getElementById('totalIncGST').textContent = 'A$' + totalIncGST.toFixed(2);
}

// Add a new product row
function addProductRow() {
    const tbody = document.getElementById('productsBody');
    const newRow = document.createElement('tr');
    newRow.className = 'product-row';
    
    newRow.innerHTML = `
        <td>
            <input type="text" name="product_description[]" placeholder="Enter product description" required>
        </td>
        <td>
            <input type="text" name="imei_serial[]" placeholder="IMEI or Serial Number (optional)">
        </td>
        <td>
            <input type="number" name="quantity[]" min="1" step="0.01" placeholder="1" required>
        </td>
        <td>
            <input type="number" name="unit_price[]" min="0" step="0.01" placeholder="0.00" required>
        </td>
        <td>
            <span class="line-total">A$0.00</span>
        </td>
        <td>
            <button type="button" class="remove-row-btn" onclick="removeRow(this)">Remove</button>
        </td>
    `;
    
    tbody.appendChild(newRow);
    
    // Add event listeners to new row
    const quantityInput = newRow.querySelector('input[name="quantity[]"]');
    const priceInput = newRow.querySelector('input[name="unit_price[]"]');
    
    quantityInput.addEventListener('input', function() {
        calculateLineTotal(newRow);
        updateTotals();
    });
    
    priceInput.addEventListener('input', function() {
        calculateLineTotal(newRow);
        updateTotals();
    });
}

// Remove a product row
function removeRow(button) {
    const row = button.closest('.product-row');
    const tbody = document.getElementById('productsBody');
    
    // Don't remove if it's the only row
    if (tbody.children.length > 1) {
        row.remove();
        updateTotals();
    } else {
        alert('You must have at least one product line.');
    }
}

// Format ABN input
document.addEventListener('DOMContentLoaded', function() {
    const abnInput = document.getElementById('abn_number');
    if (abnInput) {
        abnInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\s/g, ''); // Remove spaces
            let formatted = '';
            
            // Format ABN: XX XXX XXX XXX (11 digits total)
            for (let i = 0; i < value.length && i < 11; i++) {
                if (i === 2 || i === 5 || i === 8) {
                    formatted += ' ';
                }
                formatted += value[i];
            }
            
            e.target.value = formatted;
        });
        
        // Remove pattern validation on blur to allow flexible ABN formats
        abnInput.addEventListener('blur', function(e) {
            let value = e.target.value.replace(/\s/g, '');
            if (value.length >= 9 && value.length <= 11 && /^\d+$/.test(value)) {
                e.target.setCustomValidity('');
            } else {
                e.target.setCustomValidity('ABN phải chứa 9-11 chữ số');
            }
        });
    }
});

// Form validation before submit
document.getElementById('invoiceForm').addEventListener('submit', function(e) {
    const rows = document.querySelectorAll('.product-row');
    let hasValidProduct = false;
    
    rows.forEach(row => {
        const description = row.querySelector('input[name="product_description[]"]').value.trim();
        const quantity = parseFloat(row.querySelector('input[name="quantity[]"]').value);
        const price = parseFloat(row.querySelector('input[name="unit_price[]"]').value);
        
        if (description && quantity > 0 && price >= 0) {
            hasValidProduct = true;
        }
    });
    
    if (!hasValidProduct) {
        e.preventDefault();
        alert('Please add at least one valid product with description, quantity, and price.');
    }
});