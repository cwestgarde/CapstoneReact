from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.label import Label
from pymavlink import mavutil
import threading
import time
import os
import serial.tools.list_ports
from kivy_garden.mapview import MapView, MapMarker
from kivy.properties import ListProperty, BooleanProperty, NumericProperty
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line
from kivymd.uix.button import MDFloatingActionButton
import math
from kivy.clock import mainthread
from kivy.utils import platform as core_platform

if core_platform == 'android':
    from android.storage import app_storage_path
    from android import mActivity
    from jnius import autoclass
    import os

    def extract_asset_to_storage(filename):
        private_storage = app_storage_path()
        target_dir = os.path.join(private_storage, 'assets')
        os.makedirs(target_dir, exist_ok=True)

        target_file = os.path.join(target_dir, filename)

        if not os.path.exists(target_file):
            asset_manager = mActivity.getAssets()
            input_stream = asset_manager.open(f"assets/{filename}")
            with open(target_file, 'wb') as out_file:
                buffer = bytearray(1024)
                while True:
                    read_count = input_stream.read(buffer)
                    if read_count == -1:
                        break
                    out_file.write(buffer[:read_count])
                input_stream.close()

        return target_file
else:
    from kivy.resources import resource_find

    def extract_asset_to_storage(filename):
        return resource_find(f"assets/{filename}")


if core_platform == 'android':
    from usb4a import usb
    from usbserial4a import serial4a
    from jnius import autoclass

    activity = autoclass('org.kivy.android.PythonActivity').mActivity
    Context = autoclass('android.content.Context')

try:
    from pymavlink.dialects.v20 import common as mavlink2

    MAVLINK_AVAILABLE = True
except ImportError:
    MAVLINK_AVAILABLE = False



