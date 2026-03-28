#!/usr/bin/env python3
"""
Virtual PLC Runner
Run this script to start the virtual PLC server.
Use virtual_plc_client.py to communicate with it.
"""

from virtual_plc_server import run_virtual_plc

if __name__ == "__main__":
    run_virtual_plc()