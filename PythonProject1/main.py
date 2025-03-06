from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.clock import Clock
from pymavlink import mavutil
import threading
import time




class MAVApp(BoxLayout):
   def __init__(self, **kwargs):
       super().__init__(orientation="vertical", **kwargs)
       print("Initializing MAVApp...")


       # Status Labels
       self.status_label = Label(text="Status: Disconnected", font_size=20)
       self.gps_label = Label(text="GPS: Waiting for data...", font_size=16)
       self.battery_label = Label(text="Battery: Waiting for data...", font_size=16)
       self.thruster_label = Label(text="Thrusters: Waiting for data...", font_size=16)


       # Debug Log
       self.debug_log = GridLayout(cols=1, size_hint_y=None)
       self.debug_log.bind(minimum_height=self.debug_log.setter('height'))


       # ScrollView for Debug Log
       scroll_view = ScrollView(size_hint=(1, 0.5))
       scroll_view.add_widget(self.debug_log)


       # Buttons
       self.start_button = Button(text="Start Connection", font_size=18, on_press=self.start_mavlink)
       self.stop_button = Button(text="Stop", font_size=18, on_press=self.stop_mavlink)


       # Add Widgets
       self.add_widget(self.status_label)
       self.add_widget(self.gps_label)
       self.add_widget(self.battery_label)
       self.add_widget(self.thruster_label)
       self.add_widget(scroll_view)
       self.add_widget(self.start_button)
       self.add_widget(self.stop_button)


       self.running = False
       self.mav_thread = None


       print("MAVApp initialized.")


   def log_debug(self, message):
       """Schedule UI updates safely using Clock."""
       Clock.schedule_once(lambda dt: self._add_debug_message(message))


   def _add_debug_message(self, message):
       """Add a debug message to the on-screen log (must be called from the main thread)."""
       self.debug_log.add_widget(Label(text=message, font_size=14, size_hint_y=None, height=30))
       # Auto-scroll to the bottom
       self.debug_log.parent.scroll_to(self.debug_log.children[0])


   def start_mavlink(self, instance):
       self.log_debug("Start button pressed.")
       if not self.running:
           self.log_debug("Starting MAVLink connection...")
           self.running = True
           self.status_label.text = "Status: Connecting..."
           self.mav_thread = threading.Thread(target=self.run_mavlink)
           self.mav_thread.start()
           self.log_debug("MAVLink connection thread started.")
       else:
           self.log_debug("MAVLink connection is already running.")


   def stop_mavlink(self, instance):
       self.log_debug("Stop button pressed.")
       if self.running:
           self.log_debug("Stopping MAVLink connection...")
           self.running = False
           self.status_label.text = "Status: Disconnected"
           self.log_debug("MAVLink connection stopped.")
       else:
           self.log_debug("MAVLink connection is not running.")


   def run_mavlink(self):
       self.log_debug("Running MAVLink communication loop...")
       try:
           self.log_debug("Attempting to connect to MAVLink device...")
           master = mavutil.mavlink_connection('/dev/tty.usbserial-DA00CA0X', baud=57600)  # Adjust port if needed
           self.log_debug("Waiting for heartbeat...")
           master.wait_heartbeat()
           self.log_debug("Heartbeat received. MAVLink connected.")
           self.status_label.text = "Status: Connected"


           while self.running:
               self.log_debug("Waiting for MAVLink message...")
               msg = master.recv_match()
               if not msg:
                   self.log_debug("No message received.")
                   continue


               self.log_debug(f"Received message: {msg.get_type()}")


               # Handle GPS Position
               if msg.get_type() == 'GLOBAL_POSITION_INT':
                   self.log_debug("Processing GPS position data...")
                   lat = msg.lat / 1e7
                   lon = msg.lon / 1e7
                   alt = msg.alt / 1e3
                   self.gps_label.text = f"GPS: {lat:.6f}, {lon:.6f}, Alt: {alt:.1f}m"
                   self.log_debug(f"GPS position updated: {self.gps_label.text}")


               # Handle GPS Fix Status
               elif msg.get_type() == 'GPS_RAW_INT':
                   self.log_debug("Processing GPS fix status...")
                   fix_type = msg.fix_type
                   if fix_type >= 3:
                       self.log_debug(f"GPS fix type is valid: {fix_type}")
                   else:
                       self.log_debug(f"GPS fix type is insufficient: {fix_type}")


               # Handle Battery
               elif msg.get_type() == 'SYS_STATUS':
                   self.log_debug("Processing battery data...")
                   battery_voltage = msg.voltage_battery / 1000
                   battery_remaining = msg.battery_remaining
                   self.battery_label.text = f"Battery: {battery_voltage:.1f}V, {battery_remaining}%"
                   self.log_debug(f"Battery data updated: {self.battery_label.text}")


               # Handle Thrusters
               elif msg.get_type() == 'SERVO_OUTPUT_RAW':
                   self.log_debug("Processing thruster data...")
                   left_thruster = (msg.servo1_raw - 1100) / 800 * 100
                   right_thruster = (msg.servo2_raw - 1100) / 800 * 100
                   self.thruster_label.text = f"Thrusters: L={left_thruster:.1f}%, R={right_thruster:.1f}%"
                   self.log_debug(f"Thruster data updated: {self.thruster_label.text}")


               else:
                   self.log_debug(f"Unhandled message type: {msg.get_type()}")


               time.sleep(0.05)


       except Exception as e:
           self.log_debug(f"Exception occurred: {e}")
           self.status_label.text = f"Error: {str(e)}"
       finally:
           self.log_debug("Exiting MAVLink communication loop.")
           self.status_label.text = "Status: Disconnected"




class MAVLinkApp(App):
   def build(self):
       print("Building MAVLinkApp...")
       return MAVApp()




if __name__ == '__main__':
   print("Starting MAVLinkApp...")
   MAVLinkApp().run()
