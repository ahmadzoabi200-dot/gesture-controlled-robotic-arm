import socket
from gpiozero import Servo
import subprocess
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep
from concurrent.futures import ThreadPoolExecutor

factory = PiGPIOFactory()

# Servo motor configuration using gpiozero.Servo
servo_pins = [18, 12, 13, 19]  # GPIO pins connected to the servo signal wires
servos = [Servo(pin, min_pulse_width=0.0006, max_pulse_width=0.0023, pin_factory=factory) for pin in servo_pins]

# Initialize all servos to the default middle position (0 value)
for servo in servos:
    servo.value = 0
    sleep(0.5)  # Small delay to ensure servos have time to move

# Define the voltage range and corresponding servo states
min_voltage = 0.1
max_voltage = 0.9
num_states = 5
values = [-1 + i * (2 / (num_states - 1)) for i in range(num_states)]  # 10 states from -1 to 1

# Function to determine the state based on the voltage
def get_state(voltage, min_voltage, max_voltage, num_states):
    interval = (max_voltage - min_voltage) / num_states
    for i in range(num_states):
        if min_voltage + i * interval <= voltage < min_voltage + (i + 1) * interval:
            return i
    return num_states - 1  # Return the last state if voltage is at the max range

# Function to move servo to the desired value
def move_servo(servo, value):
    servo.value = value

# Socket configuration
host = '0.0.0.0'  # Listen on all interfaces
port = 12345

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen()
        conn, addr = s.accept()
        with conn:
            print(f"Connected by {addr}")
            with ThreadPoolExecutor(max_workers=4) as executor:
                while True:
                    data = conn.recv(1024)  # Buffer size of 1024 bytes
                    if not data:
                        break
                    sensor_data = list(map(float, data.decode('utf-8').split(',')))
                    print("Received sensor data:", sensor_data)

                    # Assuming we are using each sensor's reading to control a corresponding servo
                    for i, flex_voltage in enumerate(sensor_data):
                        state = get_state(flex_voltage, min_voltage, max_voltage, num_states)
                        value = values[state]
                        executor.submit(move_servo, servos[i], value)

except KeyboardInterrupt:
    pass
finally:
    for servo in servos:
        servo.value = None  # Stop the servo by setting value to None
    print("\nGPIO cleanup complete.")