KV = '''
ScreenManager:
    ConnectionTestScreen:
    MainScreen:
    StatsScreen:
    MAVLinkScreen:
    MapsScreen:

<MapsScreen>:
    name: "maps" 
    RelativeLayout:

        GeofencingMap:
            id: map_view
            zoom: 15
            lat: 50.664440
            lon: -120.342985
            map_source: 'osm'
            on_kv_post: self.set_status_label(root.ids.status_label)
            on_kv_post: self.center_on(self.lat, self.lon)

        # Top bar with status and sound controls
        BoxLayout:
            orientation: 'vertical'
            pos_hint: {'top': 1}  # Stick to top
            size_hint_y: None
            height: dp(100)
            height: dp(100)  # Increased height to accommodate both elements
            padding: [dp(10), 0]
            spacing: dp(5)

            # First row: Back button and status label
            BoxLayout:
                size_hint_y: None
                height: dp(48)

                MDRaisedButton:
                    text: 'Back'
                    on_press: root.manager.current = "main"
                    size_hint_x: None
                    width: dp(100)
                    md_bg_color: app.theme_cls.primary_dark
                    text_color: 1, 1, 1, 1

                Widget:

                MDLabel:
                    id: status_label
                    text: "Status: No geofence"
                    halign: 'center'
                    bold: True
                    size_hint_x: None
                    width: dp(160)
                    padding: [0, dp(10)]
                    font_size: sp(16)
                    canvas.before:
                        Color:
                            rgba: 0.9, 0.97, 1, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(8),]

            # Second row: Sound controls (aligned to right)
            BoxLayout:
                size_hint_y: None
                height: dp(48)
                padding: [0, 0, dp(20), 0]  # Right padding only

                Widget:  # Spacer to push content right

                BoxLayout:
                    size_hint: None, None
                    size: dp(140), dp(48)
                    spacing: dp(8)
                    canvas.before:
                        Color:
                            rgba: 0.9, 0.97, 1, 1  # Blue color (RGBA: R=0, G=0.5, B=1, A=1)
                        Rectangle:
                            pos: self.pos
                            size: self.size

                    MDCheckbox:
                        id: sound_check
                        active: True
                        size_hint_x: None
                        width: dp(40)
                        on_active: root.ids.map_view.sound_enabled = self.active

                    MDLabel:
                        text: "Sound"
                        size_hint_x: None
                        width: dp(100)
                        bold: True
                        halign: 'left'
                        valign: 'center'


        # Bottom-left zoom controls
        BoxLayout:
            size_hint: None, None
            size: dp(56), dp(112)
            pos_hint: {'x': 0, 'y': 0}
            padding: [dp(8), dp(8)]
            spacing: dp(8)
            orientation: 'vertical'

            MDFloatingActionButton:
                id: zoom_in_btn
                icon: "plus"
                size: dp(48), dp(48)
                pos_hint: {'center_x': 0.5}
                md_bg_color: app.theme_cls.primary_color
                elevation_normal: 4
                on_press: root.ids.map_view.zoom_in()

            MDFloatingActionButton:
                id: zoom_out_btn
                icon: "minus"
                size: dp(48), dp(48)
                pos_hint: {'center_x': 0.5}
                md_bg_color: app.theme_cls.primary_color
                elevation_normal: 4
                on_press: root.ids.map_view.zoom_out()

        # Bottom-right geofence controls (extreme right)
        BoxLayout:
            size_hint: None, None
            size: dp(160), dp(150)
            pos_hint: {'right': 1.05, 'y': 0}
            padding: [dp(8), dp(8), dp(8), dp(8)]
            spacing: dp(8)
            orientation: 'vertical'

            # Create Geofence button
            MDFloatingActionButton:
                id: draw_button
                icon: "vector-polygon"
                size_hint: None, None
                size: dp(48), dp(48)
                pos_hint: {'center_x': 0.5}
                md_bg_color: app.theme_cls.primary_color
                elevation_normal: 4
                on_press: root.ids.map_view.toggle_drawing_mode()

            # Clear Geofence button
            MDFloatingActionButton:
                icon: "close"
                size_hint: None, None
                size: dp(48), dp(48)
                pos_hint: {'center_x': 0.5}
                md_bg_color: 0.9, 0.3, 0.3, 1
                elevation_normal: 4
                on_press: root.ids.map_view.clear_polygon()   

<ConnectionTestScreen>:
    name: "connection_test"
    canvas.before:
        Color:
            rgba: (0.6, 0.8, 1, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    MDBoxLayout:
        orientation: "vertical"
        spacing: dp(20)
        padding: dp(20)
        pos_hint: {"center_x": 0.5, "center_y": 0.5}
        size_hint: 0.9, 0.7
        MDLabel:
            id: status_label
            text: "Initializing..."
            halign: "center"
            font_style: "H5"
            font_size: sp(24)
            size_hint_y: None
            height: dp(50)
        MDRaisedButton:
            text: "Retry"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.test_connection()

<MainScreen>:
    name: "main"
    canvas.before:
        Color:
            rgba: (0.6, 0.8, 1, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    MDBoxLayout:
        orientation: "vertical"
        spacing: dp(15)
        padding: [dp(20), dp(20), dp(20), dp(20)]
        pos_hint: {"center_x": 0.5, "center_y": 0.5}
        size_hint: 0.9, 0.8
        canvas.before:
            Color:
                rgba: (1, 1, 1, 0.6)
            Rectangle:
                pos: self.pos
                size: self.size
        MDLabel:
            text: "Paddlepod Dashboard"
            halign: "center"
            theme_text_color: "Custom"
            text_color: 0.2, 0.2, 0.2, 1
            font_style: "H5"
            font_size: sp(28)
            size_hint_y: None
            height: dp(60)
        MDBoxLayout:
            orientation: "horizontal"
            size_hint: 0.8, None
            height: dp(60)
            pos_hint: {"center_x": 0.5}
            spacing: dp(10)
            MDIconButton:
                icon: "chart-line"
                size_hint: None, None
                size: dp(40), dp(40)
            MDRaisedButton:
                text: "Check Stats"
                size_hint: 1, None
                height: dp(50)
                md_bg_color: 0.1, 0.5, 0.9, 1
                text_color: 1, 1, 1, 1
                on_press: root.manager.current = "stats"
        MDBoxLayout:
            orientation: "horizontal"
            size_hint: 0.8, None
            height: dp(60)
            pos_hint: {"center_x": 0.5}
            spacing: dp(10)
            MDIconButton:
                icon: "map-marker-radius"
                size_hint: None, None
                size: dp(40), dp(40)
            MDRaisedButton:
                text: "Create Geo Fence"
                size_hint: 1, None
                height: dp(50)
                md_bg_color: 0.1, 0.5, 0.9, 1
                text_color: 1, 1, 1, 1
                on_press: root.manager.current = "maps"
        MDBoxLayout:
            orientation: "horizontal"
            size_hint: 0.8, None
            height: dp(60)
            pos_hint: {"center_x": 0.5}
            spacing: dp(10)
            MDIconButton:
                icon: "bug"
                size_hint: None, None
                size: dp(40), dp(40)
            MDRaisedButton:
                text: "Debug Screen"
                size_hint: 1, None
                height: dp(50)
                md_bg_color: 0.1, 0.5, 0.9, 1
                text_color: 1, 1, 1, 1
                on_press: root.manager.current = "mavlink"

<StatsScreen>:
    name: "stats"
    canvas.before:
        Color:
            rgba: (0.8, 1, 0.8, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        orientation: 'vertical'
        spacing: dp(10)

        # Top bar with back button
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            padding: dp(5)
            spacing: dp(10)

            Widget:  # Spacer to push button to the right
                size_hint_x: 1

            MDRaisedButton:
                text: 'Back'
                on_press: root.manager.current = "main"
                size_hint_x: None
                width: dp(120)

        # Scrollable content area
        MDScrollView:
            MDBoxLayout:
                orientation: "vertical"
                spacing: dp(15)
                padding: [dp(20), dp(20), dp(20), dp(20)]  # Reduced top padding
                pos_hint: {"center_x": 0.5}
                size_hint: 1,None
                height: self.minimum_height
                canvas.before:
                    Color:
                        rgba: (1, 1, 1, 0.6)
                    Rectangle:
                        pos: self.pos
                        size: self.size
                MDLabel:
                    text: "Battery Level"
                    id: battery_text
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDProgressBar:
                    id: battery_bar
                    value: 50
                    size_hint: 0.8, None
                    height: dp(20)
                    pos_hint: {"center_x": 0.5}
                MDLabel:
                    id: speed_text
                    text: "Speed: --"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    id: gps_status
                    text: "GPS: Waiting..."
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    id: imu_text
                    text: "IMU: --"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)

                MDLabel:
                    id: vibration_text
                    text: "Vibration: --"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    id: roll_text
                    text: "Attitude: --"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
               



<MAVLinkScreen>:
    name: "mavlink"
    canvas.before:
        Color:
            rgba: (0.6, 0.8, 1, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    MDBoxLayout:
        orientation: "vertical"
        spacing: dp(20)
        padding: dp(20)
        pos_hint: {"center_x": 0.5, "center_y": 0.5}
        size_hint: 0.9, 0.9
        MDLabel:
            id: lbl_status
            text: 'Status: Not Connected'
            size_hint_y: None
            height: '40dp'
        MDScrollView:
            TextInput:
                id: txt_debug
                readonly: True
                size_hint_y: None
                height: max(self.minimum_height, 300)
                font_size: '12sp'
                text: ''
                multiline: True
        MDRaisedButton:
            text: 'Scan & Connect'
            size_hint_y: None
            height: '50dp'
            on_release: root.scan_and_connect()   
        MDRaisedButton:
            text: "Back to Main"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.manager.current = "main"
        MDRaisedButton:
            text: "Arm Vehicle"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.send_arm_command(True)

        MDRaisedButton:
            text: "Disarm Vehicle"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.send_arm_command(False)

'''



class ConnectionTestScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(on_pre_enter=self.start_connection_test)

    def start_connection_test(self, *args):
        Clock.schedule_once(self.test_connection, 1)

    def test_connection(self, dt=None):
        try:
            if 'status_label' in self.ids:
                self.ids.status_label.text = "Checking for USB devices..."
                Clock.schedule_once(self.report_usb_status, 1)
            else:
                print("Error: status_label not found in ids")
        except Exception as e:
            print(f"Error in test_connection: {e}")

    def report_usb_status(self, dt):
        if core_platform == 'android':
            try:
                devices = usb.get_usb_device_list()
            except Exception as e:
                print(f"Error listing USB devices: {e}")
                devices = []
            if devices:
                text = f"USB device found: {devices[0].getDeviceName()}"
            else:
                text = "No USB device found. Plug in the autopilot, then use MAVLink > Connect."
        else:
            text = "Desktop mode: USB serial is only available on Android."

        try:
            if 'status_label' in self.ids:
                self.ids.status_label.text = text
            Clock.schedule_once(self.go_to_main, 2)
        except Exception as e:
            print(f"Error in report_usb_status: {e}")

    def go_to_main(self, dt):
        try:
            if self.manager.has_screen("main"):
                self.manager.current = "main"
            else:
                print("Error: Main screen not found in ScreenManager")
        except Exception as e:
            print(f"Error switching to main screen: {e}")


