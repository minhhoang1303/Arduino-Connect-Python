import tkinter as tk
from tkinter import ttk, messagebox
import time
from arduino_comm import ArduinoConnection


class ArduinoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Arduino Connect")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        self.arduino = None
        self.connected = False
        
        self.create_widgets()
        self.update_connection_status()

    def create_widgets(self):
        self.create_connection_frame()
        self.create_led_control_frame()
        self.create_sensor_frame()
        self.create_log_frame()

    def create_connection_frame(self):
        conn_frame = ttk.LabelFrame(self.root, text="Kết nối", padding=10)
        conn_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(conn_frame, text="COM Port:").grid(row=0, column=0, sticky="w")
        self.port_entry = ttk.Entry(conn_frame, width=10)
        self.port_entry.insert(0, "COM3")
        self.port_entry.grid(row=0, column=1, padx=5)

        ttk.Label(conn_frame, text="Baud Rate:").grid(row=0, column=2, sticky="w")
        self.baud_entry = ttk.Entry(conn_frame, width=8)
        self.baud_entry.insert(0, "9600")
        self.baud_entry.grid(row=0, column=3, padx=5)

        self.connect_btn = ttk.Button(conn_frame, text="Kết nối", command=self.toggle_connection)
        self.connect_btn.grid(row=0, column=4, padx=5)

        self.status_label = ttk.Label(conn_frame, text="Chưa kết nối", foreground="red")
        self.status_label.grid(row=0, column=5, padx=5)

    def create_led_control_frame(self):
        led_frame = ttk.LabelFrame(self.root, text="Điều khiển LED", padding=10)
        led_frame.pack(fill="x", padx=10, pady=5)

        self.led_on_btn = ttk.Button(led_frame, text="Bật LED", command=self.led_on, state="disabled")
        self.led_on_btn.pack(side="left", padx=5)

        self.led_off_btn = ttk.Button(led_frame, text="Tắt LED", command=self.led_off, state="disabled")
        self.led_off_btn.pack(side="left", padx=5)

        self.led_label = ttk.Label(led_frame, text="LED: OFF", foreground="gray")
        self.led_label.pack(side="left", padx=20)

    def create_sensor_frame(self):
        sensor_frame = ttk.LabelFrame(self.root, text="Cảm biến", padding=10)
        sensor_frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(sensor_frame, text="Đọc A0", command=self.read_a0, state="disabled").pack(side="left", padx=5)
        
        self.sensor_label = ttk.Label(sensor_frame, text="Giá trị: --")
        self.sensor_label.pack(side="left", padx=10)

    def create_log_frame(self):
        log_frame = ttk.LabelFrame(self.root, text="Log", padding=10)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.log_text = tk.Text(log_frame, height=8, width=50)
        self.log_text.pack(fill="both", expand=True)

    def toggle_connection(self):
        if not self.connected:
            self.connect()
        else:
            self.disconnect()

    def connect(self):
        port = self.port_entry.get()
        baud = int(self.baud_entry.get())
        
        self.arduino = ArduinoConnection(port=port, baud_rate=baud)
        
        if self.arduino.connect():
            self.connected = True
            self.connect_btn.config(text="Ngắt kết nối")
            self.status_label.config(text="Đã kết nối", foreground="green")
            self.port_entry.config(state="disabled")
            self.baud_entry.config(state="disabled")
            self.led_on_btn.config(state="normal")
            self.led_off_btn.config(state="normal")
            self.log("Đã kết nối Arduino!")
            
            self.arduino.send_command("HELLO")
            time.sleep(0.5)
            response = self.arduino.read_response()
            if response:
                self.log(f"Arduino: {response[0]}")
        else:
            messagebox.showerror("Lỗi", "Không thể kết nối Arduino!")

    def disconnect(self):
        if self.arduino:
            self.arduino.disconnect()
        self.connected = False
        self.connect_btn.config(text="Kết nối")
        self.status_label.config(text="Chưa kết nối", foreground="red")
        self.port_entry.config(state="normal")
        self.baud_entry.config(state="normal")
        self.led_on_btn.config(state="disabled")
        self.led_off_btn.config(state="disabled")
        self.log("Đã ngắt kết nối")

    def led_on(self):
        if self.connected:
            self.arduino.send_command("LED_ON")
            time.sleep(0.3)
            response = self.arduino.read_response()
            self.led_label.config(text="LED: ON", foreground="green")
            if response:
                self.log(f"Arduino: {response[0]}")

    def led_off(self):
        if self.connected:
            self.arduino.send_command("LED_OFF")
            time.sleep(0.3)
            response = self.arduino.read_response()
            self.led_label.config(text="LED: OFF", foreground="red")
            if response:
                self.log(f"Arduino: {response[0]}")

    def read_a0(self):
        if self.connected:
            self.arduino.send_command("READ_A0")
            time.sleep(0.3)
            response = self.arduino.read_response()
            if response:
                self.sensor_label.config(text=f"Giá trị: {response[0]}")
                self.log(f"A0 = {response[0]}")

    def log(self, message):
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")

    def update_connection_status(self):
        pass


def main():
    root = tk.Tk()
    app = ArduinoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()