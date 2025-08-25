import sys
import os
import json
import socket
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QListWidget, QMessageBox, QTextEdit, QFrame, QTabWidget, QComboBox
)
from PyQt6.QtCore import Qt

CONFIG_FILE = "config.json"


class MRC(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📱 MRC - Multi Phone Controller")
        self.setGeometry(200, 100, 1000, 700)
        self.setStyleSheet("QWidget { font-family: 'Segoe UI'; font-size: 14px; }")
        self.devices = self.load_devices()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_device_tab(), "📱 Device Control")
        self.tabs.addTab(self.create_adb_tab(), "⚙️ ADB App Control")

        layout.addWidget(self.tabs)

        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: green; padding: 10px;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def create_device_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        ip_row = QHBoxLayout()
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("Enter IP:Port or Device Serial")
        ip_row.addWidget(self.ip_entry)

        self.add_btn = QPushButton("➕ Add")
        self.auto_btn = QPushButton("🔍 Auto Detect IP")
        self.scan_btn = QPushButton("🌐 IP Scan")
        ip_row.addWidget(self.add_btn)
        ip_row.addWidget(self.auto_btn)
        ip_row.addWidget(self.scan_btn)
        layout.addLayout(ip_row)

        self.device_list = QListWidget()
        layout.addWidget(self.device_list)

        ctrl_row = QHBoxLayout()
        self.connect_btn = QPushButton("🔗 Connect All")
        self.disconnect_btn = QPushButton("❌ Disconnect All")
        self.launch_btn = QPushButton("📺 Launch Screens")
        self.refresh_btn = QPushButton("🔄 Refresh")
        for btn in [self.connect_btn, self.disconnect_btn, self.launch_btn, self.refresh_btn]:
            ctrl_row.addWidget(btn)
        layout.addLayout(ctrl_row)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet("background-color: #f0f0f0; padding: 10px;")
        layout.addWidget(self.log_output)

        tab.setLayout(layout)

        self.add_btn.clicked.connect(self.add_ip)
        self.auto_btn.clicked.connect(self.auto_detect_ip)
        self.scan_btn.clicked.connect(self.scan_network)
        self.connect_btn.clicked.connect(self.connect_all)
        self.disconnect_btn.clicked.connect(self.disconnect_all)
        self.launch_btn.clicked.connect(self.launch_all)
        self.refresh_btn.clicked.connect(self.refresh_devices)

        self.update_list()
        self.refresh_device_selector() # Call this after device_selector is initialized
        return tab

    def create_adb_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        self.device_selector = QComboBox()
        self.device_selector.setPlaceholderText("Select connected device")
        layout.addWidget(self.device_selector)

        adb_btns = QHBoxLayout()
        self.btn_kill_server = QPushButton("🛑 Kill ADB Server")
        self.btn_reboot = QPushButton("🔁 Reboot Device")
        self.btn_apps = QPushButton("📦 List Installed Apps")
        adb_btns.addWidget(self.btn_kill_server)
        adb_btns.addWidget(self.btn_reboot)
        adb_btns.addWidget(self.btn_apps)
        layout.addLayout(adb_btns)

        self.adb_output = QTextEdit()
        self.adb_output.setReadOnly(True)
        layout.addWidget(self.adb_output)

        self.btn_kill_server.clicked.connect(self.kill_adb)
        self.btn_reboot.clicked.connect(self.reboot_device)
        self.btn_apps.clicked.connect(self.list_apps)

        tab.setLayout(layout)
        return tab

    def refresh_device_selector(self):
        self.device_selector.clear()
        for ip in self.devices:
            self.device_selector.addItem(ip)

    def log(self, message):
        self.log_output.append(message)

    def adb_log(self, message):
        self.adb_output.append(message)

    def load_devices(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                return json.load(f).get("devices", [])
        return []

    def save_devices(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"devices": self.devices}, f, indent=2)

    def update_list(self):
        self.device_list.clear()
        for idx, device in enumerate(self.devices, 1):
            self.device_list.addItem(f"Screen {idx}: {device}")
        # The device_selector is updated separately in refresh_device_selector
        self.refresh_device_selector()

    def is_valid_ip(self, host):
        try:
            ip = host.split(":")[0]
            socket.gethostbyname(ip)
            return True
        except:
            return False

    def add_ip(self):
        ip = self.ip_entry.text().strip()
        if ip and self.is_valid_ip(ip):
            if ip not in self.devices:
                self.devices.append(ip)
                self.save_devices()
                self.update_list()
                self.status_label.setText(f"✅ Added: {ip}")
                self.log(f"✅ IP Added: {ip}")
            else:
                self.status_label.setText("ℹ️ Already in list.")
        else:
            self.status_label.setText("❌ Invalid IP.")
            self.log(f"❌ Invalid IP entry: {ip}")
        self.ip_entry.clear()

    def auto_detect_ip(self):
        subprocess.call("adb tcpip 5555", shell=True)
        try:
            route = subprocess.check_output("adb shell ip route", shell=True, text=True)
            ip = route.split()[2]
            full = f"{ip}:5555"
            if full not in self.devices:
                self.devices.append(full)
                self.save_devices()
                self.update_list()
                self.status_label.setText(f"✅ Auto Detected: {full}")
                self.log(f"✅ Auto Detected IP: {full}")
            else:
                self.status_label.setText(f"ℹ️ Already exists: {full}")
        except Exception as e:
            self.status_label.setText("❌ IP detection failed.")
            self.log(f"❌ Error detecting IP: {e}")

    def scan_network(self):
        self.log("🌐 Scanning local network for reachable devices (192.168.0.1 - 192.168.0.255)...")
        found = []
        for i in range(1, 256):
            ip = f"192.168.0.{i}"
            response = os.system(f"ping -n 1 -w 200 {ip} >nul")
            if response == 0:
                found.append(ip)
                self.log(f"✅ Found active IP: {ip}")
        if not found:
            self.log("⚠️ No active devices found.")
        else:
            self.log(f"🔍 Total active IPs: {len(found)}")

    def connect_all(self):
        error = []
        for ip in self.devices:
            if self.is_valid_ip(ip):
                out = os.popen(f"adb connect {ip}").read()
                self.log(f"📡 Connecting to {ip}: {out.strip()}")
                if "connected" not in out and "already" not in out:
                    error.append(ip)
        if error:
            QMessageBox.warning(self, "Connection Failed", "\n".join(error))
        self.status_label.setText("🔗 Devices connected")

    def disconnect_all(self):
        os.system("adb disconnect")
        self.status_label.setText("🔌 Disconnected all devices")
        self.log("🔌 Disconnected all ADB devices")

    def launch_all(self):
        for idx, ip in enumerate(self.devices, 1):
            name = f"Screen {idx}"
            self.log(f"🚀 Launching {name} ({ip})")
            os.system(f"start scrcpy\\scrcpy.exe -s {ip} --window-title \"{name}\" --stay-awake --turn-screen-on")
        self.status_label.setText("📺 Launched all screens")

    def refresh_devices(self):
        output = subprocess.getoutput("adb devices")
        connected = [line.split()[0] for line in output.splitlines()[1:] if "device" in line]
        self.log("🔄 Connected devices:\n" + "\n".join(connected) if connected else "None")
        self.status_label.setText("🔄 Refreshed")
        self.update_list()

    def kill_adb(self):
        os.system("adb kill-server")
        self.adb_log("🛑 ADB server killed.")

    def reboot_device(self):
        device = self.device_selector.currentText()
        if device:
            os.system(f"adb -s {device} reboot")
            self.adb_log(f"🔁 Reboot command sent to {device}")

    def list_apps(self):
        device = self.device_selector.currentText()
        if device:
            output = subprocess.getoutput(f"adb -s {device} shell pm list packages")
            self.adb_log(f"📦 Installed apps on {device}:\n{output}")

# Run application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MRC()
    win.show()
    sys.exit(app.exec())
