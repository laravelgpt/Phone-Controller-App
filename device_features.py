import os
import json
import time
import subprocess
from datetime import datetime
from PyQt5.QtCore import QObject, pyqtSignal

class DeviceFeatures(QObject):
    log_signal = pyqtSignal(str, str)  # device_id, message
    gps_update = pyqtSignal(str, dict)  # device_id, gps_data
    clipboard_update = pyqtSignal(str, str)  # device_id, content
    notification_update = pyqtSignal(str, dict)  # device_id, notification_data

    def __init__(self, adb_path):
        super().__init__()
        self.adb_path = adb_path
        self.recording_processes = {}
        self.gps_logging = {}
        self.clipboard_monitoring = {}
        self.notification_monitoring = {}

    def get_gps_location(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "dumpsys", "location"],
                universal_newlines=True
            )
            # Parse GPS data from dumpsys output
            gps_data = self._parse_gps_data(result)
            self.log_signal.emit(device_id, f"GPS Location: {json.dumps(gps_data)}")
            self.gps_update.emit(device_id, gps_data)
            return gps_data
        except Exception as e:
            self.log_signal.emit(device_id, f"GPS Error: {str(e)}")
            return None

    def _parse_gps_data(self, output):
        gps_data = {}
        for line in output.split('\n'):
            if 'Location[' in line:
                parts = line.split(' ')
                for part in parts:
                    if '=' in part:
                        key, value = part.split('=')
                        gps_data[key] = value
        return gps_data

    def start_gps_logging(self, device_id, interval=60):
        if device_id not in self.gps_logging:
            self.gps_logging[device_id] = True
            self.log_signal.emit(device_id, f"Started GPS logging (interval: {interval}s)")
            while self.gps_logging.get(device_id):
                self.get_gps_location(device_id)
                time.sleep(interval)

    def stop_gps_logging(self, device_id):
        self.gps_logging[device_id] = False
        self.log_signal.emit(device_id, "Stopped GPS logging")

    def start_microphone_recording(self, device_id, duration=None):
        try:
            output_file = f"recordings/{device_id.replace(':', '_')}_{int(time.time())}.mp3"
            os.makedirs("recordings", exist_ok=True)
            
            cmd = [
                self.adb_path, "-s", device_id, "shell",
                "am", "start", "-n", "com.android.soundrecorder/.SoundRecorder"
            ]
            subprocess.run(cmd)
            
            if duration:
                time.sleep(duration)
                self.stop_microphone_recording(device_id)
            
            self.log_signal.emit(device_id, f"Started recording to {output_file}")
            return output_file
        except Exception as e:
            self.log_signal.emit(device_id, f"Recording Error: {str(e)}")
            return None

    def stop_microphone_recording(self, device_id):
        try:
            subprocess.run([
                self.adb_path, "-s", device_id, "shell",
                "am", "force-stop", "com.android.soundrecorder"
            ])
            self.log_signal.emit(device_id, "Stopped recording")
        except Exception as e:
            self.log_signal.emit(device_id, f"Stop Recording Error: {str(e)}")

    def get_contacts(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "content", "query", 
                 "--uri", "content://contacts/phones"],
                universal_newlines=True
            )
            contacts = self._parse_contacts(result)
            self.log_signal.emit(device_id, f"Retrieved {len(contacts)} contacts")
            return contacts
        except Exception as e:
            self.log_signal.emit(device_id, f"Contacts Error: {str(e)}")
            return []

    def _parse_contacts(self, output):
        contacts = []
        for line in output.split('\n'):
            if 'Row' in line:
                contact = {}
                for part in line.split(','):
                    if '=' in part:
                        key, value = part.split('=')
                        contact[key.strip()] = value.strip()
                contacts.append(contact)
        return contacts

    def get_sms_logs(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "content", "query",
                 "--uri", "content://sms"],
                universal_newlines=True
            )
            sms_logs = self._parse_sms_logs(result)
            self.log_signal.emit(device_id, f"Retrieved {len(sms_logs)} SMS logs")
            return sms_logs
        except Exception as e:
            self.log_signal.emit(device_id, f"SMS Logs Error: {str(e)}")
            return []

    def _parse_sms_logs(self, output):
        sms_logs = []
        for line in output.split('\n'):
            if 'Row' in line:
                sms = {}
                for part in line.split(','):
                    if '=' in part:
                        key, value = part.split('=')
                        sms[key.strip()] = value.strip()
                sms_logs.append(sms)
        return sms_logs

    def send_sms(self, device_id, phone_number, message):
        try:
            cmd = [
                self.adb_path, "-s", device_id, "shell",
                "am", "start", "-a", "android.intent.action.SENDTO",
                "-d", f"sms:{phone_number}",
                "--es", "sms_body", message
            ]
            subprocess.run(cmd)
            self.log_signal.emit(device_id, f"SMS sent to {phone_number}")
            return True
        except Exception as e:
            self.log_signal.emit(device_id, f"Send SMS Error: {str(e)}")
            return False

    def get_call_logs(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "content", "query",
                 "--uri", "content://call_log/calls"],
                universal_newlines=True
            )
            call_logs = self._parse_call_logs(result)
            self.log_signal.emit(device_id, f"Retrieved {len(call_logs)} call logs")
            return call_logs
        except Exception as e:
            self.log_signal.emit(device_id, f"Call Logs Error: {str(e)}")
            return []

    def _parse_call_logs(self, output):
        call_logs = []
        for line in output.split('\n'):
            if 'Row' in line:
                call = {}
                for part in line.split(','):
                    if '=' in part:
                        key, value = part.split('=')
                        call[key.strip()] = value.strip()
                call_logs.append(call)
        return call_logs

    def get_installed_apps(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "pm", "list", "packages", "-f"],
                universal_newlines=True
            )
            apps = self._parse_installed_apps(result)
            self.log_signal.emit(device_id, f"Retrieved {len(apps)} installed apps")
            return apps
        except Exception as e:
            self.log_signal.emit(device_id, f"Installed Apps Error: {str(e)}")
            return []

    def _parse_installed_apps(self, output):
        apps = []
        for line in output.split('\n'):
            if 'package:' in line:
                parts = line.split('=')
                if len(parts) == 2:
                    path = parts[0].replace('package:', '')
                    package = parts[1]
                    apps.append({
                        'package': package,
                        'path': path
                    })
        return apps

    def get_app_permissions(self, device_id, package_name):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "dumpsys", "package", package_name],
                universal_newlines=True
            )
            permissions = self._parse_permissions(result)
            self.log_signal.emit(device_id, f"Retrieved permissions for {package_name}")
            return permissions
        except Exception as e:
            self.log_signal.emit(device_id, f"Permissions Error: {str(e)}")
            return []

    def _parse_permissions(self, output):
        permissions = []
        in_permissions = False
        for line in output.split('\n'):
            if 'requested permissions:' in line:
                in_permissions = True
                continue
            if in_permissions and line.strip():
                if 'permission:' in line:
                    permissions.append(line.strip())
                else:
                    in_permissions = False
        return permissions

    def start_clipboard_monitoring(self, device_id):
        if device_id not in self.clipboard_monitoring:
            self.clipboard_monitoring[device_id] = True
            self.log_signal.emit(device_id, "Started clipboard monitoring")
            while self.clipboard_monitoring.get(device_id):
                try:
                    result = subprocess.check_output(
                        [self.adb_path, "-s", device_id, "shell", "service", "call", "clipboard", "get"],
                        universal_newlines=True
                    )
                    if result.strip():
                        self.clipboard_update.emit(device_id, result.strip())
                except:
                    pass
                time.sleep(1)

    def stop_clipboard_monitoring(self, device_id):
        self.clipboard_monitoring[device_id] = False
        self.log_signal.emit(device_id, "Stopped clipboard monitoring")

    def start_notification_monitoring(self, device_id):
        if device_id not in self.notification_monitoring:
            self.notification_monitoring[device_id] = True
            self.log_signal.emit(device_id, "Started notification monitoring")
            while self.notification_monitoring.get(device_id):
                try:
                    result = subprocess.check_output(
                        [self.adb_path, "-s", device_id, "shell", "dumpsys", "notification"],
                        universal_newlines=True
                    )
                    notifications = self._parse_notifications(result)
                    if notifications:
                        self.notification_update.emit(device_id, notifications)
                except:
                    pass
                time.sleep(1)

    def _parse_notifications(self, output):
        notifications = []
        current_notification = {}
        for line in output.split('\n'):
            if 'NotificationRecord' in line:
                if current_notification:
                    notifications.append(current_notification)
                current_notification = {}
            elif '=' in line:
                key, value = line.split('=', 1)
                current_notification[key.strip()] = value.strip()
        if current_notification:
            notifications.append(current_notification)
        return notifications

    def stop_notification_monitoring(self, device_id):
        self.notification_monitoring[device_id] = False
        self.log_signal.emit(device_id, "Stopped notification monitoring")

    def get_wifi_networks(self, device_id):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "dumpsys", "wifi"],
                universal_newlines=True
            )
            networks = self._parse_wifi_networks(result)
            self.log_signal.emit(device_id, f"Retrieved {len(networks)} WiFi networks")
            return networks
        except Exception as e:
            self.log_signal.emit(device_id, f"WiFi Networks Error: {str(e)}")
            return []

    def _parse_wifi_networks(self, output):
        networks = []
        current_network = {}
        for line in output.split('\n'):
            if 'SSID:' in line:
                if current_network:
                    networks.append(current_network)
                current_network = {'ssid': line.split('SSID:')[1].strip()}
            elif 'BSSID:' in line:
                current_network['bssid'] = line.split('BSSID:')[1].strip()
            elif 'RSSI:' in line:
                current_network['rssi'] = line.split('RSSI:')[1].strip()
        if current_network:
            networks.append(current_network)
        return networks

    def list_files(self, device_id, path="/sdcard"):
        try:
            result = subprocess.check_output(
                [self.adb_path, "-s", device_id, "shell", "ls", "-la", path],
                universal_newlines=True
            )
            files = self._parse_file_list(result)
            self.log_signal.emit(device_id, f"Listed files in {path}")
            return files
        except Exception as e:
            self.log_signal.emit(device_id, f"List Files Error: {str(e)}")
            return []

    def _parse_file_list(self, output):
        files = []
        for line in output.split('\n'):
            if line.strip() and not line.startswith('total'):
                parts = line.split()
                if len(parts) >= 8:
                    files.append({
                        'permissions': parts[0],
                        'size': parts[4],
                        'date': ' '.join(parts[5:7]),
                        'name': ' '.join(parts[7:])
                    })
        return files

    def download_file(self, device_id, remote_path, local_path):
        try:
            subprocess.run([
                self.adb_path, "-s", device_id, "pull",
                remote_path, local_path
            ])
            self.log_signal.emit(device_id, f"Downloaded {remote_path} to {local_path}")
            return True
        except Exception as e:
            self.log_signal.emit(device_id, f"Download Error: {str(e)}")
            return False

    def upload_file(self, device_id, local_path, remote_path):
        try:
            subprocess.run([
                self.adb_path, "-s", device_id, "push",
                local_path, remote_path
            ])
            self.log_signal.emit(device_id, f"Uploaded {local_path} to {remote_path}")
            return True
        except Exception as e:
            self.log_signal.emit(device_id, f"Upload Error: {str(e)}")
            return False

    def build_apk(self, device_id, source_path, output_path):
        try:
            # First, pull the source files
            temp_dir = "temp_build"
            os.makedirs(temp_dir, exist_ok=True)
            
            subprocess.run([
                self.adb_path, "-s", device_id, "pull",
                source_path, temp_dir
            ])
            
            # Build the APK using Android build tools
            subprocess.run([
                "gradle", "assembleDebug",
                f"-PoutputPath={output_path}"
            ], cwd=temp_dir)
            
            self.log_signal.emit(device_id, f"Built APK at {output_path}")
            return True
        except Exception as e:
            self.log_signal.emit(device_id, f"Build APK Error: {str(e)}")
            return False
        finally:
            # Cleanup
            if os.path.exists(temp_dir):
                import shutil
                shutil.rmtree(temp_dir) 