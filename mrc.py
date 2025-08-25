# MRC Full 500+ Line Code - All Parts Combined (Final Version with Part 6)

import sys
import os
import json
import socket
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QListWidget, QTextEdit, QTabWidget, QComboBox, QMenu,
    QInputDialog, QMessageBox
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt, QTimer

CONFIG_FILE = "config.json"

class MRC(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📱 MRC - Multi Phone Controller")
        self.setGeometry(200, 100, 1200, 800)
        self.devices = self.load_devices()
        self.device_selector = None
        self.is_dark = False
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_device_tab(), "📱 Device Control")
        self.tabs.addTab(self.create_adb_tab(), "⚙️ ADB Tools")
        layout.addWidget(self.tabs)

        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: green; font-weight: bold; padding: 10px;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)
        self.setStyleSheet(self.style_theme())

    def style_theme(self):
        return """
        QWidget {
            font-family: 'Segoe UI'; font-size: 14px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #e0f7fa, stop:1 #80deea); }
        QPushButton {
            background-color: #26c6da; color: white;
            padding: 8px; border-radius: 6px; }
        QPushButton:hover { background-color: #00acc1; }
        QLineEdit, QTextEdit, QListWidget, QComboBox {
            background: white; border: 1px solid #b2ebf2;
            border-radius: 4px; padding: 6px; }
        """

    def toggle_dark_mode(self):
        dark_style = """
        QWidget {
            background-color: #121212;
            color: #e0e0e0;
            font-family: 'Segoe UI';
        }
        QPushButton {
            background-color: #1e88e5;
            color: white;
            border-radius: 6px;
            padding: 6px;
        }
        QPushButton:hover {
            background-color: #1565c0;
        }
        QLineEdit, QTextEdit, QListWidget, QComboBox {
            background-color: #263238;
            border: 1px solid #546e7a;
            color: #ffffff;
        }
        """
        self.setStyleSheet(dark_style if not self.is_dark else self.style_theme())
        self.is_dark = not self.is_dark
        self.status_label.setText("🌙 Dark Mode" if self.is_dark else "☀️ Light Mode")

    def load_devices(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE) as f:
                    return json.load(f).get("devices", [])
            except:
                return []
        return []

    def save_devices(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"devices": self.devices}, f, indent=2)

    def is_valid_ip(self, ip):
        try:
            socket.gethostbyname(ip.split(":")[0])
            return True
        except:
            return False

    def add_ip(self, ip=None):
        if not ip:
            ip = self.ip_entry.text().strip()
        if ip and self.is_valid_ip(ip):
            if ip not in self.devices:
                self.devices.append(ip)
                self.save_devices()
                self.update_list()
                self.log(f"✅ IP Added: {ip}")
                self.status_label.setText(f"✅ Added: {ip}")
            else:
                self.status_label.setText("ℹ️ Already in list")
        else:
            self.status_label.setText("❌ Invalid IP")
            self.log(f"❌ Invalid IP: {ip}")
        if hasattr(self, 'ip_entry'):
            self.ip_entry.clear()

    def update_list(self):
        if hasattr(self, 'device_list'):
            self.device_list.clear()
            for ip in self.devices:
                self.device_list.addItem(ip)
        if self.device_selector:
            self.device_selector.clear()
            for ip in self.devices:
                self.device_selector.addItem(ip)

    def show_context_menu(self, pos):
        item = self.device_list.itemAt(pos)
        if item:
            menu = QMenu()
            edit = QAction("✏️ Edit", self)
            delete = QAction("🗑️ Delete", self)
            connect = QAction("🔗 Connect", self)
            launch = QAction("📺 Launch", self)
            menu.addAction(edit)
            menu.addAction(delete)
            menu.addSeparator()
            menu.addAction(connect)
            menu.addAction(launch)
            action = menu.exec(self.device_list.mapToGlobal(pos))
            if action == edit:
                new_ip, ok = QInputDialog.getText(self, "Edit IP", "New IP:", text=item.text())
                if ok and new_ip:
                    i = self.devices.index(item.text())
                    self.devices[i] = new_ip
                    self.save_devices()
                    self.update_list()
            elif action == delete:
                self.devices.remove(item.text())
                self.save_devices()
                self.update_list()
            elif action == connect:
                self.connect_single(item.text())
            elif action == launch:
                self.launch_scrcpy(item.text())

    def connect_single(self, ip):
        if ip and self.is_valid_ip(ip):
            out = os.popen(f"adb connect {ip}").read()
            self.log(f"📡 {ip} ➜ {out.strip()}")
            self.status_label.setText(f"Connected to {ip}")
        else:
            self.status_label.setText("❌ Invalid IP")

    def launch_scrcpy(self, ip):
        if ip:
            try:
                res, ok = QInputDialog.getText(self, "Resolution", "Enter resolution (e.g. 800x600 or leave blank):")
                args = ["scrcpy\\scrcpy.exe", "-s", ip, "--window-title", f"scrcpy - {ip}"]
                if ok and res:
                    args += ["--max-size", res.split("x")[0]]
                subprocess.Popen(args)
                self.log(f"🚀 Launched scrcpy for {ip} with res {res if res else 'default'}")
            except Exception as e:
                self.log(f"❌ Failed: {e}")
        else:
            self.log("❌ No IP Selected")

    def log(self, message):
        if hasattr(self, 'log_output'):
            self.log_output.append(message)

    def auto_detect_ip(self):
        subprocess.call("adb tcpip 5555", shell=True)
        try:
            ip = subprocess.check_output("adb shell ip route", shell=True, text=True).split()[2]
            full = f"{ip}:5555"
            self.add_ip(full)
            self.status_label.setText(f"✅ Auto Detected: {full}")
        except Exception as e:
            self.status_label.setText("❌ Auto detect failed.")
            self.log(str(e))

    def connect_all(self):
        for ip in self.devices:
            self.connect_single(ip)

    def disconnect_all(self):
        os.system("adb disconnect")
        self.status_label.setText("🔌 Disconnected")
        self.log("🔌 All devices disconnected")

    def launch_all(self):
        for ip in self.devices:
            self.launch_scrcpy(ip)

    def scan_network(self):
        self.log("🌐 Scanning network 192.168.0.1-255...")
        for i in range(1, 255):
            ip = f"192.168.0.{i}"
            response = os.system(f"ping -n 1 -w 100 {ip} >nul")
            if response == 0:
                self.log(f"✅ Found: {ip}")

    def export_logs(self):
        try:
            with open("logs.txt", "w", encoding="utf-8") as f:
                f.write(self.log_output.toPlainText())
            self.status_label.setText("✅ Logs exported to logs.txt")
        except Exception as e:
            self.status_label.setText("❌ Failed to export logs")
            self.log(str(e))

    def create_device_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        ip_row = QHBoxLayout()
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("Enter IP:Port or Serial")
        ip_row.addWidget(self.ip_entry)

        add_btn = QPushButton("➕ Add")
        auto_btn = QPushButton("🔍 Auto Detect")
        scan_btn = QPushButton("🌐 Scan")
        export_btn = QPushButton("💾 Export Logs")
        dark_btn = QPushButton("🌓 Theme")

        add_btn.clicked.connect(self.add_ip)
        auto_btn.clicked.connect(self.auto_detect_ip)
        scan_btn.clicked.connect(self.scan_network)
        export_btn.clicked.connect(self.export_logs)
        dark_btn.clicked.connect(self.toggle_dark_mode)

        ip_row.addWidget(add_btn)
        ip_row.addWidget(auto_btn)
        ip_row.addWidget(scan_btn)
        ip_row.addWidget(export_btn)
        ip_row.addWidget(dark_btn)
        layout.addLayout(ip_row)

        self.device_list = QListWidget()
        self.device_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.device_list.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.device_list)

        action_row = QHBoxLayout()
        conn_btn = QPushButton("🔗 Connect All")
        disc_btn = QPushButton("❌ Disconnect All")
        launch_btn = QPushButton("📺 Launch All")
        refresh_btn = QPushButton("🔄 Refresh")

        conn_btn.clicked.connect(self.connect_all)
        disc_btn.clicked.connect(self.disconnect_all)
        launch_btn.clicked.connect(self.launch_all)
        refresh_btn.clicked.connect(self.update_list)

        action_row.addWidget(conn_btn)
        action_row.addWidget(disc_btn)
        action_row.addWidget(launch_btn)
        action_row.addWidget(refresh_btn)
        layout.addLayout(action_row)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)

        tab.setLayout(layout)
        self.update_list()
        return tab

    def create_adb_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.device_selector = QComboBox()
        layout.addWidget(self.device_selector)

        btn_row = QHBoxLayout()
        reboot_btn = QPushButton("🔁 Reboot")
        kill_btn = QPushButton("🛑 Kill ADB")
        list_btn = QPushButton("📦 List Apps")

        reboot_btn.clicked.connect(self.reboot_device)
        kill_btn.clicked.connect(self.kill_adb)
        list_btn.clicked.connect(self.list_apps)

        btn_row.addWidget(reboot_btn)
        btn_row.addWidget(kill_btn)
        btn_row.addWidget(list_btn)
        layout.addLayout(btn_row)

        self.adb_output = QTextEdit()
        self.adb_output.setReadOnly(True)
        layout.addWidget(self.adb_output)

        tab.setLayout(layout)
        return tab

    def reboot_device(self):
        dev = self.device_selector.currentText()
        if dev:
            os.system(f"adb -s {dev} reboot")
            self.adb_output.append(f"🔁 Rebooted {dev}")

    def kill_adb(self):
        os.system("adb kill-server")
        self.adb_output.append("🛑 ADB server killed")

    def list_apps(self):
        dev = self.device_selector.currentText()
        if dev:
            out = subprocess.getoutput(f"adb -s {dev} shell pm list packages")
            self.adb_output.append(f"📦 Installed Packages:\n{out}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MRC()
    win.show()
    sys.exit(app.exec())
