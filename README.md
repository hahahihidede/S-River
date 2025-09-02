# S-River: Automatic Waste Lifter

This repository contains the software for an automatic waste lifter designed to operate in a river. The system uses a Raspberry Pi to monitor the weight of the waste collected and the pH level of the water. When the weight of the waste exceeds a certain threshold, the system activates a mechanism to lift the waste out of the river.

## Features

- Monitors weight of waste using a load cell with an HX711 amplifier.
- Monitors pH level of the water using a serial pH sensor.
- Sends sensor data to a remote server for logging and analysis.
- Automatically activates a waste lifting mechanism when the weight threshold is exceeded.
- Configurable through a `config.json` file.
- Can run in emulation mode for testing without the actual hardware.

## Requirements

- Raspberry Pi
- Python 3
- `RPi.GPIO` library
- `pyserial` library
- `requests` library

## Installation

1.  Clone this repository to your Raspberry Pi:
    ```bash
    git clone <repository-url>
    ```

2.  Install the required Python libraries:
    ```bash
    pip install RPi.GPIO pyserial requests
    ```

## Configuration

1.  Rename the `config.example.json` file to `config.json`.
2.  Open the `config.json` file and edit the values to match your setup.

    ```json
    {
        "api_key": "YOUR_API_KEY",
        "api_url": "http://api.inoprex.com/server.php",
        "serial_port": "/dev/ttyACM0",
        "serial_baudrate": 9600,
        "gpio_relay_pin": 17,
        "hx711_dout_pin": 5,
        "hx711_sck_pin": 6,
        "hx711_reference_unit": -441,
        "weight_threshold": 4000
    }
    ```

    - `api_key`: Your API key for the remote server.
    - `api_url`: The URL of the remote server.
    - `serial_port`: The serial port of your pH sensor.
    - `serial_baudrate`: The baud rate of your pH sensor.
    - `gpio_relay_pin`: The GPIO pin connected to the relay that controls the waste lifter.
    - `hx711_dout_pin`: The DOUT pin of the HX711 amplifier.
    - `hx711_sck_pin`: The SCK pin of the HX711 amplifier.
    - `hx711_reference_unit`: The reference unit for the load cell. You will need to calibrate this value for your specific setup.
    - `weight_threshold`: The weight threshold in grams at which the waste lifter will be activated.

## Usage

To run the application, simply execute the `S_River.py` script:

```bash
python S_River.py
```

The script will start monitoring the sensors and sending data to the server. If the weight of the waste exceeds the configured threshold, it will activate the waste lifter.

To stop the script, press `Ctrl+C`. The script will perform a cleanup of the GPIO pins before exiting.
