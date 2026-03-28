#!/usr/bin/env python3
"""
Virtual PLC using Modbus TCP Server (pymodbus 2.x)
This simulates a PLC with holding registers for data storage.
"""

from pymodbus.server.sync import StartTcpServer
from pymodbus.datastore import ModbusSequentialDataBlock
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext
import logging

# Configure logging
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
log = logging.getLogger()
log.setLevel(logging.DEBUG)

def run_virtual_plc():
    # Create data blocks for different types of registers
    # Holding registers (address 0-99) - for storing data
    store = ModbusSlaveContext(
        di=ModbusSequentialDataBlock(0, [False]*100),  # Discrete inputs
        co=ModbusSequentialDataBlock(0, [False]*100),  # Coils
        hr=ModbusSequentialDataBlock(0, [0]*100),     # Holding registers
        ir=ModbusSequentialDataBlock(0, [0]*100)      # Input registers
    )

    # Create server context
    context = ModbusServerContext(slaves=store, single=True)

    print("Starting Virtual PLC (Modbus TCP Server) on 127.0.0.1:502")
    print("Holding registers (0-99) initialized to 0")
    print("Press Ctrl+C to stop")

    try:
        # Start the server
        StartTcpServer(context, address=("127.0.0.1", 502))
    except KeyboardInterrupt:
        print("\nVirtual PLC stopped")
    except Exception as e:
        print(f"Error starting server: {e}")
    except Exception as e:
        print(f"Error starting server: {e}")

if __name__ == "__main__":
    run_virtual_plc()