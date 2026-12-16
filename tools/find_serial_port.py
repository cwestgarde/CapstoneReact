"""Find a likely MAVLink serial port on Linux/macOS (desktop bench testing).

    python tools/find_serial_port.py
"""

import glob

PORT_PATTERNS = [
    "/dev/ttyACM*",          # Linux: Pixhawk / CDC-ACM autopilots
    "/dev/ttyUSB*",          # Linux: FTDI / CP210x / CH340 telemetry radios
    "/dev/cu.usbmodem*",     # macOS: CDC-ACM
    "/dev/cu.usbserial*",    # macOS: USB-serial adapters
]


def find_mavlink_ports() -> list[str]:
    ports = []
    for pattern in PORT_PATTERNS:
        ports += sorted(glob.glob(pattern))
    return ports


if __name__ == "__main__":
    ports = find_mavlink_ports()
    if ports:
        print("Possible MAVLink ports:")
        for port in ports:
            print(f"  {port}")
    else:
        print("No serial ports found. Is the autopilot or telemetry radio plugged in?")