class MainScreen(MDScreen):
    pass


class StatsScreen(MDScreen):
    def on_enter(self):
        print("Entered StatsScreen")
        print(f"Children: {self.children}")
        print(f"IDS: {self.ids}")

    def update_battery_level(self, percent):
        self.ids.battery_bar.value = percent
        self.ids.battery_text.text = f"{int(percent)}%"

    def update_speed(self, speed):
        self.ids.speed_text.text = f"{speed:.1f} km/h"

    def update_gps_status(self, text):
        self.ids.gps_status.text = text

    def update_imu(self, x, y, z):
        self.ids.imu_text.text = f"IMU: X={x:.2f}, Y={y:.2f}, Z={z:.2f}"

    def update_vibration(self, x, y, z):
        self.ids.vibration_text.text = f"Vibration: X={x:.2f}, Y={y:.2f}, Z={z:.2f}"

    def update_attitude(self, roll, pitch, yaw):
        self.ids.roll_text.text = f":Roll={roll:.1f}°, Pitch={pitch:.1f}°, Yaw={yaw:.1f} "

class MAVLinkScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.serial_port = None
        self.mav = None
        self.read_thread = None
        self.last_gps_msg = None
        self.last_heartbeat_time = 0
        self.last_ui_update = 0
        self.home_position = None  # Store home position

    def build(self):
        return Builder.load_string(KV)

    def get_stats_screen(self):
        return self.manager.get_screen("stats")

    def get_maps_screen(self):
        return self.manager.get_screen("maps")

    @mainthread
    def log(self, msg):
        debug = self.ids.txt_debug
        debug.text += f"{msg}\n"
        debug.cursor = (0, len(debug.text))

    @mainthread
    def set_status(self, msg):
        self.ids.lbl_status.text = f"Status: {msg}"

    def scan_and_connect(self):
        if core_platform != 'android':
            self.log("Not running on Android.")
            return

        usb_devices = usb.get_usb_device_list()
        if not usb_devices:
            self.log("[USB] No devices found.")
            return

        device_name = usb_devices[0].getDeviceName()
        self.log(f"[USB] Found device: {device_name}")

        device = usb.get_usb_device(device_name)
        manager = activity.getSystemService(Context.USB_SERVICE)

        if not manager.hasPermission(device):
            self.log("[USB] Requesting permission...")
            manager.requestPermission(device, None)
            time.sleep(2)

        if not usb.has_usb_permission(device):
            self.set_status("Permission Denied")
            return

        self.serial_port = serial4a.get_serial_port(device_name, 57600)
        time.sleep(2)

        if not self.serial_port:
            self.set_status("Serial port failed")
            return

        self.set_status("Connected")
        self.log("[USB] Serial port opened.")

        if MAVLINK_AVAILABLE:
            self.mav = mavlink2.MAVLink(self.serial_port)
            self.read_thread = threading.Thread(target=self.read_loop)
            self.read_thread.daemon = True
            self.read_thread.start()
        else:
            self.log("[ERR] MAVLink not available.")

    def read_loop(self):
        self.log("[MAVLink] Starting MAVLink read thread...")
        stats = self.get_stats_screen()
        while True:
            try:
                chunk = self.serial_port.read(64)
                if not chunk:
                    continue

                for byte in chunk:
                    try:
                        msg = self.mav.parse_char(bytes([byte]))
                        if msg:
                            if msg.get_type() == "GPS_RAW_INT":
                                self.last_gps_msg = msg
                            elif msg.get_type() == "HEARTBEAT":
                                self.target_system = msg.get_srcSystem()
                                self.target_component = msg.get_srcComponent()
                            elif msg.get_type() == "RAW_IMU":
                                self.last_imu = msg
                            elif msg.get_type() == "VIBRATION":
                                self.last_vibration = msg
                            elif msg.get_type() == "ATTITUDE":
                                self.last_attitude = msg
                            elif msg.get_type() == "SYS_STATUS":
                                self.last_sys_status = msg
                            elif msg.get_type() == "VFR_HUD":
                                self.last_vfr_hud = msg




                            elif msg.get_type() == "COMMAND_ACK":
                                self.log(f"[ACK] Command {msg.command} result: {msg.result}")

                    except Exception:
                        continue

                # Every 2 seconds, update the UI
                now = time.time()
                if now - self.last_ui_update > 2:
                    self.update_ui_from_messages()
                    self.last_ui_update = now

            except Exception as e:
                import traceback
                self.log(f"[ERR] {e}\n{traceback.format_exc()}")
                break

    @mainthread
    def update_ui_from_messages(self):
        stats = self.get_stats_screen()
       # maps = self.get_maps_screen()
        if self.last_gps_msg:
            lat = self.last_gps_msg.lat / 1e7
            lon = self.last_gps_msg.lon / 1e7
            alt = self.last_gps_msg.alt / 1e3
            sats = self.last_gps_msg.satellites_visible


            gps_text = f"GPS: Lat {lat:.6f}, Lon {lon:.6f}, Alt {alt:.1f}m, Sats: {sats}"
            self.log(gps_text)
            app = MyApp.get_running_app()
            app.gps_lat = lat
            app.gps_lon = lon
            stats.update_gps_status(gps_text)





        if hasattr(self, 'last_imu'):
            imu = self.last_imu
            self.log(f"IMU: Accel=({imu.xacc},{imu.yacc},{imu.zacc}) Gyro=({imu.xgyro},{imu.ygyro},{imu.zgyro})")
            stats.update_imu(imu.xacc / 1000.0, imu.yacc / 1000.0, imu.zacc / 1000.0)

        if hasattr(self, 'last_vibration'):
            vib = self.last_vibration
            self.log(f"Vibration: X={vib.vibration_x}, Y={vib.vibration_y}, Z={vib.vibration_z}")
            stats.update_vibration(vib.vibration_x, vib.vibration_y, vib.vibration_z)
        if hasattr(self, 'last_sys_status') and self.last_sys_status.battery_remaining >= 0:
            stats.update_battery_level(self.last_sys_status.battery_remaining)
        if hasattr(self, 'last_vfr_hud'):
            stats.update_speed(self.last_vfr_hud.groundspeed * 3.6)  # m/s -> km/h
        if hasattr(self, 'last_attitude'):
            att = self.last_attitude
            # MAVLink ATTITUDE angles are in radians
            roll = math.degrees(att.roll)
            pitch = math.degrees(att.pitch)
            yaw = math.degrees(att.yaw)
            stats.update_attitude(roll, pitch, yaw)
            self.log(f"ATTITUDE: Roll={roll:.1f}°, Pitch={pitch:.1f}°, Yaw={yaw:.1f}°")


    def process_home_position(self, msg):
        lat = msg.latitude / 1e7
        lon = msg.longitude / 1e7
        alt = msg.altitude / 1e3
        self.home_position = (lat, lon, alt)
        self.update_status(f"Home set: {lat:.6f}, {lon:.6f}")

    def send_arm_command(self, arm=True):
        if not self.mav:
            self.log("[ARM] MAVLink not connected.")
            return

        try:
            self.log(f"[ARM] Sending {'ARM' if arm else 'DISARM'} command...")
            self.mav.command_long_send(
                self.target_system,
                self.target_component,
                mavlink2.MAV_CMD_COMPONENT_ARM_DISARM,
                0,
                1 if arm else 0,  # param1: 1 = arm, 0 = disarm
                0, 0, 0, 0, 0, 0
            )
        except Exception as e:
            self.log(f"[ARM ERROR] {e}")



    def update_gps_display(self, lat, lon, alt, fix_type, satellites):
        fix_types = {
            0: "No GPS",
            1: "No Fix",
            2: "2D Fix",
            3: "3D Fix",
            4: "DGPS",
            5: "RTK Float",
            6: "RTK Fixed"
        }
        fix_text = fix_types.get(fix_type, f"Unknown ({fix_type})")

        lat_dir = 'N' if lat >= 0 else 'S'
        lon_dir = 'E' if lon >= 0 else 'W'

        self.ids.gps_label.text = f"GPS: {fix_text}\nLat: {abs(lat):.6f}°{lat_dir}\nLon: {abs(lon):.6f}°{lon_dir}"
        self.ids.battery_label.text = f"Alt: {alt:.1f}m\nSats: {satellites}"

    def return_to_home(self):
        if not self.home_position or not self.current_position:
            self.update_status("No home position or current position")
            return

        # Calculate distance to home (simplified)
        lat1, lon1, alt1 = self.current_position
        lat2, lon2, alt2 = self.home_position

        distance = ((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) ** 0.5 * 111.32  # approx km per degree
        bearing = math.degrees(math.atan2(lon2 - lon1, lat2 - lat1))

        self.update_status(f"Returning home\nDistance: {distance:.2f}km\nBearing: {bearing:.1f}°")


class PolygonLines(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.points = []
        self.line = None
        with self.canvas:
            Color(1, 0, 0, 1)  # Red color for lines
            self.line = Line(points=[], width=2)

    def update_points(self, points):
        self.line.points = points


class GeofencingMap(MapView):
    polygon_points = ListProperty([])
    is_drawing = BooleanProperty(False)
    geofence_status = BooleanProperty(False)
    max_points = 3  # Set to 3 for triangles
    min_zoom = NumericProperty(1)
    max_zoom = NumericProperty(20)


    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        app = MyApp.get_running_app()
        user_icon_path = extract_asset_to_storage('user_icon.png')
        self.user_marker = MapMarker(lat=app.gps_lat, lon=app.gps_lon, source=user_icon_path)

        self.add_marker(self.user_marker)
        self.polygon_markers = []
        self.polygon_lines = PolygonLines()
        self.add_widget(self.polygon_lines)
        self.bind(on_map_relocated=self.update_lines)
        Clock.schedule_interval(self.simulate_position_update, 1)
        self.status_label = None
        self.sound = None
        self.sound_enabled = True
        self.load_alert_sound()



    def get_stats_screen(self):
        return self.manager.get_screen("stats")

    def update_gps_status(self, text):
        self.ids.gps_status.text = text

    def load_alert_sound(self):
        try:
            self.sound = SoundLoader.load('assets/alert.wav')  # Place alert.wav in your app directory
            if self.sound:
                self.sound.volume = 1  # Reduce volume to 50%
        except Exception as e:
            print(f"Couldn't load sound: {e}")

    def set_status_label(self, label):
        self.status_label = label
        self.update_status()

    def update_status(self):
        if not self.status_label:
            return

        if len(self.polygon_points) < 3:
            self.status_label.text = "Status: No geofence"
            self.status_label.text_color = (0.2, 0.2, 0.2, 1)  # Gray
        else:
            if self.geofence_status:
                self.status_label.text = "Status: Inside geofence ✓"
                self.status_label.text_color = (0, 0.7, 0, 1)  # Green
            else:
                self.status_label.text = "Status: Outside geofence ✗"
                self.status_label.text_color = (0.8, 0, 0, 1)  # Red
                self.play_alert_sound()

    def play_alert_sound(self):
        if self.sound_enabled and self.sound and len(self.polygon_points) >= 3:
            self.sound.play()

    def toggle_drawing_mode(self):
        self.is_drawing = not self.is_drawing
        if self.is_drawing:
            self.clear_polygon()
        self.update_status()

    def clear_polygon(self):
        self.polygon_points = []
        self.remove_polygon_markers()
        self.polygon_lines.update_points([])
        self.update_status()

    def on_touch_down(self, touch):
        if self.is_drawing:
            if len(self.polygon_points) >= self.max_points:
                self.toggle_drawing_mode()
                return True

            latlon = self.get_latlon_at(touch.x, touch.y, self.zoom)
            self.add_polygon_marker(latlon)
            self.polygon_points.append((latlon.lat, latlon.lon))
            self.update_lines()
            self.update_status()

            if len(self.polygon_points) == self.max_points:
                self.toggle_drawing_mode()
            return True
        return super().on_touch_down(touch)

    def add_polygon_marker(self, latlon):
        icon_path = extract_asset_to_storage('vertex_icon.png')
        marker = MapMarker(lat=latlon.lat, lon=latlon.lon, source=icon_path)
        marker.size = (24, 24)
        self.add_marker(marker)
        self.polygon_markers.append(marker)

    def remove_polygon_markers(self):
        for marker in self.polygon_markers:
            self.remove_marker(marker)
        self.polygon_markers.clear()

    def update_lines(self, *args):
        if len(self.polygon_points) < 2:
            self.polygon_lines.update_points([])
            return

        points = []
        for lat, lon in self.polygon_points:
            x, y = self.get_window_xy_from(lat, lon, self.zoom)
            points.extend([x, y])

        if len(self.polygon_points) >= 3:
            lat, lon = self.polygon_points[0]
            x, y = self.get_window_xy_from(lat, lon, self.zoom)
            points.extend([x, y])

        self.polygon_lines.update_points(points)

    def zoom_in(self, *args):
        self.zoom = min(self.zoom + 1, self.max_zoom)

    def zoom_out(self, *args):
        self.zoom = max(self.zoom - 1, self.min_zoom)

    def simulate_position_update(self, dt):
        app = MyApp.get_running_app()
        lat = app.gps_lat
        lon = app.gps_lon

        print(f"[GEOFENCE] Simulated GPS: lat={lat}, lon={lon}")

        if lat != 0.0 and lon != 0.0:
            self.update_user_position(lat, lon)

    def update_user_position(self, lat, lon):
        previous_status = self.geofence_status
        self.user_marker.lat = lat
        self.user_marker.lon = lon
        self.geofence_status = self.check_point_in_polygon(lat, lon)

        # Only play sound when status changes to outside
        if not self.geofence_status and previous_status != self.geofence_status:
            self.play_alert_sound()

        self.update_status()

    def check_point_in_polygon(self, lat, lon):
        if len(self.polygon_points) < 3:
            return False

        x, y = lon, lat
        inside = False
        n = len(self.polygon_points)

        for i in range(n):
            j = (i + 1) % n
            xi, yi = self.polygon_points[i][1], self.polygon_points[i][0]
            xj, yj = self.polygon_points[j][1], self.polygon_points[j][0]

            if (x == xi and y == yi) or (x == xj and y == yj):
                return True

            intersect = ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
            if intersect:
                inside = not inside

        return inside


class MapsScreen(MDScreen):
    pass


class MyApp(MDApp):
    gps_lat = NumericProperty(0.0)
    gps_lon = NumericProperty(0.0)
    def build(self):
        self.theme_cls.primary_palette = "LightBlue"
        sm = MDScreenManager()
        sm.add_widget(ConnectionTestScreen(name="connection_test"))
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(StatsScreen(name="stats"))
        sm.add_widget(MAVLinkScreen(name="mavlink"))
        sm.add_widget(MapsScreen(name="maps"))
        return Builder.load_string(KV) or sm


if __name__ == "__main__":
    MyApp().run()
