from virtual_plc_client import VirtualPLCClient

client = VirtualPLCClient()
client.connect()

# 写入数据
client.write_holding_register(0, 13456)

# 读取数据
value = client.read_holding_register(0)[0]
print(f"读取的值: {value}")

client.disconnect()
print(f"读取的值: {value}")

client.disconnect()