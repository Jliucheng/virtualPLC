#!/usr/bin/env python3
"""Start virtual PLC server and then open QT interface."""
import threading
import time

from virtual_plc_server import run_virtual_plc
from qt_interface import PLCInterface
from PySide2.QtWidgets import QApplication


def main():
    # start server in a background thread
    server_thread = threading.Thread(target=run_virtual_plc, daemon=True)
    server_thread.start()
    print('虚拟PLC服务器已启动')

    # wait for server ready (可选延迟)
    time.sleep(1)

    # start QT GUI
    app = QApplication([])
    window = PLCInterface()
    window.show()
    app.exec_()


if __name__ == '__main__':
    main()
