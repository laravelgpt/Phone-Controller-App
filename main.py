import sys
import os
import json
import socket
import subprocess
import threading
import time
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QLineEdit,
    QPushButton, QMessageBox, QLabel, QTabWidget, QTextEdit, QGroupBox,
    QComboBox, QSpinBox, QCheckBox, QFileDialog, QProgressBar, QTreeWidget,
    QTreeWidgetItem, QSplitter, QInputDialog, QGridLayout, QScrollArea,
    QMenu, QAction, QDialog, QFormLayout, QSlider
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject, QSize
from PyQt5.QtGui import QIcon, QPixmap
from device_features import DeviceFeatures

CONFIG_FILE = "config.json"
SCRCPY_PATH = os.path.join(os.getcwd(), "scrcpy", "scrcpy.exe")
ADB_PATH = os.path.join(os.getcwd(), "scrcpy", "adb.exe")

class ScreenWindow(QWidget):
    def __init__(self, device_id, title, parent=None):
        super().__init__(parent)
        self.device_id = device_id
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Screen preview (placeholder for actual screen)
        self.screen_label = QLabel()
        self.screen_label.setMinimumSize(320, 640)
        self.screen_label.setStyleSheet("background-color: black;")
        layout.addWidget(self.screen_label)
        
        # Control buttons
        btn_layout = QHBoxLayout()
        
        # Screen controls
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.close_btn = QPushButton("❌ Close")
        self.rotate_btn = QPushButton("🔄 Rotate")
        self.power_btn = QPushButton("⏻ Power")
        self.volume_up_btn = QPushButton("🔊 +")
        self.volume_down_btn = QPushButton("🔈 -")
        self.home_btn = QPushButton("🏠 Home")
        self.back_btn = QPushButton("⬅️ Back")
        self.menu_btn = QPushButton("≡ Menu")
        self.remote_btn = QPushButton("🎮 Remote")
        
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.rotate_btn)
        btn_layout.addWidget(self.power_btn)
        btn_layout.addWidget(self.volume_up_btn)
        btn_layout.addWidget(self.volume_down_btn)
        btn_layout.addWidget(self.home_btn)
        btn_layout.addWidget(self.back_btn)
        btn_layout.addWidget(self.menu_btn)
        btn_layout.addWidget(self.remote_btn)
        btn_layout.addWidget(self.close_btn)
        
        layout.addLayout(btn_layout)
        
        # Brightness control
        brightness_layout = QHBoxLayout()
        brightness_layout.addWidget(QLabel("Brightness:"))
        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(0, 255)
        self.brightness_slider.setValue(128)
        brightness_layout.addWidget(self.brightness_slider)
        layout.addLayout(brightness_layout)
        
        self.setLayout(layout)
        
        # Connect signals
        self.refresh_btn.clicked.connect(self.refresh_screen)
        self.close_btn.clicked.connect(self.close_screen)
        self.rotate_btn.clicked.connect(self.rotate_screen)
        self.power_btn.clicked.connect(self.toggle_power)
        self.volume_up_btn.clicked.connect(self.volume_up)
        self.volume_down_btn.clicked.connect(self.volume_down)
        self.home_btn.clicked.connect(self.press_home)
        self.back_btn.clicked.connect(self.press_back)
        self.menu_btn.clicked.connect(self.press_menu)
        self.remote_btn.clicked.connect(self.show_remote_control)
        self.brightness_slider.valueChanged.connect(self.set_brightness)
        
        # Start screen mirroring
        self.start_mirroring()

    def start_mirroring(self):
        try:
            # Launch scrcpy with corrected options
            self.scrcpy_process = subprocess.Popen([
                SCRCPY_PATH,
                "-s", self.device_id,
                "--window-title", self.windowTitle(),
                "--stay-awake",
                "--no-audio",
                "--max-size", "800",
                "--bit-rate", "2M",
                "--display-buffer", "50",
                "--max-fps", "30",
                "--lock-video-orientation", "0",
                "--window-x", "100",
                "--window-y", "100",
                "--window-width", "800",
                "--window-height", "600"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to start screen mirroring: {str(e)}")

    def show_remote_control(self):
        dialog = RemoteControlDialog(self.device_id, self)
        dialog.show()

    def refresh_screen(self):
        if hasattr(self, 'scrcpy_process'):
            self.scrcpy_process.terminate()
            self.start_mirroring()

    def rotate_screen(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "content", "insert", "--uri", "content://settings/system",
                "--bind", "name:s:user_rotation", "--bind", "value:i:1"
            ])
            self.refresh_screen()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to rotate screen: {str(e)}")

    def toggle_power(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_POWER"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to toggle power: {str(e)}")

    def volume_up(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_VOLUME_UP"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to increase volume: {str(e)}")

    def volume_down(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_VOLUME_DOWN"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to decrease volume: {str(e)}")

    def press_home(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_HOME"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to press home: {str(e)}")

    def press_back(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_BACK"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to press back: {str(e)}")

    def press_menu(self):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", "KEYCODE_MENU"
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to press menu: {str(e)}")

    def set_brightness(self, value):
        try:
            # Convert slider value (0-255) to percentage (0-100)
            percentage = int((value / 255) * 100)
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "settings", "put", "system", "screen_brightness", str(value)
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to set brightness: {str(e)}")

    def close_screen(self):
        if hasattr(self, 'scrcpy_process'):
            self.scrcpy_process.terminate()
        self.close()

    def closeEvent(self, event):
        if hasattr(self, 'scrcpy_process'):
            self.scrcpy_process.terminate()
        event.accept()

class ScreenManager:
    def __init__(self):
        self.screens = {}
        self.grid_layout = None

    def create_screen(self, device_id, title):
        if device_id not in self.screens:
            screen = ScreenWindow(device_id, title)
            self.screens[device_id] = screen
            return screen
        return self.screens[device_id]

    def close_screen(self, device_id):
        if device_id in self.screens:
            self.screens[device_id].close()
            del self.screens[device_id]

    def close_all_screens(self):
        for screen in list(self.screens.values()):
            screen.close()
        self.screens.clear()

class DeviceLogger(QObject):
    log_signal = pyqtSignal(str, str)  # device_id, message

    def __init__(self, device_id):
        super().__init__()
        self.device_id = device_id
        self.log_file = f"logs/{device_id.replace(':', '_')}.log"
        os.makedirs("logs", exist_ok=True)

    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.log_signal.emit(self.device_id, log_message)
        with open(self.log_file, "a") as f:
            f.write(log_message + "\n")

class DeviceManager:
    def __init__(self):
        self.devices = {}
        self.loggers = {}

    def add_device(self, device_id):
        if device_id not in self.devices:
            self.devices[device_id] = {
                "status": "disconnected",
                "info": {},
                "last_seen": None
            }
            self.loggers[device_id] = DeviceLogger(device_id)

    def get_device_info(self, device_id):
        try:
            info = subprocess.check_output(
                [ADB_PATH, "-s", device_id, "shell", "getprop"],
                universal_newlines=True
            )
            return self._parse_device_info(info)
        except Exception as e:
            return {"error": str(e)}

    def _parse_device_info(self, info):
        props = {}
        for line in info.split("\n"):
            if "[" in line and "]" in line:
                key, value = line.split(": ", 1)
                props[key.strip("[]")] = value.strip("[]")
        return props

class IPEditDialog(QDialog):
    def __init__(self, current_ip="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit IP Address")
        self.current_ip = current_ip
        self.init_ui()

    def init_ui(self):
        layout = QFormLayout()
        
        # IP Input
        self.ip_input = QLineEdit(self.current_ip)
        self.ip_input.setPlaceholderText("Enter IP:Port (e.g., 192.168.1.100:5555)")
        layout.addRow("IP Address:", self.ip_input)
        
        # Port Input (optional)
        self.port_input = QLineEdit("5555")
        self.port_input.setPlaceholderText("Port (default: 5555)")
        layout.addRow("Port:", self.port_input)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addRow("", btn_layout)
        
        self.setLayout(layout)
        
        # Connect signals
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        
        # If editing existing IP, parse it
        if self.current_ip:
            try:
                ip, port = self.current_ip.split(":")
                self.ip_input.setText(ip)
                self.port_input.setText(port)
            except:
                pass

    def get_ip(self):
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()
        if ip and port:
            return f"{ip}:{port}"
        return ip

class RemoteControlDialog(QDialog):
    def __init__(self, device_id, parent=None):
        super().__init__(parent)
        self.device_id = device_id
        self.setWindowTitle(f"Remote Control - {device_id}")
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Control buttons
        controls_layout = QGridLayout()
        
        # Navigation controls
        up_btn = QPushButton("⬆️")
        left_btn = QPushButton("⬅️")
        right_btn = QPushButton("➡️")
        down_btn = QPushButton("⬇️")
        
        controls_layout.addWidget(up_btn, 0, 1)
        controls_layout.addWidget(left_btn, 1, 0)
        controls_layout.addWidget(right_btn, 1, 2)
        controls_layout.addWidget(down_btn, 2, 1)
        
        # Action buttons
        action_layout = QHBoxLayout()
        self.home_btn = QPushButton("🏠 Home")
        self.back_btn = QPushButton("⬅️ Back")
        self.menu_btn = QPushButton("≡ Menu")
        self.power_btn = QPushButton("⏻ Power")
        action_layout.addWidget(self.home_btn)
        action_layout.addWidget(self.back_btn)
        action_layout.addWidget(self.menu_btn)
        action_layout.addWidget(self.power_btn)
        
        # Volume controls
        volume_layout = QHBoxLayout()
        self.volume_up_btn = QPushButton("🔊 +")
        self.volume_down_btn = QPushButton("🔈 -")
        self.mute_btn = QPushButton("🔇 Mute")
        volume_layout.addWidget(self.volume_up_btn)
        volume_layout.addWidget(self.volume_down_btn)
        volume_layout.addWidget(self.mute_btn)
        
        # Media controls
        media_layout = QHBoxLayout()
        self.play_btn = QPushButton("▶️ Play")
        self.pause_btn = QPushButton("⏸️ Pause")
        self.next_btn = QPushButton("⏭️ Next")
        self.prev_btn = QPushButton("⏮️ Prev")
        media_layout.addWidget(self.play_btn)
        media_layout.addWidget(self.pause_btn)
        media_layout.addWidget(self.prev_btn)
        media_layout.addWidget(self.next_btn)
        
        # Add layouts
        layout.addLayout(controls_layout)
        layout.addLayout(action_layout)
        layout.addLayout(volume_layout)
        layout.addLayout(media_layout)
        
        # Connect signals
        self.home_btn.clicked.connect(self.press_home)
        self.back_btn.clicked.connect(self.press_back)
        self.menu_btn.clicked.connect(self.press_menu)
        self.power_btn.clicked.connect(self.toggle_power)
        self.volume_up_btn.clicked.connect(self.volume_up)
        self.volume_down_btn.clicked.connect(self.volume_down)
        self.mute_btn.clicked.connect(self.toggle_mute)
        self.play_btn.clicked.connect(self.media_play)
        self.pause_btn.clicked.connect(self.media_pause)
        self.next_btn.clicked.connect(self.media_next)
        self.prev_btn.clicked.connect(self.media_previous)
        
        # Connect navigation buttons
        up_btn.clicked.connect(lambda: self.send_keyevent("KEYCODE_DPAD_UP"))
        down_btn.clicked.connect(lambda: self.send_keyevent("KEYCODE_DPAD_DOWN"))
        left_btn.clicked.connect(lambda: self.send_keyevent("KEYCODE_DPAD_LEFT"))
        right_btn.clicked.connect(lambda: self.send_keyevent("KEYCODE_DPAD_RIGHT"))
        
        self.setLayout(layout)

    def press_home(self):
        self.send_keyevent("KEYCODE_HOME")

    def press_back(self):
        self.send_keyevent("KEYCODE_BACK")

    def press_menu(self):
        self.send_keyevent("KEYCODE_MENU")

    def toggle_power(self):
        self.send_keyevent("KEYCODE_POWER")

    def volume_up(self):
        self.send_keyevent("KEYCODE_VOLUME_UP")

    def volume_down(self):
        self.send_keyevent("KEYCODE_VOLUME_DOWN")

    def toggle_mute(self):
        self.send_keyevent("KEYCODE_VOLUME_MUTE")

    def media_play(self):
        self.send_keyevent("KEYCODE_MEDIA_PLAY")

    def media_pause(self):
        self.send_keyevent("KEYCODE_MEDIA_PAUSE")

    def media_next(self):
        self.send_keyevent("KEYCODE_MEDIA_NEXT")

    def media_previous(self):
        self.send_keyevent("KEYCODE_MEDIA_PREVIOUS")

    def send_keyevent(self, keycode):
        try:
            subprocess.run([
                ADB_PATH, "-s", self.device_id, "shell",
                "input", "keyevent", keycode
            ])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to send keyevent: {str(e)}")

class MRCController(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MRC - Multi-Phone Remote Controller")
        self.setGeometry(200, 100, 1200, 800)
        self.device_manager = DeviceManager()
        self.device_features = DeviceFeatures(ADB_PATH)
        self.screen_manager = ScreenManager()
        self.load_devices()
        self.init_ui()
        self.setup_timers()
        self.setup_signals()

    def setup_signals(self):
        self.device_features.log_signal.connect(self.on_device_log)
        self.device_features.gps_update.connect(self.on_gps_update)
        self.device_features.clipboard_update.connect(self.on_clipboard_update)
        self.device_features.notification_update.connect(self.on_notification_update)

    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # Device Management Section
        device_group = QGroupBox("Device Management")
        device_layout = QVBoxLayout()
        
        # IP Entry and Buttons
        ip_layout = QHBoxLayout()
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("Enter IP:Port or Device Serial")
        ip_layout.addWidget(self.ip_entry)

        self.add_btn = QPushButton("➕ Add")
        self.auto_ip_btn = QPushButton("🔍 Auto Detect IP")
        self.edit_btn = QPushButton("✏️ Edit")
        self.delete_btn = QPushButton("🗑️ Delete")
        ip_layout.addWidget(self.add_btn)
        ip_layout.addWidget(self.auto_ip_btn)
        ip_layout.addWidget(self.edit_btn)
        ip_layout.addWidget(self.delete_btn)
        device_layout.addLayout(ip_layout)

        # Device List with Context Menu
        self.device_list = QListWidget()
        self.device_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.device_list.customContextMenuRequested.connect(self.show_context_menu)
        device_layout.addWidget(self.device_list)

        # Connection Buttons
        conn_layout = QHBoxLayout()
        self.connect_btn = QPushButton("🔗 Connect All")
        self.disconnect_btn = QPushButton("❌ Disconnect All")
        self.connect_selected_btn = QPushButton("🔗 Connect Selected")
        self.disconnect_selected_btn = QPushButton("❌ Disconnect Selected")
        conn_layout.addWidget(self.connect_btn)
        conn_layout.addWidget(self.disconnect_btn)
        conn_layout.addWidget(self.connect_selected_btn)
        conn_layout.addWidget(self.disconnect_selected_btn)
        device_layout.addLayout(conn_layout)

        # Screen Control Buttons
        screen_layout = QHBoxLayout()
        self.launch_btn = QPushButton("📺 Launch Screens")
        self.close_screens_btn = QPushButton("📺 Close Screens")
        self.launch_selected_btn = QPushButton("📺 Launch Selected")
        self.refresh_btn = QPushButton("🔄 Refresh Devices")
        screen_layout.addWidget(self.launch_btn)
        screen_layout.addWidget(self.close_screens_btn)
        screen_layout.addWidget(self.launch_selected_btn)
        screen_layout.addWidget(self.refresh_btn)
        device_layout.addLayout(screen_layout)

        device_group.setLayout(device_layout)
        main_layout.addWidget(device_group)

        # Tab Widget for Advanced Features
        self.tabs = QTabWidget()
        
        # Device Info Tab
        info_tab = QWidget()
        info_layout = QVBoxLayout()
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        info_tab.setLayout(info_layout)
        self.tabs.addTab(info_tab, "Device Info")

        # GPS Tab
        gps_tab = QWidget()
        gps_layout = QVBoxLayout()
        self.gps_text = QTextEdit()
        self.gps_text.setReadOnly(True)
        gps_controls = QHBoxLayout()
        self.start_gps_btn = QPushButton("Start GPS Logging")
        self.stop_gps_btn = QPushButton("Stop GPS Logging")
        gps_controls.addWidget(self.start_gps_btn)
        gps_controls.addWidget(self.stop_gps_btn)
        gps_layout.addLayout(gps_controls)
        gps_layout.addWidget(self.gps_text)
        gps_tab.setLayout(gps_layout)
        self.tabs.addTab(gps_tab, "GPS")

        # Contacts Tab
        contacts_tab = QWidget()
        contacts_layout = QVBoxLayout()
        self.contacts_tree = QTreeWidget()
        self.contacts_tree.setHeaderLabels(["Name", "Number", "Email"])
        contacts_layout.addWidget(self.contacts_tree)
        contacts_tab.setLayout(contacts_layout)
        self.tabs.addTab(contacts_tab, "Contacts")

        # SMS Tab
        sms_tab = QWidget()
        sms_layout = QVBoxLayout()
        self.sms_tree = QTreeWidget()
        self.sms_tree.setHeaderLabels(["Number", "Message", "Date"])
        sms_controls = QHBoxLayout()
        self.send_sms_btn = QPushButton("Send SMS")
        self.refresh_sms_btn = QPushButton("Refresh")
        sms_controls.addWidget(self.send_sms_btn)
        sms_controls.addWidget(self.refresh_sms_btn)
        sms_layout.addLayout(sms_controls)
        sms_layout.addWidget(self.sms_tree)
        sms_tab.setLayout(sms_layout)
        self.tabs.addTab(sms_tab, "SMS")

        # Call Logs Tab
        calls_tab = QWidget()
        calls_layout = QVBoxLayout()
        self.calls_tree = QTreeWidget()
        self.calls_tree.setHeaderLabels(["Number", "Type", "Date", "Duration"])
        calls_layout.addWidget(self.calls_tree)
        calls_tab.setLayout(calls_layout)
        self.tabs.addTab(calls_tab, "Call Logs")

        # Apps Tab
        apps_tab = QWidget()
        apps_layout = QVBoxLayout()
        self.apps_tree = QTreeWidget()
        self.apps_tree.setHeaderLabels(["Package", "Path"])
        apps_controls = QHBoxLayout()
        self.refresh_apps_btn = QPushButton("Refresh Apps")
        self.view_perms_btn = QPushButton("View Permissions")
        apps_controls.addWidget(self.refresh_apps_btn)
        apps_controls.addWidget(self.view_perms_btn)
        apps_layout.addLayout(apps_controls)
        apps_layout.addWidget(self.apps_tree)
        apps_tab.setLayout(apps_layout)
        self.tabs.addTab(apps_tab, "Apps")

        # File Explorer Tab
        files_tab = QWidget()
        files_layout = QVBoxLayout()
        self.files_tree = QTreeWidget()
        self.files_tree.setHeaderLabels(["Name", "Size", "Date"])
        files_controls = QHBoxLayout()
        self.refresh_files_btn = QPushButton("Refresh")
        self.upload_btn = QPushButton("Upload")
        self.download_btn = QPushButton("Download")
        files_controls.addWidget(self.refresh_files_btn)
        files_controls.addWidget(self.upload_btn)
        files_controls.addWidget(self.download_btn)
        files_layout.addLayout(files_controls)
        files_layout.addWidget(self.files_tree)
        files_tab.setLayout(files_layout)
        self.tabs.addTab(files_tab, "Files")

        # Logs Tab
        logs_tab = QWidget()
        logs_layout = QVBoxLayout()
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        logs_layout.addWidget(self.logs_text)
        logs_tab.setLayout(logs_layout)
        self.tabs.addTab(logs_tab, "Logs")

        # Shell Tab
        shell_tab = QWidget()
        shell_layout = QVBoxLayout()
        self.shell_input = QLineEdit()
        self.shell_input.setPlaceholderText("Enter shell command...")
        self.shell_output = QTextEdit()
        self.shell_output.setReadOnly(True)
        shell_layout.addWidget(self.shell_input)
        shell_layout.addWidget(self.shell_output)
        shell_tab.setLayout(shell_layout)
        self.tabs.addTab(shell_tab, "Shell")

        main_layout.addWidget(self.tabs)

        # Status Bar
        self.status_label = QLabel("")
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)
        self.update_list()

        # Connect signals
        self.add_btn.clicked.connect(self.add_ip)
        self.auto_ip_btn.clicked.connect(self.auto_detect_ip)
        self.connect_btn.clicked.connect(self.connect_all)
        self.disconnect_btn.clicked.connect(self.disconnect_all)
        self.launch_btn.clicked.connect(self.launch_all)
        self.close_screens_btn.clicked.connect(self.close_all_screens)
        self.refresh_btn.clicked.connect(self.refresh_connected_devices)
        self.device_list.itemSelectionChanged.connect(self.on_device_selected)
        self.shell_input.returnPressed.connect(self.execute_shell_command)
        
        # New feature signals
        self.start_gps_btn.clicked.connect(self.start_gps_logging)
        self.stop_gps_btn.clicked.connect(self.stop_gps_logging)
        self.send_sms_btn.clicked.connect(self.show_send_sms_dialog)
        self.refresh_sms_btn.clicked.connect(self.refresh_sms)
        self.refresh_apps_btn.clicked.connect(self.refresh_apps)
        self.view_perms_btn.clicked.connect(self.view_app_permissions)
        self.refresh_files_btn.clicked.connect(self.refresh_files)
        self.upload_btn.clicked.connect(self.upload_file)
        self.download_btn.clicked.connect(self.download_file)
        self.device_list.itemDoubleClicked.connect(self.on_device_double_clicked)
        self.edit_btn.clicked.connect(self.edit_selected_ip)
        self.delete_btn.clicked.connect(self.delete_selected_ip)
        self.connect_selected_btn.clicked.connect(self.connect_selected)
        self.disconnect_selected_btn.clicked.connect(self.disconnect_selected)
        self.launch_selected_btn.clicked.connect(self.launch_selected)

    def setup_timers(self):
        # Refresh device info every 5 seconds
        self.info_timer = QTimer()
        self.info_timer.timeout.connect(self.update_device_info)
        self.info_timer.start(5000)

    def load_devices(self):
        try:
            with open(CONFIG_FILE, "r") as f:
                devices = json.load(f)["devices"]
                for device in devices:
                    self.device_manager.add_device(device)
        except:
            pass

    def save_devices(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"devices": list(self.device_manager.devices.keys())}, f, indent=4)

    def update_list(self):
        self.device_list.clear()
        for device_id in self.device_manager.devices:
            status = self.device_manager.devices[device_id]["status"]
            self.device_list.addItem(f"{device_id} [{status}]")

    def is_valid_ip(self, ip_port):
        try:
            ip = ip_port.split(":")[0]
            socket.gethostbyname(ip)
            return True
        except socket.error:
            return False

    def add_ip(self):
        ip = self.ip_entry.text().strip()
        if ip and self.is_valid_ip(ip):
            self.device_manager.add_device(ip)
            self.save_devices()
            self.update_list()
            self.status_label.setText(f"✅ Added {ip}")
        else:
            self.status_label.setText(f"❌ Invalid IP or Host: {ip}")
        self.ip_entry.clear()

    def auto_detect_ip(self):
        try:
            subprocess.call([ADB_PATH, "tcpip", "5555"], shell=True)
            result = subprocess.check_output([ADB_PATH, "shell", "ip route"], universal_newlines=True)
            parts = result.strip().split()
            if parts:
                ip = parts[2].strip()
                full_ip = f"{ip}:5555"
                if full_ip not in self.device_manager.devices:
                    self.device_manager.add_device(full_ip)
                    self.save_devices()
                    self.update_list()
                    self.status_label.setText(f"✅ Auto-detected and saved: {full_ip}")
                else:
                    self.status_label.setText(f"ℹ️ Already exists: {full_ip}")
            else:
                self.status_label.setText("❌ Could not parse IP route.")
        except Exception as e:
            self.status_label.setText(f"❌ ADB or IP fetch error: {e}")

    def connect_all(self):
        errors = []
        for device_id in self.device_manager.devices:
            if self.is_valid_ip(device_id):
                result = os.popen(f'"{ADB_PATH}" connect {device_id}').read()
                if "connected" in result or "already connected" in result:
                    self.device_manager.devices[device_id]["status"] = "connected"
                    self.device_manager.loggers[device_id].log(f"Device connected: {result.strip()}")
                else:
                    errors.append(f"{device_id}: {result.strip()}")
            else:
                errors.append(f"Invalid: {device_id}")
        
        self.update_list()
        if errors:
            self.status_label.setText("⚠️ Some connections failed.")
            QMessageBox.warning(self, "Connection Errors", "\n".join(errors))
        else:
            self.status_label.setText("✅ All devices connected.")

    def disconnect_all(self):
        os.popen(f'"{ADB_PATH}" disconnect').read()
        for device_id in self.device_manager.devices:
            self.device_manager.devices[device_id]["status"] = "disconnected"
            self.device_manager.loggers[device_id].log("Device disconnected")
        self.update_list()
        self.status_label.setText("🔌 Disconnected all devices.")

    def launch_all(self):
        # Close existing screens first
        self.screen_manager.close_all_screens()
        
        # Calculate grid layout
        device_count = len(self.device_manager.devices)
        if device_count == 0:
            return
            
        # Create a grid layout for screens
        grid_cols = min(3, device_count)  # Max 3 columns
        grid_rows = (device_count + grid_cols - 1) // grid_cols
        
        # Launch screens with grid positioning
        for idx, device_id in enumerate(self.device_manager.devices):
            title = f"Phone {idx + 1} - {device_id}"
            screen = self.screen_manager.create_screen(device_id, title)
            
            # Calculate position
            row = idx // grid_cols
            col = idx % grid_cols
            
            # Position the window
            screen_width = 800
            screen_height = 600
            screen.setGeometry(
                100 + col * (screen_width + 20),  # X position with 20px gap
                100 + row * (screen_height + 20),  # Y position with 20px gap
                screen_width,
                screen_height
            )
            screen.show()
        
        self.status_label.setText("📺 Launched all connected devices.")

    def launch_single_screen(self, device_id):
        title = f"Phone - {device_id}"
        screen = self.screen_manager.create_screen(device_id, title)
        screen.setGeometry(100, 100, 800, 600)
        screen.show()
        self.status_label.setText(f"📺 Launched screen for {device_id}")

    def close_all_screens(self):
        self.screen_manager.close_all_screens()
        self.status_label.setText("📺 Closed all screens")

    def refresh_connected_devices(self):
        try:
            output = subprocess.check_output([ADB_PATH, "devices"], universal_newlines=True)
            lines = output.strip().split("\n")[1:]
            connected = [line.split()[0] for line in lines if "device" in line and "offline" not in line]
            
            # Update device statuses
            for device_id in self.device_manager.devices:
                if device_id in connected:
                    self.device_manager.devices[device_id]["status"] = "connected"
                else:
                    self.device_manager.devices[device_id]["status"] = "disconnected"
            
            self.update_list()
            self.status_label.setText(f"🔄 Connected: {', '.join(connected) if connected else 'None'}")
            QMessageBox.information(self, "Connected Devices", "\n".join(connected) if connected else "No connected devices.")
        except Exception as e:
            self.status_label.setText(f"❌ Refresh failed: {e}")

    def on_device_selected(self):
        selected_items = self.device_list.selectedItems()
        if selected_items:
            device_id = selected_items[0].text().split(" [")[0]
            self.update_device_info(device_id)

    def update_device_info(self, device_id=None):
        if not device_id:
            selected_items = self.device_list.selectedItems()
            if not selected_items:
                return
            device_id = selected_items[0].text().split(" [")[0]

        if device_id in self.device_manager.devices:
            info = self.device_manager.get_device_info(device_id)
            self.info_text.setText(json.dumps(info, indent=2))

    def execute_shell_command(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return

        device_id = selected_items[0].text().split(" [")[0]
        command = self.shell_input.text()
        
        try:
            result = subprocess.check_output(
                [ADB_PATH, "-s", device_id, "shell", command],
                universal_newlines=True
            )
            self.shell_output.append(f"$ {command}\n{result}")
            self.device_manager.loggers[device_id].log(f"Shell command executed: {command}")
        except Exception as e:
            self.shell_output.append(f"$ {command}\nError: {str(e)}")
            self.device_manager.loggers[device_id].log(f"Shell command failed: {command} - {str(e)}")
        
        self.shell_input.clear()

    def on_device_log(self, device_id, message):
        self.logs_text.append(f"[{device_id}] {message}")

    def on_gps_update(self, device_id, gps_data):
        self.gps_text.append(f"[{device_id}] {json.dumps(gps_data, indent=2)}")

    def on_clipboard_update(self, device_id, content):
        self.logs_text.append(f"[{device_id}] Clipboard: {content}")

    def on_notification_update(self, device_id, notification):
        self.logs_text.append(f"[{device_id}] Notification: {json.dumps(notification, indent=2)}")

    def start_gps_logging(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        threading.Thread(
            target=self.device_features.start_gps_logging,
            args=(device_id,),
            daemon=True
        ).start()

    def stop_gps_logging(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        self.device_features.stop_gps_logging(device_id)

    def show_send_sms_dialog(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        number, ok = QInputDialog.getText(self, "Send SMS", "Enter phone number:")
        if ok and number:
            message, ok = QInputDialog.getMultiLineText(self, "Send SMS", "Enter message:")
            if ok and message:
                self.device_features.send_sms(device_id, number, message)

    def refresh_sms(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        sms_logs = self.device_features.get_sms_logs(device_id)
        
        self.sms_tree.clear()
        for sms in sms_logs:
            item = QTreeWidgetItem([
                sms.get('address', ''),
                sms.get('body', ''),
                sms.get('date', '')
            ])
            self.sms_tree.addTopLevelItem(item)

    def refresh_apps(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        apps = self.device_features.get_installed_apps(device_id)
        
        self.apps_tree.clear()
        for app in apps:
            item = QTreeWidgetItem([
                app.get('package', ''),
                app.get('path', '')
            ])
            self.apps_tree.addTopLevelItem(item)

    def view_app_permissions(self):
        selected_items = self.apps_tree.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select an app first")
            return
        
        device_items = self.device_list.selectedItems()
        if not device_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return
        
        device_id = device_items[0].text().split(" [")[0]
        package_name = selected_items[0].text(0)
        
        permissions = self.device_features.get_app_permissions(device_id, package_name)
        QMessageBox.information(self, f"Permissions for {package_name}", "\n".join(permissions))

    def refresh_files(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        files = self.device_features.list_files(device_id)
        
        self.files_tree.clear()
        for file in files:
            item = QTreeWidgetItem([
                file.get('name', ''),
                file.get('size', ''),
                file.get('date', '')
            ])
            self.files_tree.addTopLevelItem(item)

    def upload_file(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        local_path, _ = QFileDialog.getOpenFileName(self, "Select file to upload")
        if local_path:
            remote_path = f"/sdcard/{os.path.basename(local_path)}"
            self.device_features.upload_file(device_id, local_path, remote_path)

    def download_file(self):
        selected_items = self.files_tree.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a file first")
            return
        
        device_items = self.device_list.selectedItems()
        if not device_items:
            QMessageBox.warning(self, "Error", "Please select a device first")
            return
        
        device_id = device_items[0].text().split(" [")[0]
        remote_path = selected_items[0].text(0)
        local_path, _ = QFileDialog.getSaveFileName(self, "Save file as")
        if local_path:
            self.device_features.download_file(device_id, remote_path, local_path)

    def on_device_double_clicked(self, item):
        device_id = item.text().split(" [")[0]
        self.launch_single_screen(device_id)

    def show_context_menu(self, position):
        menu = QMenu()
        
        # Get the item at the clicked position
        item = self.device_list.itemAt(position)
        if item:
            # Add actions to the menu
            edit_action = QAction("Edit IP", self)
            delete_action = QAction("Delete IP", self)
            connect_action = QAction("Connect", self)
            disconnect_action = QAction("Disconnect", self)
            launch_action = QAction("Launch Screen", self)
            
            menu.addAction(edit_action)
            menu.addAction(delete_action)
            menu.addSeparator()
            menu.addAction(connect_action)
            menu.addAction(disconnect_action)
            menu.addSeparator()
            menu.addAction(launch_action)
            
            # Connect actions
            edit_action.triggered.connect(self.edit_selected_ip)
            delete_action.triggered.connect(self.delete_selected_ip)
            connect_action.triggered.connect(self.connect_selected)
            disconnect_action.triggered.connect(self.disconnect_selected)
            launch_action.triggered.connect(lambda: self.launch_single_screen(item.text().split(" [")[0]))
            
            menu.exec_(self.device_list.mapToGlobal(position))

    def edit_selected_ip(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device to edit")
            return
        
        current_ip = selected_items[0].text().split(" [")[0]
        dialog = IPEditDialog(current_ip, self)
        if dialog.exec_() == QDialog.Accepted:
            new_ip = dialog.get_ip()
            if new_ip and self.is_valid_ip(new_ip):
                # Update the device in the manager
                self.device_manager.update_device(current_ip, new_ip)
                self.save_devices()
                self.update_list()
                self.status_label.setText(f"✅ Updated IP: {current_ip} → {new_ip}")
            else:
                self.status_label.setText(f"❌ Invalid IP format: {new_ip}")

    def delete_selected_ip(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a device to delete")
            return
        
        device_id = selected_items[0].text().split(" [")[0]
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete {device_id}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.device_manager.remove_device(device_id)
            self.save_devices()
            self.update_list()
            self.status_label.setText(f"🗑️ Deleted device: {device_id}")

    def connect_selected(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select devices to connect")
            return
        
        errors = []
        for item in selected_items:
            device_id = item.text().split(" [")[0]
            if self.is_valid_ip(device_id):
                result = os.popen(f'"{ADB_PATH}" connect {device_id}').read()
                if "connected" in result or "already connected" in result:
                    self.device_manager.devices[device_id]["status"] = "connected"
                    self.device_manager.loggers[device_id].log(f"Device connected: {result.strip()}")
                else:
                    errors.append(f"{device_id}: {result.strip()}")
            else:
                errors.append(f"Invalid: {device_id}")
        
        self.update_list()
        if errors:
            self.status_label.setText("⚠️ Some connections failed.")
            QMessageBox.warning(self, "Connection Errors", "\n".join(errors))
        else:
            self.status_label.setText("✅ Selected devices connected.")

    def disconnect_selected(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select devices to disconnect")
            return
        
        for item in selected_items:
            device_id = item.text().split(" [")[0]
            os.popen(f'"{ADB_PATH}" disconnect {device_id}').read()
            self.device_manager.devices[device_id]["status"] = "disconnected"
            self.device_manager.loggers[device_id].log("Device disconnected")
        
        self.update_list()
        self.status_label.setText("🔌 Disconnected selected devices.")

    def launch_selected(self):
        selected_items = self.device_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select devices to launch")
            return
        
        # Close existing screens for selected devices
        for item in selected_items:
            device_id = item.text().split(" [")[0]
            self.screen_manager.close_screen(device_id)
        
        # Calculate grid layout for selected devices
        device_count = len(selected_items)
        grid_cols = min(3, device_count)
        grid_rows = (device_count + grid_cols - 1) // grid_cols
        
        # Launch screens with grid positioning
        for idx, item in enumerate(selected_items):
            device_id = item.text().split(" [")[0]
            title = f"Phone {idx + 1} - {device_id}"
            screen = self.screen_manager.create_screen(device_id, title)
            
            # Calculate position
            row = idx // grid_cols
            col = idx % grid_cols
            
            # Position the window
            screen_width = 800
            screen_height = 600
            screen.setGeometry(
                100 + col * (screen_width + 20),
                100 + row * (screen_height + 20),
                screen_width,
                screen_height
            )
            screen.show()
        
        self.status_label.setText("📺 Launched selected devices.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MRCController()
    window.show()
    sys.exit(app.exec_())
