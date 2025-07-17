import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QLineEdit,
    QPushButton, QMessageBox, QInputDialog, QLabel, QMenu
)
from PyQt5.QtCore import Qt
import json
import subprocess

CONFIG_FILE = "config.json"
SCRCPY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrcpy")
ADB_PATH = os.path.join(SCRCPY_DIR, "adb.exe")
SCRCPY_PATH = os.path.join(SCRCPY_DIR, "scrcpy.exe")

class PhoneController(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📱 Multi-Phone ADB Controller")
        self.setGeometry(200, 100, 850, 600)
        self.devices = self.load_devices()
        self.init_ui()
        self.update_list()
        # Start ADB server
        try:
            subprocess.run([ADB_PATH, "start-server"], check=True)
        except subprocess.CalledProcessError as e:
            QMessageBox.warning(self, "ADB Error", f"Failed to start ADB server: {e}")

    def init_ui(self):
        # Main horizontal layout
        main_layout = QHBoxLayout()

        # --- Top bar with theme toggle ---
        top_bar = QHBoxLayout()
        self.theme_toggle_btn = QPushButton("🌙")
        self.theme_toggle_btn.setFixedWidth(40)
        self.theme_toggle_btn.setToolTip("Toggle Dark/Light Mode")
        top_bar.addStretch(1)
        top_bar.addWidget(self.theme_toggle_btn)

        # --- Left panel: Controls and device list ---
        left_panel = QVBoxLayout()
        left_panel.addLayout(top_bar)

        # --- Top layout for adding devices ---
        ip_layout = QHBoxLayout()
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("Enter IP:Port or Device Serial")
        ip_layout.addWidget(self.ip_entry)

        self.add_btn = QPushButton("➕ Add")
        self.auto_ip_btn = QPushButton("🔍 Auto Detect IP")
        ip_layout.addWidget(self.add_btn)
        ip_layout.addWidget(self.auto_ip_btn)
        left_panel.addLayout(ip_layout)

        # --- Device list ---
        self.device_list = QListWidget()
        self.device_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.device_list.customContextMenuRequested.connect(self.show_device_context_menu)
        self.device_list.setStyleSheet("background: rgba(255,255,255,0.85); border-radius: 8px; padding: 6px;")
        left_panel.addWidget(self.device_list)

        # --- Main action buttons ---
        btn_layout = QHBoxLayout()
        self.connect_btn = QPushButton("🔗 Connect All")
        self.disconnect_btn = QPushButton("❌ Disconnect All")
        self.launch_btn = QPushButton("📺 Launch All Screens")
        self.refresh_btn = QPushButton("🔄 Refresh List")
        btn_layout.addWidget(self.connect_btn)
        btn_layout.addWidget(self.disconnect_btn)
        btn_layout.addWidget(self.launch_btn)
        btn_layout.addWidget(self.refresh_btn)
        left_panel.addLayout(btn_layout)

        # --- Status label ---
        self.status_label = QLabel("Welcome!")
        self.status_label.setStyleSheet("padding: 6px; font-weight: bold; color: #333;")
        left_panel.addWidget(self.status_label)


        # --- Right panel: Logs ---
        right_panel = QVBoxLayout()
        log_title = QLabel("Logs")
        log_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #fff; margin-bottom: 8px;")
        right_panel.addWidget(log_title)
        self.log_list = QListWidget()
        self.log_list.setStyleSheet("background: rgba(30,30,30,0.85); color: #fff; border-radius: 8px; padding: 8px; font-family: Consolas, monospace;")
        self.log_list.setMinimumWidth(320)
        right_panel.addWidget(self.log_list, 1)
        self.clear_log_btn = QPushButton("🧹 Clear Logs")
        self.clear_log_btn.setStyleSheet("margin-top: 8px; padding: 6px 12px; border-radius: 6px; background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff7e5f, stop:1 #feb47b); color: #222; font-weight: bold;")
        right_panel.addWidget(self.clear_log_btn, 0, alignment=Qt.AlignRight)

        # Add left and right panels to main layout
        main_layout.addLayout(left_panel, 3)
        main_layout.addLayout(right_panel, 2)

        self.setLayout(main_layout)

        # --- Connect signals ---
        self.add_btn.clicked.connect(self.add_device)
        self.ip_entry.returnPressed.connect(self.add_device)
        self.auto_ip_btn.clicked.connect(self.auto_detect_ip)
        self.connect_btn.clicked.connect(self.connect_all)
        self.disconnect_btn.clicked.connect(self.disconnect_all)
        self.launch_btn.clicked.connect(self.launch_all)
        self.refresh_btn.clicked.connect(self.update_list)
        self.clear_log_btn.clicked.connect(self.clear_logs)
        self.theme_toggle_btn.clicked.connect(self.toggle_theme)

        # --- Theme state ---
        self.is_dark_mode = True
        self.apply_theme()

    def apply_theme(self):
        if self.is_dark_mode:
            # Dark mode gradients and widget styles
            self.setStyleSheet("""
                QWidget {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #232526, stop:1 #414345);
                    color: #fff;
                }
                QLabel, QListWidget, QLineEdit, QPushButton {
                    color: #fff;
                }
                QPushButton {
                    padding: 6px 14px;
                    border-radius: 6px;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #232526, stop:1 #414345);
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #414345, stop:1 #232526);
                }
                QLineEdit {
                    border-radius: 6px;
                    padding: 6px;
                    background: #222;
                }
            """)
            self.device_list.setStyleSheet("background: rgba(40,40,40,0.95); border-radius: 8px; padding: 6px; color: #fff;")
            self.log_list.setStyleSheet("background: rgba(30,30,30,0.95); color: #fff; border-radius: 8px; padding: 8px; font-family: Consolas, monospace;")
            self.clear_log_btn.setStyleSheet("margin-top: 8px; padding: 6px 12px; border-radius: 6px; background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #232526, stop:1 #414345); color: #fff; font-weight: bold;")
            self.status_label.setStyleSheet("padding: 6px; font-weight: bold; color: #fff;")
            self.theme_toggle_btn.setText("☀️")
        else:
            # Light mode gradients and widget styles
            self.setStyleSheet("""
                QWidget {
                    background: qlineargradient(x1:0, y1:0, x2:0.5, y2:1, stop:0 #8F87F1, stop:0.33 #C68EFD, stop:0.66 #E9A5F1, stop:1 #FED2E2);
                }
                QPushButton {
                    padding: 6px 14px;
                    border-radius: 6px;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffecd2, stop:1 #fcb69f);
                    color: #222;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #fcb69f, stop:1 #ffecd2);
                }
                QLineEdit {
                    border-radius: 6px;
                    padding: 6px;
                    background: #fff;
                    color: #222;
                }
            """)
            self.device_list.setStyleSheet("background: rgba(255,255,255,0.95); border-radius: 8px; padding: 6px; color: #222;")
            self.log_list.setStyleSheet("background: rgba(240,240,240,0.95); color: #222; border-radius: 8px; padding: 8px; font-family: Consolas, monospace;")
            self.clear_log_btn.setStyleSheet("margin-top: 8px; padding: 6px 12px; border-radius: 6px; background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffecd2, stop:1 #fcb69f); color: #222; font-weight: bold;")
            self.status_label.setStyleSheet("padding: 6px; font-weight: bold; color: #333;")
            self.theme_toggle_btn.setText("🌙")

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()

    def load_devices(self):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f).get("devices", [])
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_devices(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"devices": self.devices}, f, indent=4)

    def get_connected_devices(self):
        try:
            output = subprocess.check_output([ADB_PATH, "devices"], universal_newlines=True, stderr=subprocess.PIPE)
            lines = output.strip().split("\n")[1:]
            return [line.split()[0] for line in lines if "device" in line.split()]
        except subprocess.CalledProcessError as e:
            self.status_label.setText(f"❌ ADB error: {e.stderr.strip()}")
            return []
        except Exception:
            return []

    def update_list(self):
        self.device_list.clear()
        connected_devices = self.get_connected_devices()
        for idx, device in enumerate(self.devices, 1):
            status = "✅" if device in connected_devices else "❌"
            self.device_list.addItem(f"{idx}. {device}  {status}")

    def add_log(self, message):
        from datetime import datetime
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_list.addItem(f"[{timestamp}] {message}")
        self.log_list.scrollToBottom()

    def clear_logs(self):
        self.log_list.clear()
        self.add_log("Logs cleared.")

    def add_device(self):
        device_id = self.ip_entry.text().strip()
        if not device_id:
            return
        if device_id not in self.devices:
            self.devices.append(device_id)
            self.save_devices()
            self.update_list()
            self.status_label.setText(f"✅ Added {device_id}")
            self.add_log(f"Added device: {device_id}")
        else:
            self.status_label.setText(f"ℹ️ Already exists: {device_id}")
            self.add_log(f"Tried to add existing device: {device_id}")
        self.ip_entry.clear()

    def auto_detect_ip(self):
        self.status_label.setText("🔍 Detecting USB device...")
        QApplication.processEvents() 
        try:
            output = subprocess.check_output([ADB_PATH, "devices"], universal_newlines=True)
            lines = output.strip().split("\n")[1:]
            usb_devices = [line.split()[0] for line in lines if "device" in line and ":" not in line.split()[0]]

            if not usb_devices:
                self.status_label.setText("❌ No USB device detected.")
                self.add_log("No USB device detected for auto IP.")
                return
            if len(usb_devices) > 1:
                self.status_label.setText("❌ Multiple USB devices. Please connect only one.")
                self.add_log("Multiple USB devices detected for auto IP.")
                return
            
            serial = usb_devices[0]
            self.status_label.setText(f"Found {serial}. Setting to TCP/IP mode...")
            QApplication.processEvents()
            
            subprocess.run([ADB_PATH, "-s", serial, "tcpip", "5555"], check=True)
            
            self.status_label.setText(f"Fetching IP address for {serial}...")
            QApplication.processEvents()

            result = subprocess.check_output([ADB_PATH, "-s", serial, "shell", "ip", "addr", "show", "wlan0"], universal_newlines=True)
            ip_address = None
            for line in result.splitlines():
                if "inet" in line:
                    parts = line.strip().split()
                    if len(parts) > 1:
                        ip_address = parts[1].split('/')[0]
                        break
            
            if ip_address:
                full_ip = f"{ip_address}:5555"
                if full_ip not in self.devices:
                    self.devices.append(full_ip)
                    self.save_devices()
                    self.update_list()
                    self.status_label.setText(f"✅ Auto-detected and saved: {full_ip}")
                    self.add_log(f"Auto-detected and saved device: {full_ip}")
                else:
                    self.status_label.setText(f"ℹ️ Already exists: {full_ip}")
                    self.add_log(f"Auto-detect found existing device: {full_ip}")
            else:
                self.status_label.setText("❌ Could not determine IP address.")
                self.add_log("Could not determine IP address during auto-detect.")
        except subprocess.CalledProcessError as e:
            self.status_label.setText(f"❌ ADB command failed: {e}")
            self.add_log(f"ADB command failed during auto-detect: {e}")
        except Exception as e:
            self.status_label.setText(f"❌ Error: {e}")
            self.add_log(f"Error during auto-detect: {e}")

    def connect_all(self):
        errors = []
        for ip in self.devices:
            try:
                proc = subprocess.run([ADB_PATH, "connect", ip], capture_output=True, text=True, timeout=5)
                output = proc.stdout.strip()
                if "connected to" in output or "already connected" in output:
                    self.add_log(f"Connected to {ip}")
                    continue
                else:
                    errors.append(f"{ip}: {output or proc.stderr.strip()}")
                    self.add_log(f"Failed to connect to {ip}: {output or proc.stderr.strip()}")
            except subprocess.TimeoutExpired:
                errors.append(f"{ip}: Connection timed out")
                self.add_log(f"Connection to {ip} timed out")
        
        self.update_list()
        if errors:
            self.status_label.setText("⚠️ Some connections failed.")
            QMessageBox.warning(self, "Connection Errors", "\n".join(errors))
        else:
            self.status_label.setText("✅ All devices connected successfully.")

    def disconnect_all(self):
        subprocess.run([ADB_PATH, "disconnect"], capture_output=True)
        self.update_list()
        self.status_label.setText("🔌 Disconnected all devices.")
        self.add_log("Disconnected all devices.")

    def launch_all(self):
        import time
        for idx, ip in enumerate(self.devices, 1):
            self.launch_device(ip, idx)
            QApplication.processEvents()
            time.sleep(0.5)  # Small delay to avoid window stacking
        self.status_label.setText("📺 Launched screens for all devices.")
        self.add_log("Launched screens for all devices.")
        QMessageBox.information(self, "Multi-Screen", "All scrcpy windows have been launched!")

    # --- Context Menu and Single Device Actions ---

    def show_device_context_menu(self, position):
        item = self.device_list.itemAt(position)
        if not item:
            return
        
        device_id = item.text().split(' ')[1]

        menu = QMenu()
        connect_action = menu.addAction("🔗 Connect")
        disconnect_action = menu.addAction("❌ Disconnect")
        launch_action = menu.addAction("📺 Launch Screen")
        edit_action = menu.addAction("✏️ Edit")
        menu.addSeparator()
        remove_action = menu.addAction("🗑️ Remove")
        remove_all_action = menu.addAction("🗑️ Remove All Devices")
        
        action = menu.exec_(self.device_list.mapToGlobal(position))

        if action == connect_action:
            self.connect_device(device_id)
        elif action == disconnect_action:
            self.disconnect_device(device_id)
        elif action == launch_action:
            self.launch_device(device_id)
        elif action == edit_action:
            self.edit_device(device_id)
        elif action == remove_action:
            self.remove_device(device_id)
        elif action == remove_all_action:
            reply = QMessageBox.question(self, 'Remove All Devices', "Are you sure you want to remove ALL devices?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.devices.clear()
                self.save_devices()
                self.update_list()
                self.status_label.setText("🗑️ Removed all devices.")
                self.add_log("Removed all devices.")

    def connect_device(self, device):
        try:
            proc = subprocess.run([ADB_PATH, "connect", device], capture_output=True, text=True, timeout=5)
            output = proc.stdout.strip()
            if "connected to" in output or "already connected" in output:
                self.status_label.setText(f"✅ Connected to {device}")
                self.add_log(f"Connected to {device}")
            else:
                 self.status_label.setText(f"❌ Failed to connect: {output or proc.stderr.strip()}")
                 self.add_log(f"Failed to connect to {device}: {output or proc.stderr.strip()}")
        except subprocess.TimeoutExpired:
            self.status_label.setText(f"❌ Connection to {device} timed out.")
            self.add_log(f"Connection to {device} timed out.")
        self.update_list()

    def disconnect_device(self, device):
        subprocess.run([ADB_PATH, "disconnect", device], capture_output=True)
        self.status_label.setText(f"🔌 Disconnected {device}")
        self.add_log(f"Disconnected {device}")
        self.update_list()

    def launch_device(self, device, index=None):
        if index is None:
            try:
                index = self.devices.index(device) + 1
            except ValueError:
                self.status_label.setText(f"❌ Device {device} not in list.")
                self.add_log(f"Tried to launch screen for non-existent device: {device}")
                return
        title = f"Phone {index} - {device}"
        command = [SCRCPY_PATH, "-s", device, "--window-title", title]
        subprocess.Popen(command)
        self.status_label.setText(f"📺 Launched screen for {device}")
        self.add_log(f"Launched screen for {device}")

    def remove_device(self, device):
        reply = QMessageBox.question(self, 'Remove Device', f"Are you sure you want to remove {device}?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            if device in self.devices:
                self.devices.remove(device)
                self.save_devices()
                self.update_list()
                self.status_label.setText(f"🗑️ Removed {device}")
                self.add_log(f"Removed device: {device}")

    def edit_device(self, device):
        idx = None
        try:
            idx = self.devices.index(device)
        except ValueError:
            self.status_label.setText(f"❌ Device {device} not in list.")
            self.add_log(f"Tried to edit non-existent device: {device}")
            return
        new_device, ok = QInputDialog.getText(self, "Edit Device", "Edit IP:Port or Serial:", QLineEdit.Normal, device)
        if ok and new_device:
            new_device = new_device.strip()
            if new_device == device:
                self.status_label.setText("ℹ️ No changes made.")
                self.add_log(f"Edit device: no changes made for {device}")
                return
            if new_device in self.devices:
                self.status_label.setText(f"❌ Device {new_device} already exists.")
                self.add_log(f"Edit device failed: {new_device} already exists.")
                return
            self.devices[idx] = new_device
            self.save_devices()
            self.update_list()
            self.status_label.setText(f"✏️ Updated device to {new_device}")
            self.add_log(f"Edited device: {device} → {new_device}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = PhoneController()
    window.show()
    sys.exit(app.exec_())

