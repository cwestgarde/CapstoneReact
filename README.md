
Paddlepod Android App

An Android-based control and telemetry app for the Paddlepod Project — a GPS-guided autopilot and geofencing system for small watercraft like paddleboards. 
Built in collaboration with SuperFly Aerial, this app integrates MAVLink telemetry, OpenStreetMap visualization, and USB serial communication for real-time monitoring and control.

---

🧭 Overview

The Paddlepod app connects to a MAVLink-compatible autopilot (e.g., ArduPilot) over a USB-serial interface to:

- Display live GPS tracking on a map
- Enable Interactive geofencing with sound alerts
- Show real-time telemetry (Battery, IMU, Vibration, GPS)
- Allow vehicle control (Arm, Set Home, etc.)
- Provide a debug console for MAVLink messages

---

🚀 Screens & Features

| Screen               |Description                                                                 |
|----------------------|----------------------------------------------------------------------------|
| Connection Test      | Automatically checks USB device connection at startup                      |
| Main Dashboard       | Entry point to all core functionalities: Stats, Geofencing, Debug          |
| Stats Screen         | Telemetry: Battery %, GPS fix, satellites, speed, IMU, vibration           |
| MAVLink Debug        | USB serial console + commands: Connect, Arm/Disarm, Set Home               |
| Maps / Geofencing    | MapView with tap-to-draw triangle geofence, GPS tracking, breach alerts    |

---

🧩 Frontend Architecture

The UI is defined using Kivy’s KV Language, embedded directly in `main.py` as:

```python
Builder.load_string(KV)
```

🏗 Root Widget Structure

```kv
ScreenManager:
    ConnectionTestScreen:
    MainScreen:
    StatsScreen:
    MAVLinkScreen:
    MapsScreen:
```

Each screen is an `MDScreen` class in Python with its own layout and functionality.

🔄 Switching Screens
Navigate using:

```python
self.manager.current = "screen_name"
```

Example (KV):
```kv
on_press: root.manager.current = "maps"
```

---

🛠️ Installation & Android Build Guide

🔧 Prerequisites

- Python 3.8 – 3.11
- Android SDK + NDK installed
- USB OTG-compatible Android device
- `buildozer` & `cython`

Install:
```bash
pip install buildozer cython
```

---

📦 Python Dependencies

Inside your virtual environment:
```bash
pip install kivy kivymd pymavlink kivy_garden.mapview usb4a usbserial4a
```

---

⚙️ Buildozer Configuration

**Edit `buildozer.spec`:**
```ini
[app]
title = MAVLink Telemetry
package.name = mavlinktelemetry
package.domain = org.yourdomain
source.dir = .
version = 0.1
requirements = python3,kivy,kivymd,usbserial4a,pymavlink,pyserial
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,USB_PERMISSION,USB_HOST
android.api = 33
android.ndk = 25c
android.arch = armeabi-v7a, arm64-v8a
p4a.branch = develop
android.manifest_intent_filters = intent-filter.xml
android.manifest_launch_mode = singleTask
android.add_src = src
android.add_xml = device_filter.xml
```

---

🧩 USB Support Files

 `device_filter.xml` (USB device compatibility)
```xml
<resources>
    <usb-device vendor-id="1027" product-id="24577" />
    <usb-device vendor-id="1027" product-id="24592" />
    <usb-device vendor-id="4292" />
    <usb-device vendor-id="6790" />
    <usb-device vendor-id="9025" />
</resources>
```

`intent-filter.xml` (USB attach intent)
```xml
<intent-filter>
    <action android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED" />
</intent-filter>
<meta-data android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED"
           android:resource="@xml/device_filter" />
```

---

 🏗 Project Structure

```
PaddlepodApp/
├── main.py
├── buildozer.spec
├── intent-filter.xml
├── device_filter.xml
└── assets/
    ├── alert.wav
    ├── user_icon.png
    └── vertex_icon.png
```

---

📱 Build & Deploy APK

```bash
buildozer -v android debug
```

> 💡 **Tip:** First-time builds might fail. Fix formatting issues, then retry. Monitor tracebacks for Python or spec file bugs.

---

🔌 MAVLink Integration

- **Connect** via USB serial @ 57600 baud
- **Parses**: Heartbeat, GPS, IMU, battery, vibration
- **Send Commands**: Arm/Disarm, Set Home
- **Debug console** displays raw telemetry

---

🗺 Geofencing Features

- Tap **3 points** on the map to define triangle geofence
- Map updates with **real-time GPS position**
- **Alerts** (sound + visual) on geofence breach
- Toggle **alert sound** in the Maps UI

---

🧪 Testing & Status

-  Bench-tested with simulated GPS and MAVLink feeds
-  Compatible with ArduPilot USB telemetry
- Live field testing in progress
- Ensure USB & Location permissions are granted on Android

---

🔗 References

- [Kivy Docs](https://kivy.org/doc/stable/)
- [KivyMD Docs](https://kivymd.readthedocs.io/en/latest/)
- [MAVLink Protocol](https://mavlink.io/en/)
- [MapView (Kivy Garden)](https://github.com/kivy-garden/garden.mapview)

---

👥 Project Team

| Name              | Role                                 |
|-------------------|--------------------------------------|
| Geetanshu Kamboj  | Student                              |
| Shivansh Joshi    | Student                              |
| Harleen Kaur      | Student                              |
| Conner Westagarde | Student                              |
| Dr. Kevin O'Neil  | Instructor & Mentor                  |
| Andrew Challenger | Mentor & Technical Advisor           |
