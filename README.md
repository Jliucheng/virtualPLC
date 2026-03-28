# Virtual PLC Project

This project implements a virtual PLC (Programmable Logic Controller) using Python and the Modbus TCP protocol.

## Requirements

- Python 3.6+
- pymodbus==2.5.3 (specifically this version for compatibility)

## Features

- Modbus TCP server simulating PLC functionality
- Holding registers for data storage (addresses 0-99)
- Support for reading and writing data
- Simple client for testing communication
- QT interface for monitoring and controlling registers
- Real-time trend charts for register values
- Connection status display

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Or use the specific version:
```bash
pip install pymodbus==2.5.3 pyside2 matplotlib
```

## Usage

### Starting the Virtual PLC Server

Run the server to start the virtual PLC:

```bash
python run.py
```

Or use the batch file (Windows):

```cmd
start_server.bat
```

The server will start on `localhost:502` (default Modbus TCP port).

### QT Monitoring Interface

Launch the QT interface for real-time monitoring and control:

```bash
python qt_interface.py
```

Or use the batch file (Windows):

```cmd
run_qt_interface.bat
```

The interface provides:
- Real-time trend charts for registers 0-3 with timestamp on x-axis
- Input fields to set values for all 4 registers (0-3)
- Connection status and PLC information display
- Adjustable host and port settings with reconnect button
- Automatic data updates every second
- Chinese language support

### Testing the Virtual PLC

Run the test script to verify everything is working:

Run the test script to verify everything is working:

```cmd
run_test.bat
```

This will test basic read/write operations and report success or failure.

## API Reference

### Holding Registers
- Address range: 0-99
- Each register stores a 16-bit integer value
- Used for storing PLC data, control signals, sensor readings, etc.

### Client Methods

- `read_holding_register(address, count=1)`: Read one or more registers
- `write_holding_register(address, value)`: Write a single register
- `write_multiple_holding_registers(address, values)`: Write multiple registers

## Example Usage in Code

```python
from virtual_plc_client import VirtualPLCClient

client = VirtualPLCClient()
client.connect()

# Write data
client.write_holding_register(0, 123)

# Read data
value = client.read_holding_register(0)[0]
print(f"Value: {value}")

client.disconnect()
```

## Notes

- This is a basic simulation for development and testing purposes
- In a real PLC system, you would use proper industrial protocols and safety measures
- The virtual PLC runs in memory only - data is not persisted between restarts
- All Modbus requests use device ID 0 (matching the server configuration)