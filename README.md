# Arduino Connect - Python GUI

## Giới thiệu

Dự án giao tiếp Python với Arduino qua cổng Serial, có giao diện GUI.

## Cấu trúc

```
ArduinoConnect/
├── main.py              # Chạy chương trình
├── gui.py               # Giao diện Tkinter
├── arduino_comm.py      # Class giao tiếp Arduino
├── custom_serial.py    # Thư viện Serial (tự viết, dùng Windows API)
├── config.py           # Cấu hình
└── arduino_sketch/
    └── arduino_sketch.ino  # Code Arduino
```

## Yêu cầu

- Python 3.x trên Windows
- Arduino board

## Cách sử dụng

### 1. Cấu hình

Mở `config.py` và sửa COM port phù hợp:

```python
SERIAL_PORT = 'COM3'  # Đổi thành COM port của Arduino
BAUD_RATE = 9600
TIMEOUT = 1
```

### 2. Upload code Arduino

Mở `arduino_sketch/arduino_sketch.ino` trong Arduino IDE và upload lên board.

### 3. Chạy chương trình

```
python main.py
```

### 4. Sử dụng giao diện

- Nhập COM port và Baud rate (mặc định COM3, 9600)
- Bấm "Kết nối" để kết nối Arduino
- Sử dụng các nút Bật/Tắt LED, Đọc cảm biến A0

## Các lệnh Arduino hỗ trợ

| Lệnh | Mô tả |
|------|-------|
| `HELLO` | Kiểm tra kết nối |
| `LED_ON` | Bật LED builtin |
| `LED_OFF` | Tắt LED builtin |
| `READ_A0` | Đọc giá trị analog A0 |
| `WRITE:pin:value` | Ghi digital (pin:value) |

## Thư viện Serial (custom_serial.py)

Thư viện tự viết, sử dụng Windows API qua ctypes:

- `CreateFileW` - Mở cổng COM
- `SetCommState` - Cấu hình baud rate, parity, stop bits
- `SetCommTimeouts` - Cấu hình timeout
- `WriteFile` / `ReadFile` - Ghi/đọc dữ liệu

Không cần cài đặt thư viện bên ngoài như pyserial.

## Khắc phục lỗi

- **Không kết nối được**: Kiểm tra COM port đúng chưa (xem trong Device Manager)
- **Arduino không phản hồi**: Bấm nút Reset trên Arduino
- **Lỗi "Access denied"**: Đóng chương trình khác đang dùng COM port (Arduino IDE, Serial Monitor)