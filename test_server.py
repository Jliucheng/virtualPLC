#!/usr/bin/env python3
"""
Simple server test to verify server starts correctly
"""

from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusDeviceContext
from pymodbus.server import StartTcpServer
import threading
import time

def test_server():
    """Test server startup"""
    print("Creating server context...")

    # Create data blocks
    di = ModbusSequentialDataBlock(0, [False]*100)
    co = ModbusSequentialDataBlock(0, [False]*100)
    hr = ModbusSequentialDataBlock(0, [0]*100)
    ir = ModbusSequentialDataBlock(0, [0]*100)

    # Create device context
    device_context = ModbusDeviceContext(di=di, co=co, hr=hr, ir=ir)
    server_context = ModbusServerContext(devices={0: device_context}, single=True)

    print("Server context created successfully")

    # Start server in a separate thread
    def run_server():
        try:
            StartTcpServer(context=server_context, address=("0.0.0.0", 502), broadcast_enable=True)
        except Exception as e:
            print(f"Server error: {e}")

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    print("Server started in background thread")
    print("Waiting 2 seconds for server to initialize...")

    time.sleep(2)

    print("Server test completed - if no errors above, server should be running")

if __name__ == "__main__":
    test_server()