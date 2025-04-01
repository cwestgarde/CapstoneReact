from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.label import Label
import platform
from pymavlink import mavutil
import threading
import time
import serial.tools.list_ports
from kivy_garden.mapview import MapView, MapMarker
from kivy.properties import ListProperty, BooleanProperty, NumericProperty
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line
from kivymd.uix.button import MDFloatingActionButton
import math
from kivy.clock import mainthread
from kivy.core.audio import SoundLoader
from kivy.properties import ListProperty, BooleanProperty, NumericProperty
from kivy.clock import Clock
from kivy_garden.mapview import MapView, MapMarker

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
                icon: "home"
                size_hint: None, None
                size: dp(40), dp(40)
            MDRaisedButton:
                text: "Return to Home"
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
            padding: dp(10)
            spacing: dp(10)
            
            Widget:  # Spacer to push button to the right
                size_hint_x: 1
            
            MDRaisedButton:
                text: 'Back to Main'
                on_press: root.manager.current = "main"
                size_hint_x: None
                width: dp(120)
        
        # Scrollable content area
        MDScrollView:
            MDBoxLayout:
                orientation: "vertical"
                spacing: dp(15)
                padding: [dp(20), dp(0), dp(20), dp(20)]  # Reduced top padding
                pos_hint: {"center_x": 0.5, "center_y": 0.5}
                size_hint: 0.9, None
                height: self.minimum_height
                canvas.before:
                    Color:
                        rgba: (1, 1, 1, 0.6)
                    Rectangle:
                        pos: self.pos
                        size: self.size
                MDLabel:
                    text: "Battery Level"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDProgressBar:
                    value: 50
                    size_hint: 0.8, None
                    height: dp(20)
                    pos_hint: {"center_x": 0.5}
                MDLabel:
                    text: "MAVLink Alerts/Errors"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    text: "No Errors"
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
                MDLabel:
                    text: "Propulsion Status"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    text: "Running"
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
                MDLabel:
                    text: "Throttle"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDSlider:
                    min: 0
                    max: 100
                    value: 50
                    size_hint: 0.8, None
                    height: dp(40)
                    pos_hint: {"center_x": 0.5}
                MDLabel:
                    text: "Speed"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDLabel:
                    text: "45 km/h"
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
                MDLabel:
                    text: "Steering"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDSlider:
                    min: -100
                    max: 100
                    value: 0
                    size_hint: 0.8, None
                    height: dp(40)
                    pos_hint: {"center_x": 0.5}
                MDLabel:
                    text: "Roll"
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 0.2, 0.2, 0.2, 1
                    font_style: "H6"
                    font_size: sp(20)
                    size_hint_y: None
                    height: dp(40)
                MDSlider:
                    min: -100
                    max: 100
                    value: 0
                    size_hint: 0.8, None
                    height: dp(40)
                    pos_hint: {"center_x": 0.5}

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
            id: status_label
            text: "Status: Disconnected"
            halign: "center"
            font_style: "H6"
            font_size: sp(20)
            size_hint_y: None
            height: dp(60)
        MDLabel:
            id: gps_label
            text: "GPS: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(18)
            size_hint_y: None
            height: dp(80)
        MDLabel:
            id: battery_label
            text: "Battery: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(18)
            size_hint_y: None
            height: dp(60)
        MDLabel:
            id: thruster_label
            text: "Thrusters: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(18)
            size_hint_y: None
            height: dp(40)
        MDRaisedButton:
            text: "Start Connection"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.start_mavlink()
        MDRaisedButton:
            text: "Stop Connection"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.stop_mavlink()
        MDRaisedButton:
            text: "Set Home Position"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.set_home_position()
        MDRaisedButton:
            text: "Return to Home"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.return_to_home()
        MDRaisedButton:
            text: "Back to Main"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.manager.current = "main"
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
                self.ids.status_label.text = "Testing connection..."
                Clock.schedule_once(self.fake_connection_success, 2)
            else:
                print("Error: status_label not found in ids")
        except Exception as e:
            print(f"Error in test_connection: {e}")

    def fake_connection_success(self, dt):
        try:
            if 'status_label' in self.ids:
                self.ids.status_label.text = "Connection Successful!"
                Clock.schedule_once(self.go_to_main, 1)
            else:
                print("Error: status_label not found in ids")
        except Exception as e:
            print(f"Error in fake_connection_success: {e}")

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

class MAVLinkScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.running = False
        self.mav_thread = None
        self.last_gps_fix = None
        self.last_gps_time = 0
        self.home_position = None  # Store home position
        self.current_position = None  # Store current position

    def start_mavlink(self):
        if not self.running:
            self.running = True
            self.ids.status_label.text = "Status: Connecting..."
            self.mav_thread = threading.Thread(target=self.run_mavlink)
            self.mav_thread.daemon = True  # Make thread daemon so it exits when app closes
            self.mav_thread.start()

    def stop_mavlink(self):
        if self.running:
            self.running = False
            self.ids.status_label.text = "Status: Disconnected"

    def find_mavlink_port(self):
        available_ports = serial.tools.list_ports.comports()
        for port in available_ports:
            if "USB" in port.description or "Serial" in port.description or "dev" in port.description:
                print(f"Found potential port: {port.device}")
                return port.device
        print("No MAVLink port found")
        return None

    def run_mavlink(self):
        try:
            mavlink_port = self.find_mavlink_port()
            if not mavlink_port:
                self.update_status("No MAVLink port found")
                return

            master = mavutil.mavlink_connection(mavlink_port, baud=57600)
            master.wait_heartbeat()
            self.update_status("Status: Connected")

            # Request data streams at higher rate
            master.mav.request_data_stream_send(
                master.target_system, master.target_component,
                mavutil.mavlink.MAV_DATA_STREAM_POSITION, 4, 1
            )

            while self.running:
                msg = master.recv_match()
                if not msg:
                    continue

                if msg.get_type() == 'GLOBAL_POSITION_INT':
                    self.process_global_position(msg)
                elif msg.get_type() == 'GPS_RAW_INT':
                    self.process_gps_raw(msg)
                elif msg.get_type() == 'HOME_POSITION':
                    self.process_home_position(msg)

                time.sleep(0.05)

        except Exception as e:
            self.update_status(f"Error: {str(e)}")
        finally:
            self.update_status("Status: Disconnected")

    def process_global_position(self, msg):
        lat = msg.lat / 1e7
        lon = msg.lon / 1e7
        alt = msg.alt / 1e3
        self.current_position = (lat, lon, alt)
        self.update_gps_display(lat, lon, alt, 3, 0)  # Assume 3D fix

    def process_gps_raw(self, msg):
        lat = msg.lat / 1e7
        lon = msg.lon / 1e7
        alt = msg.alt / 1e3
        fix_type = msg.fix_type
        satellites = msg.satellites_visible
        self.current_position = (lat, lon, alt)
        self.update_gps_display(lat, lon, alt, fix_type, satellites)

    def process_home_position(self, msg):
        lat = msg.latitude / 1e7
        lon = msg.longitude / 1e7
        alt = msg.altitude / 1e3
        self.home_position = (lat, lon, alt)
        self.update_status(f"Home set: {lat:.6f}, {lon:.6f}")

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

        # Simple distance calculation (for demo purposes)
        distance = ((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) ** 0.5 * 111.32  # approx km per degree
        bearing = math.degrees(math.atan2(lon2 - lon1, lat2 - lat1))

        self.update_status(f"Returning home\nDistance: {distance:.2f}km\nBearing: {bearing:.1f}°")

        # Here you would send MAVLink commands to navigate home
        # For example:
        # self.send_guided_mode()
        # self.send_nav_command(lat2, lon2, alt2)

    @mainthread
    def update_status(self, message):
        self.ids.status_label.text = message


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
        self.user_marker = MapMarker(lat=50.664440, lon=-120.342985, source='user_icon.png')
        self.add_marker(self.user_marker)
        self.polygon_markers = []
        self.polygon_lines = PolygonLines()
        self.add_widget(self.polygon_lines)
        self.bind(on_map_relocated=self.update_lines)
        Clock.schedule_interval(self.simulate_position_update, 2)
        self.status_label = None
        self.sound = None
        self.sound_enabled = True
        self.load_alert_sound()

    def load_alert_sound(self):
        try:
            self.sound = SoundLoader.load('alert.wav')  # Place alert.wav in your app directory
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
        marker = MapMarker(lat=latlon.lat, lon=latlon.lon, source='vertex_icon.png')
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
        current_lat = self.user_marker.lat
        current_lon = self.user_marker.lon
        self.update_user_position(current_lat, current_lon)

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

