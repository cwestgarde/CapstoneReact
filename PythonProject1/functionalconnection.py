import os

def find_mavlink_port():
    """
     works!
    Incorperating it into the buildozer build path is difficult and being worked on

    if u run this on ur mac it should display ur ports
    """
    # Common serial port prefixes
    possible_prefixes = ["/dev/ttyACM", "/dev/ttyUSB"]

    # Scan for available ports
    for prefix in possible_prefixes:
        for i in range(10):  # Check 10 ports
            port = f"{prefix}{i}"
            print(port)
            if os.path.exists(port):
                print(f"Found potential MAVLink port: {port}")
                return port

    # If no port is found, return None
    print("No MAVLink port found.")
    return None

# Example usage
mavlink_port = find_mavlink_port()
if mavlink_port:
    print(f"Using MAVLink port: {mavlink_port}")
else:
    print("Error: Could not find a valid MAVLink port.")
