#!/usr/bin/env python3
"""
Virtual PLC Client
This script demonstrates how to read from and write to the virtual PLC.
"""

from pymodbus.client.sync import ModbusTcpClient
import time

class VirtualPLCClient:
    def __init__(self, host="127.0.0.1", port=502):
        self.client = ModbusTcpClient(host, port)
        self.connected = False

    def connect(self):
        """Connect to the virtual PLC"""
        self.client.connect()
        self.connected = True
        print(f"Connected to virtual PLC at {self.client.host}:{self.client.port}")

    def disconnect(self):
        """Disconnect from the virtual PLC"""
        if self.connected:
            self.client.close()
            self.connected = False
            print("Disconnected from virtual PLC")

    def read_holding_register(self, address, count=1):
        """Read holding registers from the PLC"""
        if not self.connected:
            raise ConnectionError("Not connected to PLC")

        result = self.client.read_holding_registers(address, count, unit=1)
        if result.isError():
            raise Exception(f"Error reading registers: {result}")

        return result.registers

    def write_holding_register(self, address, value):
        """Write a single holding register to the PLC"""
        if not self.connected:
            raise ConnectionError("Not connected to PLC")

        result = self.client.write_register(address, value, unit=1)
        if result.isError():
            raise Exception(f"Error writing register: {result}")

        print(f"Successfully wrote {value} to register {address}")

    def write_multiple_holding_registers(self, address, values):
        """Write multiple holding registers to the PLC"""
        if not self.connected:
            raise ConnectionError("Not connected to PLC")

        result = self.client.write_registers(address, values, unit=1)
        if result.isError():
            raise Exception(f"Error writing registers: {result}")

        print(f"Successfully wrote {values} to registers starting at {address}")

def demo():
    """Demonstration of reading and writing to virtual PLC"""
    client = VirtualPLCClient()

    try:
        # Connect to PLC
        client.connect()

        # Write some data
        print("\n--- Writing data to PLC ---")
        client.write_holding_register(0, 123)  # Write 123 to register 0
        client.write_holding_register(1, 456)  # Write 456 to register 1
        client.write_multiple_holding_registers(10, [100, 200, 300])  # Write multiple values

        # Read data back
        print("\n--- Reading data from PLC ---")
        value0 = client.read_holding_register(0)[0]
        value1 = client.read_holding_register(1)[0]
        values10_12 = client.read_holding_register(10, 3)

        print(f"Register 0: {value0}")
        print(f"Register 1: {value1}")
        print(f"Registers 10-12: {values10_12}")

        # Simulate some PLC-like operations
        print("\n--- Simulating PLC operations ---")
        # Read temperature sensor (simulated)
        temperature = client.read_holding_register(20)[0]
        print(f"Temperature reading: {temperature}°C")

        # Write control signal
        client.write_holding_register(30, 1)  # Turn on motor
        print("Motor control signal set to ON")

        # Read status
        status = client.read_holding_register(30)[0]
        print(f"Motor status: {'ON' if status else 'OFF'}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.disconnect()

if __name__ == "__main__":
    demo()