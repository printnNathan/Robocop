import serial
from serial.tools import list_ports
import sys
import tkinter as tk
from tkinter import messagebox
import time  # Import necessário para o delay de 2s

class BarcodeVerifierKeyboard:
    def __init__(self):
        # Porta serial para controle dos relés (luz verde/vermelha e buzzer)
        self.serial_port = self.find_serial_port()
        self.baudrate = 9600
        self.timeout = 1
        self.ser = None

        # Estados dos leitores
        self.barcode1 = ""
        self.barcode2 = ""

        # Inicializar porta serial
        self.init_serial()

        # Desliga os relés inicialmente
        self.ser.setDTR(False)  # Luz verde (Relé 1)
        self.ser.setRTS(False)  # Luz vermelha + buzzer (Relé 2)

    def find_serial_port(self):
        ports = list_ports.comports()
        if not ports:
            messagebox.showerror("Erro", "Nenhuma porta serial encontrada para controle dos relés!")
            sys.exit()
        return ports[0].device

    def init_serial(self):
        try:
            self.ser = serial.Serial(
                port=self.serial_port,
                baudrate=self.baudrate,
                timeout=self.timeout
            )
        except serial.SerialException as e:
            messagebox.showerror("Erro", f"Falha ao abrir porta serial: {e}")
            sys.exit()

    def run(self):
        print("Sistema de verificação iniciado (modo teclado)")
        print("Bipe primeiro o código com o Leitor 1, depois com o Leitor 2.\n")

        try:
            while True:
                if not self.barcode1:
                    self.barcode1 = input("→ Leitor 1: ")
                elif not self.barcode2:
                    self.barcode2 = input("→ Leitor 2: ")
                else:
                    self.verify_barcodes()
                    self.barcode1 = ""
                    self.barcode2 = ""

        except KeyboardInterrupt:
            print("\nEncerrando...")
            self.ser.setDTR(False)
            self.ser.setRTS(False)
            self.ser.close()

    def verify_barcodes(self):
        print(f"\n📦 Código do Leitor 1: {self.barcode1}")
        print(f"📦 Código do Leitor 2: {self.barcode2}")

        if self.barcode1 != self.barcode2:
            self.ser.setDTR(True)   # Liga relé 1 (verde)
            self.ser.setRTS(False)  # Desliga relé 2
            print("✅ Códigos diferentes - LUZ VERDE acionada")
        else:
            self.ser.setDTR(False)  # Desliga relé 1
            self.ser.setRTS(True)   # Liga relé 2 (vermelha + buzzer)
            print("❌ Códigos iguais - LUZ VERMELHA + BUZZER acionadooo")

        # 🔴 Espera 2 segundos e desliga todas as luzes
        time.sleep(2)
        self.ser.setDTR(False)
        self.ser.setRTS(False)
        print("💡 Luzes desligadas automaticamente\n")


if __name__ == "__main__":
    verifier = BarcodeVerifierKeyboard()
    verifier.run()
