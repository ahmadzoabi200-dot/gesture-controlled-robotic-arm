import busio
import RPi.GPIO as GPIO
import digitalio
import board
import adafruit_mcp3xxx.mcp3008 as MCP
import adafruit_mcp3xxx.analog_in as analog_in
from time import sleep
import socket

# Configuration
server_ip = '172.20.10.3' 
server_port = 12345


def setup_gpio():
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BCM)

def read_flex_sensor():
    """Read the analog value from the Flex Sensors"""
    spi = busio.SPI(clock=board.SCK, MISO=board.MISO, MOSI=board.MOSI)
    cs = digitalio.DigitalInOut(board.D5)
    mcp = MCP.MCP3008(spi,cs)
    channels = [MCP.P0, MCP.P1, MCP.P2, MCP.P3]
    voltages = []
    for channel in channels:
        chan = analog_in.AnalogIn(mcp, channel)
        voltages.append(chan.voltage)
        sleep(0.5)
    return voltages

def main():
    """Main function to control LED based on flex sensor input and transmit data via TCP."""
    setup_gpio()
    
    try:
        # Create a TCP/IP socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            # Connect the socket to the server
            sock.connect((server_ip, server_port))
            print(f"Connected to server at {server_ip}:{server_port}")
            
            print('|    {1:>4}    |    {2:>4}    |    {3:>4}    |    {4:>4}   |	')
            print('-'*57)
            while True:
                flex_voltages = read_flex_sensor()
                print('| {0:>4} | {1:>4} | {2:>4} | {3:>4}'.format(*flex_voltages))
                data_str = ','.join(map(str, flex_voltages))
                sock.sendall(data_str.encode('utf-8'))
                sleep(0.5)
                
    except KeyboardInterrupt:
        # Cleanup GPIO on keyboard interrupt (Ctrl+C)
        GPIO.cleanup()
        print("\nGPIO cleanup complete.")
    except Exception as e:
        print("Error:", e)
        # Cleanup GPIO on other exceptions
        GPIO.cleanup()

if __name__ == "__main__":
    main()

