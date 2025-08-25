# Re-run with updated GUI: Add phone screen preview label + error handling improvements

import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QLineEdit,
    QPushButton, QMessageBox, QInputDialog, QLabel, QTextEdit, QScrollArea, QFrame
)
from PyQt5.QtCore import Qt
import json
import subprocess
import os
import socket

CONFIG_FILE = "config.json"

class PhoneController(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📱 Multi Phone Controller (PyQt5)")
        self.setGeometry(100, 100, 800, 600)
        self.devices = self.load_devices()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Input Field + Buttons
        ip_layout = QHBoxLayout()
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("Enter IP:Port or Device Serial")
        ip_layout.addWidget(self.ip_entry)

        self.add_btn = QPushButton("➕ Add")
        self.edit_btn = QPushButton("✏️ Edit")
        self.delete_btn = QPushButton("❌ Delete")
        ip_layout.addWidget(self.add_btn)
        ip_layout.addWidget(self.edit_btn)
        ip_layout.addWidget(self.delete_btn)

        layout.addLayout(ip_layout)

        # Connected Device List
        self.listbox = QListWidget()
        layout.addWidget(self.listbox)

        # Phone Preview Area
        self.preview_area = QLabel("📱 Phone screens will open via scrcpy when launched.")
        self.preview_area.setAlignment(Qt.AlignCenter)
        self.preview_area.setStyleSheet("background-color: #e6f2ff; padding: 20px; font-size: 14px;")
        layout.addWidget(self.preview_area)

        # Control Buttons
        btn_layout = QHBoxLayout()
        self.find_btn = QPushButton("🔍 Find Devices")
        self.connect_btn = QPushButton("🔗 Connect All")
        self.launch_btn = QPushButton("📺 Launch All")
        btn_layout.addWidget(self.find_btn)
        btn_layout.addWidget(self.connect_btn)
        btn_layout.addWidget(self.launch_btn)

        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.update_list()

        # Connect Events
        self.add_btn.clicked.connect(self.add_ip)
        self.edit_btn.clicked.connect(self.edit_selected)
        self.delete_btn.clicked.connect(self.delete_selected)
        self.find_btn.clicked.connect(self.find_connected_devices)
        self.connect_btn.clicked.connect(self.connect_all)
        self.launch_btn.clicked.connect(self.launch_all)

    def load_devices(self):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)["devices"]
        except:
            return []

    def save_devices(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"devices": self.devices}, f, indent=4)

    def update_list(self):
        self.listbox.clear()
        for idx, ip in enumerate(self.devices, start=1):
            self.listbox.addItem(f"{idx}. {ip}")

    def add_ip(self):
        ip = self.ip_entry.text().strip()
        if ip:
            self.devices.append(ip)
            self.save_devices()
            self.update_list()
            self.ip_entry.clear()

    def delete_selected(self):
        selected = self.listbox.currentRow()
        if selected >= 0:
            del self.devices[selected]
            self.save_devices()
            self.update_list()

    def edit_selected(self):
        selected = self.listbox.currentRow()
        if selected >= 0:
            current_ip = self.devices[selected]
            new_ip, ok = QInputDialog.getText(self, "Edit IP", "Edit IP address:", text=current_ip)
            if ok and new_ip:
                self.devices[selected] = new_ip.strip()
                self.save_devices()
                self.update_list()

    def connect_all(self):
        errors = []
        for ip in self.devices:
            if self.is_valid_host(ip):
                result = os.popen(f"adb connect {ip}").read()
                if "unable" in result.lower() or "failed" in result.lower():
                    errors.append(f"❌ {ip}: {result.strip()}")
            else:
                errors.append(f"❌ Invalid host: {ip}")

        if errors:
            QMessageBox.warning(self, "Connection Issues", "\n".join(errors))
        else:
            QMessageBox.information(self, "Success", "✅ All devices connected.")

    def is_valid_host(self, host):
        try:
            host = host.split(":")[0]
            socket.gethostbyname(host)
            return True
        except socket.error:
            return False

    def launch_all(self):
        if not self.devices:
            QMessageBox.warning(self, "No Devices", "Please add or connect at least one device.")
            return

        for idx, ip in enumerate(self.devices, start=1):
            title = f"Phone {idx} - {ip}"
            os.system(f'start scrcpy/scrcpy -s {ip} --window-title "{title}"')

    def find_connected_devices(self):
        try:
            result = subprocess.check_output("adb devices", shell=True, universal_newlines=True)
            lines = result.strip().split("\n")[1:]
            found = []
            for line in lines:
                if "device" in line and not "offline" in line:
                    serial = line.split()[0]
                    if serial not in self.devices:
                        found.append(serial)
                        self.devices.append(serial)
            if found:
                self.save_devices()
                self.update_list()
                QMessageBox.information(self, "New Devices Found", f"✅ Added: {', '.join(found)}")
            else:
                QMessageBox.information(self, "No New Devices", "No new ADB devices found.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error finding devices:\n{e}")


# Run the application
app = QApplication(sys.argv)
window = PhoneController()
window.show()
sys.exit(app.exec_())

