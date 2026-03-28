#!/usr/bin/env python3
"""
Minimal Modbus TCP Server Test
"""

from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusDeviceContext
from pymodbus.server import ModbusTcpServer
import asyncio
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

async def run_minimal_server():
    """Run a minimal Modbus TCP server"""
    print("Setting up minimal server...")

    # Create data blocks
    hr = ModbusSequentialDataBlock(0, [0] * 10)  # Holding registers

    # Create device context
    device = ModbusDeviceContext(hr=hr)

    # Create server context
    context = ModbusServerContext(devices={1: device}, single=True)

    # Create server
    server = ModbusTcpServer(context=context, address=("localhost", 502))

    print("Server starting on localhost:502...")
    await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(run_minimal_server())