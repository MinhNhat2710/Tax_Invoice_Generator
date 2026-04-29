# Australian Tax Invoice Generator

Một ứng dụng web Flask để tạo hóa đơn thuế (Tax Invoice) phù hợp với quy định GST của Úc.

## Tính năng chính

- ✅ Form nhập liệu với đầy đủ thông tin theo chuẩn Úc
- ✅ **Upload logo công ty tùy chọn**
- ✅ Tính toán tự động GST 10%
- ✅ Giao diện chuyên nghiệp, responsive
- ✅ Chức năng in/lưu PDF
- ✅ **PDF generator cải tiến, ổn định hơn**
- ✅ **Payment method với 4 số cuối thẻ**
- ✅ **IMEI/Serial Number cho sản phẩm**
- ✅ Validation dữ liệu đầu vào
- ✅ Tự động format số ABN

## Cài đặt

1. **Clone hoặc tải về mã nguồn**
2. **Cài đặt Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Chạy ứng dụng:**
   ```bash
   python app.py
   ```

4. **Truy cập ứng dụng:**
   Mở trình duyệt và truy cập: `http://localhost:5000`

## Cách sử dụng

### 1. Nhập thông tin người bán
- **Tên công ty**: Tên doanh nghiệp
- **Địa chỉ công ty**: Địa chỉ kinh doanh đầy đủ
- **ABN**: Australian Business Number (format: 12 345 678 901)
- **Logo công ty**: Upload file ảnh PNG, JPG, GIF (tùy chọn, tối đa 5MB)

### 2. Nhập thông tin khách hàng
- **Tên khách hàng**: Tên cá nhân hoặc doanh nghiệp
- **Địa chỉ khách hàng**: Địa chỉ giao hàng/thanh toán

### 3. Chi tiết hóa đơn
- **Số hóa đơn**: Mã số duy nhất cho hóa đơn
- **Ngày lập**: Ngày tạo hóa đơn (tự động điền ngày hiện tại)

### 4. Thêm sản phẩm/dịch vụ
- **Mô tả sản phẩm**: Tên và mô tả chi tiết
- **IMEI/Serial Number**: Mã số sê-ri thiết bị (tùy chọn)
- **Số lượng**: Quantity (hỗ trợ số thập phân)
- **Đơn giá**: Unit price chưa bao gồm GST
- **Thành tiền**: Tự động tính toán

### 5. Payment Method
- **Chọn phương thức**: Credit Card, Debit Card, Bank Transfer, Cash, PayPal
- **Chi tiết thẻ**: Khi chọn Credit/Debit Card, nhập loại thẻ và 4 số cuối
- **Hiển thị**: Ví dụ "Credit Card (Visa •••• 1234)"

### 6. Tạo hóa đơn
- Nhấn "Generate Tax Invoice" để tạo hóa đơn
- Hệ thống tự động tính:
  - Subtotal (chưa GST)
  - GST (10%)
  - Total (đã bao gồm GST)

### 7. Xuất PDF tự động
- **Nút "Download PDF"**: Tự động tạo và tải file PDF
- **Tên file**: `Tax_Invoice_<invoice_number>.pdf`
- **Logo**: Tự động thêm logo.png nếu có trong thư mục dự án
- **Chất lượng**: PDF chuyên nghiệp, không chứa đường dẫn localhost

### 8. In/Lưu hóa đơn
- Nhấn nút "Print Invoice" hoặc Ctrl+P
- Hỗ trợ lưu thành PDF từ trình duyệt

## Ví dụ tính toán

**Dữ liệu mẫu:**
- Sản phẩm: Google Pixel 8 Pro
- Số lượng: 1
- Đơn giá: A$1,499.09

**Kết quả:**
- Subtotal: A$1,499.09
- GST (10%): A$149.91
- Total: A$1,649.00

## Cấu trúc thư mục

```
Hoadon/
├── app.py                    # Flask application chính
├── pdf_generator.py          # Module tạo PDF với reportlab
├── create_logo.py           # Script tạo logo mẫu
├── logo.png                 # Logo công ty (tùy chọn)
├── requirements.txt         # Python dependencies
├── README.md               # Tài liệu hướng dẫn
├── templates/
│   ├── invoice_form.html        # Form nhập liệu
│   └── invoice_display.html     # Template hiển thị hóa đơn
└── static/
    ├── css/
    │   └── style.css            # Stylesheet chính
    └── js/
        └── invoice.js           # JavaScript xử lý form
```

## Tính năng nâng cao

- **Responsive Design**: Hoạt động tốt trên mobile và desktop
- **Real-time Calculation**: Tính toán trực tiếp khi nhập liệu
- **Dynamic Rows**: Thêm/xóa dòng sản phẩm linh hoạt
- **Input Validation**: Kiểm tra dữ liệu đầu vào
- **Print Optimized**: CSS tối ưu cho việc in ấn
- **ABN Formatting**: Tự động format số ABN theo chuẩn Úc

## Lưu ý quan trọng

- Hóa đơn tuân thủ quy định GST của Úc
- ABN phải đúng format: 12 345 678 901
- Tất cả số tiền hiển thị bằng đô la Úc (A$)
- GST rate cố định 10% theo quy định hiện tại

## Hỗ trợ

Nếu gặp vấn đề, vui lòng kiểm tra:
1. Python version >= 3.7
2. Flask đã được cài đặt đúng cách
3. Port 5000 không bị chiếm dụng
4. Trình duyệt hỗ trợ JavaScript

---

**Phát triển bởi:** GitHub Copilot  
**Version:** 1.0  
**License:** MIT