from flask import Flask, jsonify
from flask_cors import CORS
from pymavlink import mavutil
from threading import Thread
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for React Native app
# Shared state for telemetry data
telemetry_data = {
    'battery': {'level': 0, 'voltage': 0},
    'attitude': {'roll': 0, 'pitch': 0, 'yaw': 0},
    'propulsion': {'m1': 0, 'm2': 0, 'm3': 0, 'm4': 0},
    'steering': {'groundspeed': 0, 'climb': 0}
}

# MAVLink connection parameters
CONNECTION_STRING = '/dev/cu.usbserial-DA00CA0X'  # Update with your device
BAUDRATE = 57600

def pwm_to_throttle(pwm):
    """Convert PWM to throttle percentage"""
    return (pwm - 1000) / 10  # Convert to percentage (0% to 100%)

def mavlink_loop():
    """Main MAVLink processing loop"""
    master = mavutil.mavlink_connection(CONNECTION_STRING, baud=BAUDRATE)
    
    while True:
        msg = master.recv_match()
        if not msg:
            continue
        
        # Update battery status
        if msg.get_type() == 'SYS_STATUS':
            telemetry_data['battery'] = {
                'level': msg.battery_remaining,
                'voltage': msg.voltage_battery / 1000
            }
        
        # Update steering data
        elif msg.get_type() == 'VFR_HUD':
            telemetry_data['steering'] = {
                'groundspeed': msg.groundspeed,
                'climb': msg.climb
            }
        
        # Update attitude data
        elif msg.get_type() == 'ATTITUDE':
            telemetry_data['attitude'] = {
                'roll': msg.roll,
                'pitch': msg.pitch,
                'yaw': msg.yaw
            }
        
        # Update propulsion data
        elif msg.get_type() == 'SERVO_OUTPUT_RAW':
            telemetry_data['propulsion'] = {
                'm1': pwm_to_throttle(msg.servo1_raw),
                'm2': pwm_to_throttle(msg.servo2_raw),
                'm3': pwm_to_throttle(msg.servo3_raw),
                'm4': pwm_to_throttle(msg.servo4_raw)
            }
        
        time.sleep(0.1)  # Prevent CPU overload

@app.route('/battery', methods=['GET'])
def get_battery():
    return jsonify(telemetry_data['battery'])

@app.route('/attitude', methods=['GET'])
def get_attitude():
    return jsonify(telemetry_data['attitude'])

@app.route('/propulsion', methods=['GET'])
def get_propulsion():
    return jsonify(telemetry_data['propulsion'])

@app.route('/steering', methods=['GET'])
def get_steering():
    return jsonify(telemetry_data['steering'])

def get_gps_data():
    # testing data
    return {"latitude": 21.78825, "longitude": -122.4324}  # Replace with actual data

@app.route('/gps', methods=['GET'])
def gps():
     try:
        # Replace with actual GPS retrieval logic
        gps_data = {"latitude": 37.78825, "longitude": -122.4324}
        return jsonify(gps_data)
     except Exception as e:
        print("Error:", e)
        return jsonify({"error": "Failed to get GPS data"}), 500  # Return JSON error

if __name__ == '__main__':
    # Start MAVLink thread
    mavlink_thread = Thread(target=mavlink_loop)
    mavlink_thread.daemon = True
    mavlink_thread.start()
    
    # Start Flask server
    app.run(host='0.0.0.0', port=5001, threaded=True)