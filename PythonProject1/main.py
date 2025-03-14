from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.label import Label
import platform
from pymavlink import mavutil
import threading
import time
import serial.tools.list_ports

# Platform detection
IS_ANDROID = platform.system() == 'Linux' and 'ANDROID' in platform.uname().release

if IS_ANDROID:
    from jnius import autoclass

    Activity = autoclass('android.app.Activity')
    WebView = autoclass('android.webkit.WebView')
    WebSettings = autoclass('android.webkit.WebSettings')
    LinearLayout = autoclass('android.widget.LinearLayout')
    ViewGroup = autoclass('android.view.ViewGroup')
    GeofencingClient = autoclass('com.google.android.gms.location.GeofencingClient')
    LocationServices = autoclass('com.google.android.gms.location.LocationServices')
    Geofence = autoclass('com.google.android.gms.location.Geofence')
    GeofencingRequest = autoclass('com.google.android.gms.location.GeofencingRequest')
    Intent = autoclass('android.content.Intent')
    PendingIntent = autoclass('android.app.PendingIntent')
else:
    Activity = WebView = WebSettings = LinearLayout = ViewGroup = None
    GeofencingClient = LocationServices = Geofence = GeofencingRequest = Intent = PendingIntent = None

KV = '''
ScreenManager:
    ConnectionTestScreen:
    MainScreen:
    StatsScreen:
    GeoFenceScreen:
    MAVLinkScreen:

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
                on_press: root.manager.current = "geofence"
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
    MDScrollView:
        MDBoxLayout:
            orientation: "vertical"
            spacing: dp(15)
            padding: [dp(20), dp(20), dp(20), dp(20)]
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

<GeoFenceScreen>:
    name: "geofence"
    canvas.before:
        Color:
            rgba: (0.6, 0.8, 1, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    MDBoxLayout:
        id: geo_layout
        orientation: "vertical"
        spacing: dp(20)
        padding: dp(20)
        pos_hint: {"center_x": 0.5, "center_y": 0.5}
        size_hint: 0.9, 0.9
        MDLabel:
            text: "Geo Fencing"
            halign: "center"
            font_style: "H5"
            font_size: sp(24)
            size_hint_y: None
            height: dp(50)
        MDRaisedButton:
            text: "Back to Main"
            size_hint: 0.5, None
            height: dp(50)
            pos_hint: {"center_x": 0.5}
            on_press: root.manager.current = "main"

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
            text: "MAVLink Connection"
            halign: "center"
            font_style: "H5"
            font_size: sp(24)
            size_hint_y: None
            height: dp(50)
        MDLabel:
            id: status_label
            text: "Status: Disconnected"
            halign: "center"
            font_style: "H6"
            font_size: sp(20)
            size_hint_y: None
            height: dp(40)
        MDLabel:
            id: gps_label
            text: "GPS: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(20)
            size_hint_y: None
            height: dp(40)
        MDLabel:
            id: battery_label
            text: "Battery: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(20)
            size_hint_y: None
            height: dp(40)
        MDLabel:
            id: thruster_label
            text: "Thrusters: Waiting for data..."
            halign: "center"
            font_style: "H6"
            font_size: sp(20)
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


class GeoFenceScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.webview = None
        self.layout = None
        self.initialized = False
        self.geofencing_client = None
        self.geofence_pending_intent = None

    def on_enter(self):
        if not self.initialized:
            if IS_ANDROID:
                self.setup_android_map()
                self.setup_geofencing()
            else:
                self.setup_desktop_fallback()
            self.initialized = True

    def setup_android_map(self):
        try:
            current_activity = Activity.mActivity
            self.webview = WebView(current_activity)

            settings = self.webview.getSettings()
            settings.setJavaScriptEnabled(True)
            settings.setBuiltInZoomControls(True)
            settings.setDisplayZoomControls(False)

            maps_html = """
            <!DOCTYPE html>
            <html>
            <head>
                <meta name="viewport" content="initial-scale=1.0, user-scalable=yes">
                <style>html, body, #map { height: 100%; margin: 0; padding: 0; }</style>
            </head>
            <body>
                <div id="map"></div>
                <script>
                    function initMap() {
                        var center = {lat: 37.7749, lng: -122.4194};
                        var map = new google.maps.Map(document.getElementById('map'), {
                            zoom: 12,
                            center: center
                        });
                        var geofence = new google.maps.Circle({
                            strokeColor: '#FF0000',
                            strokeOpacity: 0.8,
                            strokeWeight: 2,
                            fillColor: '#FF0000',
                            fillOpacity: 0.35,
                            map: map,
                            center: center,
                            radius: 1000
                        });
                    }
                </script>
                <script src="https://maps.googleapis.com/maps/api/js?key=AIzaSyAi_xdNJenvTAY8hcIbvKrHTye9LrLPDyc&callback=initMap" async defer></script>
            </body>
            </html>
            """

            self.webview.loadData(maps_html, "text/html", "UTF-8")

            self.layout = LinearLayout(current_activity)
            layout_params = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
            self.layout.addView(self.webview, layout_params)
            self.ids.geo_layout.add_widget(self.layout, index=1)

        except Exception as e:
            print(f"Error setting up WebView: {e}")
            self.setup_desktop_fallback()

    def setup_desktop_fallback(self):
        fallback = Label(
            text="Map and Geofencing available on Android only\n"
                 "Development placeholder",
            halign='center',
            valign='middle'
        )
        fallback.bind(size=fallback.setter('text_size'))
        self.ids.geo_layout.add_widget(fallback, index=1)

    def setup_geofencing(self):
        try:
            current_activity = Activity.mActivity
            self.geofencing_client = LocationServices.getGeofencingClient(current_activity)

            geofence = Geofence.Builder() \
                .setRequestId("geofence1") \
                .setCircularRegion(
                37.7749,  # latitude
                -122.4194,  # longitude
                1000  # radius in meters
            ) \
                .setExpirationDuration(Geofence.NEVER_EXPIRE) \
                .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_ENTER | Geofence.GEOFENCE_TRANSITION_EXIT) \
                .build()

            geofencing_request = GeofencingRequest.Builder() \
                .setInitialTrigger(GeofencingRequest.INITIAL_TRIGGER_ENTER) \
                .addGeofence(geofence) \
                .build()

            intent = Intent(current_activity, current_activity.getClass())
            self.geofence_pending_intent = PendingIntent.getActivity(
                current_activity,
                0,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT
            )

            self.geofencing_client.addGeofences(geofencing_request, self.geofence_pending_intent)

            print("Geofence added successfully")
        except Exception as e:
            print(f"Error setting up geofencing: {e}")

    def on_leave(self):
        if IS_ANDROID and self.geofencing_client and self.geofence_pending_intent:
            self.geofencing_client.removeGeofences(self.geofence_pending_intent)


class MAVLinkScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.running = False
        self.mav_thread = None

    def start_mavlink(self):
        if not self.running:
            self.running = True
            self.ids.status_label.text = "Status: Connecting..."
            self.mav_thread = threading.Thread(target=self.run_mavlink)
            self.mav_thread.start()

    def stop_mavlink(self):
        if self.running:
            self.running = False
            self.ids.status_label.text = "Status: Disconnected"

    def find_mavlink_port(self):
        """
        other py file is more functional, but this works on android better "for now"
        """
        # List all available serial ports
        available_ports = serial.tools.list_ports.comports()

        # Filter for  ports
        for port in available_ports:

            if "USB" in port.description or "Serial" in port.description or "dev" in port.description:
                print(f"Found potential  port: {port.device}")
                return port.device

        # If no port is found, return None
        print("No  port found.")
        print(port.description)
        return None

    # Example usage in your MAVLink connection code

    def run_mavlink(self):
        try:
            mavlink_port = self.find_mavlink_port()
            if mavlink_port:
                master = mavutil.mavlink_connection(mavlink_port, baud=57600)
            else:
                print("Error: Could not find a valid MAVLink port.")

            master = mavutil.mavlink_connection(mavlink_port,
                                                baud=57600)  # Adjust port if needed   /dev/tty.usbserial-DA00CA0X' if using macbook!!!
            master.wait_heartbeat()
            self.ids.status_label.text = "Status: Connected"

            while self.running:
                msg = master.recv_match()
                if not msg:
                    continue

                if msg.get_type() == 'GLOBAL_POSITION_INT':
                    lat = msg.lat / 1e7
                    lon = msg.lon / 1e7
                    alt = msg.alt / 1e3
                    self.ids.gps_label.text = f"GPS: {lat:.6f}, {lon:.6f}, Alt: {alt:.1f}m"

                elif msg.get_type() == 'GPS_RAW_INT':
                    fix_type = msg.fix_type
                    if fix_type >= 3:
                        pass  # Handle valid GPS fix

                elif msg.get_type() == 'SYS_STATUS':
                    battery_voltage = msg.voltage_battery / 1000
                    battery_remaining = msg.battery_remaining
                    self.ids.battery_label.text = f"Battery: {battery_voltage:.1f}V, {battery_remaining}%"

                elif msg.get_type() == 'SERVO_OUTPUT_RAW':
                    left_thruster = (msg.servo1_raw - 1100) / 800 * 100
                    right_thruster = (msg.servo2_raw - 1100) / 800 * 100
                    self.ids.thruster_label.text = f"Thrusters: L={left_thruster:.1f}%, R={right_thruster:.1f}%"

                time.sleep(0.05)

        except Exception as e:
            self.ids.status_label.text = f"Error: {str(e)}"
        finally:
            self.ids.status_label.text = "Status: Disconnected"


class MyApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "LightBlue"
        sm = MDScreenManager()
        sm.add_widget(ConnectionTestScreen(name="connection_test"))
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(StatsScreen(name="stats"))
        sm.add_widget(GeoFenceScreen(name="geofence"))
        sm.add_widget(MAVLinkScreen(name="mavlink"))
        return Builder.load_string(KV) or sm


if __name__ == "__main__":
    MyApp().run()

