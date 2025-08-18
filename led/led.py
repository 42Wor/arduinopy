import serial
import time

# Configure serial port (change 'COM4' to your port)
arduino = serial.Serial('COM4', 9600, timeout=1)
time.sleep(2)  # Wait for connection

def control_led(state):
    if state.lower() == 'on':
        arduino.write(b'1')  # Send '1' to turn ON
        print("LED ON")
    elif state.lower() == 'off':
        arduino.write(b'0')  # Send '0' to turn OFF
        print("LED OFF")
    else:
        print("Invalid command. Use 'on' or 'off'.")

print("Arduino LED Control (Type 'exit' to quit)")
while True:
    cmd = input("Enter command (on/off/exit): ")
    if cmd.lower() == 'exit':
        break
    control_led(cmd)

arduino.close()
print("Connection closed")