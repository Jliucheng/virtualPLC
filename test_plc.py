#!/usr/bin/env python3
"""
Test script to verify virtual PLC functionality
"""

from virtual_plc_client import VirtualPLCClient
import time
import sys

def test_virtual_plc():
    """Test basic read/write operations"""
    client = VirtualPLCClient()

    try:
        print("Testing Virtual PLC connection...")
        client.connect()

        print("Testing write operation...")
        client.write_holding_register(0, 123)

        print("Testing read operation...")
        value = client.read_holding_register(0)[0]
        print(f"Read value: {value}")

        if value == 123:
            print("✓ Test passed! Virtual PLC is working correctly.")
            return True
        else:
            print("✗ Test failed! Read value doesn't match written value.")
            return False

    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        return False
    finally:
        try:
            client.disconnect()
        except:
            pass

if __name__ == "__main__":
    print("Virtual PLC Test")
    print("=" * 20)

    success = test_virtual_plc()
    sys.exit(0 if success else 1)