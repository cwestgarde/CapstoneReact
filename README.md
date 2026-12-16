# Paddlepod

An Android ground-control app for **Paddlepod**, a GPS-guided autopilot and
geofencing system for small watercraft such as paddleboards. The phone connects
to an ArduPilot flight controller over a **USB-serial cable**, decodes its
binary **MAVLink** telemetry in real time, and sends commands back.

Built as a university capstone project in partnership with **SuperFly Aerial**.

## What it does

- **Live telemetry:** battery level, ground speed, GPS fix and satellite count,
  IMU accelerations, vibration levels, and roll / pitch / yaw.
- **Geofencing:** tap three points on an OpenStreetMap view to draw a fence;
  the board's live GPS position is checked against it every second, with a
  sound and on-screen alert when it leaves the area.
- **Vehicle control:** arm and disarm the autopilot.
- **Debug console:** scan for USB devices, connect, and watch decoded MAVLink
  traffic and command acknowledgements.

## How it works

```mermaid
flowchart LR
    FC["ArduPilot flight controller<br/>(or SiK telemetry radio)"] -- "USB OTG<br/>serial @ 57600 baud" --> USB["usb4a / usbserial4a<br/>Android USB host API"]
    USB -- "raw bytes" --> Parser["PyMAVLink v2 parser<br/>(background thread)"]
    Parser -- "GPS_RAW_INT, ATTITUDE, RAW_IMU,<br/>VIBRATION, SYS_STATUS, VFR_HUD" --> UI["Kivy / KivyMD UI<br/>(main thread)"]
    UI -- "COMMAND_LONG<br/>(arm / disarm)" --> Parser
    Parser -- "encoded frames" --> USB
```

1. **USB serial:** Android doesn't expose serial ports as files, so the app
   uses the USB host API (via `usb4a` / `usbserial4a`) to request permission and
   open the device at 57600 baud. Plugging in a supported adapter
   (FTDI, CP210x, CH340, Pixhawk, CubePilot) launches the app automatically.
2. **Protocol decoding:** a background thread reads the byte stream and feeds
   it to PyMAVLink's MAVLink 2 parser, keeping the latest message of each type.
3. **UI updates:** decoded values are pushed to the Kivy UI on the main thread
   (`@mainthread`), converting units along the way (degrees ×10⁻⁷ to decimal
   degrees, radians to degrees, m/s to km/h).
4. **Commands:** arm and disarm are sent as `MAV_CMD_COMPONENT_ARM_DISARM`
   addressed to the system and component IDs learned from the autopilot's
   heartbeat.

**Why Kivy + PyMAVLink?** The team first tried React Native and native Android
(Java with MAVSDK, and Chaquopy-embedded Python) before settling on this stack.
The full write-up of what went wrong with each approach and why this one won is
in [docs/mavlink-on-android.pdf](docs/mavlink-on-android.pdf).

## Building the APK

Requires Linux or macOS with Python 3.8–3.11, and an Android phone with USB OTG.

```bash
pip install buildozer cython
cd app
buildozer -v android debug          # first build downloads the Android SDK/NDK
buildozer android deploy run logcat # install and stream logs over adb
```

Then plug the flight controller (or telemetry radio) into the phone, accept
the USB permission prompt, and open **Debug Screen → Scan & Connect**.

For desktop work on the UI and map (no USB serial):

```bash
pip install -r app/requirements.txt
python app/main.py
```

`tools/find_serial_port.py` lists candidate MAVLink serial ports on a laptop
for bench testing.

## Project layout

```
app/
├── main.py              App: screens (KV layout), USB/MAVLink link, geofence map
├── buildozer.spec       Android build configuration
├── device_filter.xml    USB vendor IDs that auto-launch the app
├── intent-filter.xml    USB_DEVICE_ATTACHED intent
└── assets/              Map marker icons and geofence alert sound
docs/
└── mavlink-on-android.pdf   Technology evaluation write-up
tools/
└── find_serial_port.py      Desktop serial-port finder
```

## Status

Bench-tested with simulated GPS and MAVLink feeds and with ArduPilot USB
telemetry. Field testing on the water was in progress when the capstone
concluded.

## Team

| Name | Role |
| --- | --- |
| Shivansh Joshi | Student developer |
| Geetanshu Kamboj | Student developer |
| Harleen Kaur | Student developer |
| Conner Westgarde | Student developer |
| Dr. Kevin O'Neil | Instructor and mentor |
| Andrew Challenger | Mentor and technical advisor |
