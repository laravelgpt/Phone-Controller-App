# MRC - Mobile Remote Control

A powerful Windows application for managing and controlling multiple Android devices simultaneously using ADB and scrcpy.

## Features

- 🔗 Connect to multiple Android devices wirelessly
- 📺 Screen mirroring with scrcpy
- 📱 Device information and status monitoring
- 📝 Real-time logging
- 🖥️ Shell command execution
- 🔍 Auto IP detection
- 📊 Device status tracking

## Prerequisites

- Windows 10 or later
- Python 3.8 or later
- Android devices with USB debugging enabled
- ADB and scrcpy (included in the package)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/mrc.git
cd mrc
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Build the executable:
```bash
pyinstaller MRC.spec
```

The executable will be created in the `dist` folder.

## Usage

1. Enable USB debugging on your Android devices
2. Connect devices via USB first time to authorize ADB
3. Run MRC.exe
4. Add devices using IP:Port or auto-detect
5. Connect to devices
6. Use the interface to control devices

## Device Setup

1. Enable Developer Options on Android device
2. Enable USB debugging
3. Connect device via USB
4. Run `adb tcpip 5555` on the device
5. Note the device IP address
6. Add the IP:5555 to MRC

## Building from Source

1. Install Python 3.8+
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. 