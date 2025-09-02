import requests
import serial
import json
import sys
import time

# Global flag for emulation
EMULATE_HX711 = False

def load_config(filepath='config.json'):
    """Loads and validates configuration from a JSON file."""
    try:
        with open(filepath) as config_file:
            config = json.load(config_file)
    except FileNotFoundError:
        print(f"Error: {filepath} not found. Please create it.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Could not decode {filepath}. Please check its format.")
        sys.exit(1)

    required_keys = [
        "api_key", "api_url", "serial_port", "serial_baudrate",
        "gpio_relay_pin", "hx711_dout_pin", "hx711_sck_pin",
        "hx711_reference_unit", "weight_threshold"
    ]
    missing_keys = [key for key in required_keys if key not in config]
    if missing_keys:
        print(f"Error: Missing required keys in {filepath}: {', '.join(missing_keys)}")
        sys.exit(1)

    return config

def setup_gpio(config):
    """Sets up GPIO pins."""
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        relay_pin = config['gpio_relay_pin']
        GPIO.setup(relay_pin, GPIO.OUT)
        # Initialize relay to a known state (e.g., off)
        GPIO.output(relay_pin, GPIO.HIGH) # Assuming HIGH is the off state
        print("GPIO setup complete.")
    except Exception as e:
        print(f"Error setting up GPIO: {e}")
        sys.exit(1)

def setup_sensors(config):
    """Sets up the HX711 and serial sensor."""
    global EMULATE_HX711
    if not EMULATE_HX711:
        try:
            from hx711 import HX711
        except ImportError:
            print("hx711 library not found. Running in emulation mode.")
            EMULATE_HX711 = True
            from emulated_hx711 import HX711
    else:
        from emulated_hx711 import HX711

    try:
        hx = HX711(config['hx711_dout_pin'], config['hx711_sck_pin'])
        hx.set_reading_format("MSB", "MSB")
        hx.set_reference_unit(config['hx711_reference_unit'])
        hx.reset()
        hx.tare()
        print("HX711 setup complete.")
    except Exception as e:
        print(f"Error setting up HX711: {e}")
        sys.exit(1)

    try:
        ser = serial.Serial(config['serial_port'], config['serial_baudrate'], timeout=1)
        print("Serial port setup complete.")
    except serial.SerialException as e:
        print(f"Error setting up serial port: {e}")
        sys.exit(1)

    return hx, ser

def read_sensors(hx, ser):
    """Reads data from the sensors."""
    try:
        weight = max(0, int(hx.get_weight(5)))
        ph_value = ser.readline().decode().strip()
        return weight, ph_value
    except (IOError, TypeError) as e:
        print(f"Error reading from sensors: {e}")
        return None, None
    except ValueError:
        print("Error: Could not convert weight to integer.")
        return None, None


def send_data(config, weight, ph_value):
    """Sends sensor data to the server."""
    data = {
        'api_key': config['api_key'],
        'ph': ph_value,
        'load_balance': weight
    }
    headers = {'Content-Type': 'application/json', 'charset': 'utf-8'}
    try:
        response = requests.post(config['api_url'], json=data, headers=headers)
        response.raise_for_status()
        print(f"Data sent: {json.dumps(data)}")
        print(f"Server response: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error sending data: {e}")

def activate_waste_lifter(config):
    """
    Activates the waste lifter mechanism.

    This function is a placeholder. The actual implementation will depend on the
    hardware setup. It might involve controlling a relay, a motor, or other
    actuators. The current implementation assumes a relay is connected to the
    specified GPIO pin, and that setting the pin to LOW activates the lifter.
    """
    print("Activating waste lifter...")
    if not EMULATE_HX711:
        try:
            relay_pin = config['gpio_relay_pin']
            GPIO.output(relay_pin, GPIO.LOW) # Activate the lifter
            time.sleep(5) # Keep it active for 5 seconds
            GPIO.output(relay_pin, GPIO.HIGH) # Deactivate the lifter
        except Exception as e:
            print(f"Error activating waste lifter: {e}")
    print("Waste lifter deactivated.")

def cleanup():
    """Cleans up GPIO resources."""
    if not EMULATE_HX711:
        print("Cleaning up GPIO...")
        GPIO.cleanup()
    print("Bye!")

def main():
    """Main function to run the waste lifter."""
    config = load_config()
    if not EMULATE_HX711:
        setup_gpio(config)

    hx, ser = setup_sensors(config)

    try:
        while True:
            # Read sensor values
            weight, ph_value = read_sensors(hx, ser)

            # If sensor readings are valid, process them
            if weight is not None and ph_value is not None and ph_value:
                send_data(config, weight, ph_value)

                # Check if the weight exceeds the threshold and activate the lifter
                if weight > config['weight_threshold']:
                    print(f"Weight {weight} exceeds threshold of {config['weight_threshold']}.")
                    activate_waste_lifter(config)

            # Wait for a short period before the next reading
            time.sleep(1)

    except (KeyboardInterrupt, SystemExit):
        print("\nExiting...")
    finally:
        cleanup()

if __name__ == "__main__":
    try:
        import RPi.GPIO as GPIO
    except (ImportError, RuntimeError):
        print("RPi.GPIO library not found. Running in emulation mode.")
        EMULATE_HX711 = True

    main()
