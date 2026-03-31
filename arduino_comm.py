import time
from custom_serial import SerialPort
from config import SERIAL_PORT, BAUD_RATE, TIMEOUT


class ArduinoConnection:
    def __init__(self, port=None, baud_rate=None, timeout=None):
        self.port = port or SERIAL_PORT
        self.baud_rate = baud_rate or BAUD_RATE
        self.timeout = timeout or TIMEOUT
        self.connection = None

    def connect(self):
        try:
            self.connection = SerialPort(self.port, self.baud_rate, timeout=self.timeout)
            if self.connection.open():
                time.sleep(2)
                return True
            else:
                print("Khong the mo cong COM")
                return False
        except Exception as e:
            print(f"Khong the ket noi Arduino: {e}")
            return False

    def disconnect(self):
        if self.connection:
            self.connection.close()
            print("Da ngat ket noi Arduino")

    def send_command(self, command):
        if self.connection and self.connection.is_open():
            try:
                self.connection.write(f"{command}\n")
                self.connection.flush()
                time.sleep(0.1)
                return True
            except Exception as e:
                print(f"Loi gui lenh: {e}")
                return False
        return False

    def read_response(self, lines=1):
        if self.connection and self.connection.is_open():
            try:
                response = []
                for _ in range(lines):
                    line = self.connection.readline()
                    if line:
                        response.append(line.decode('utf-8').strip())
                return response
            except Exception as e:
                print(f"Loi doc du lieu: {e}")
                return []
        return []

    def write_data(self, data):
        if self.connection and self.connection.is_open():
            try:
                self.connection.write(str(data))
                return True
            except Exception as e:
                print(f"Loi ghi du lieu: {e}")
                return False
        return False

    def read_data(self):
        if self.connection and self.connection.is_open():
            try:
                data = self.connection.read(1)
                if data:
                    return data.decode('utf-8')
            except Exception as e:
                print(f"Loi doc du lieu: {e}")
        return None


def test_connection():
    arduino = ArduinoConnection()
    if arduino.connect():
        print("Ket noi Arduino thanh cong!")
        
        arduino.send_command("HELLO")
        time.sleep(1)
        response = arduino.read_response()
        print(f"Phan hoi: {response}")
        
        arduino.disconnect()
    else:
        print("Khong the ket noi Arduino")


if __name__ == "__main__":
    test_connection()