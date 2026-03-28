#!/usr/bin/env python3
"""
QT Interface for Virtual PLC Monitoring and Control
Displays trend charts for registers and allows setting register values.
Shows connection status and PLC information.
"""

import sys
import csv
import time
import datetime
from functools import partial
from PySide2.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QStatusBar, QGroupBox, QFormLayout, QListWidget,
                               QListWidgetItem, QFileDialog)
from PySide2.QtCore import QTimer, Qt
from PySide2.QtGui import QFont

import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# 解决中文显示
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

from virtual_plc_client import VirtualPLCClient

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super(MplCanvas, self).__init__(fig)

class PLCInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.host = "127.0.0.1"
        self.port = 502
        self.client = VirtualPLCClient(self.host, self.port)
        self.registers = []  # selected register tags to monitor
        self.history = {}
        self.max_points = 50  # Maximum points in trend chart
        self.start_time = time.time()
        self.all_tags = list(range(100))  # 可读全部tag地址

        self.init_ui()
        self.connect_to_plc()
        self.start_timer()

    def init_ui(self):
        self.setWindowTitle('虚拟PLC监控界面')
        self.setGeometry(100, 100, 1400, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)  # 水平布局

        # 左侧：图表 + Tag管理
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Connection settings
        conn_group = QGroupBox('连接设置')
        conn_layout = QHBoxLayout()
        
        conn_layout.addWidget(QLabel('Host:'))
        self.host_input = QLineEdit(self.host)
        self.host_input.setMaximumWidth(150)
        conn_layout.addWidget(self.host_input)
        
        conn_layout.addWidget(QLabel('Port:'))
        self.port_input = QLineEdit(str(self.port))
        self.port_input.setMaximumWidth(100)
        conn_layout.addWidget(self.port_input)
        
        self.reconnect_button = QPushButton('重新连接')
        self.reconnect_button.clicked.connect(self.reconnect)
        conn_layout.addWidget(self.reconnect_button)
        
        conn_layout.addStretch()
        conn_group.setLayout(conn_layout)
        left_layout.addWidget(conn_group)

        # Chart area
        chart_group = QGroupBox('寄存器趋势图')
        chart_layout = QVBoxLayout()
        self.canvas = MplCanvas(self, width=5, height=4, dpi=100)
        chart_layout.addWidget(self.canvas)
        chart_group.setLayout(chart_layout)
        left_layout.addWidget(chart_group)

        # Tag 选择 + 导出 区域
        tag_group = QGroupBox('Tag 管理')
        tag_layout = QVBoxLayout()
        tag_btn_layout = QHBoxLayout()

        self.load_tags_button = QPushButton('读取全部tag')
        self.load_tags_button.clicked.connect(self.load_tags)
        tag_btn_layout.addWidget(self.load_tags_button)

        self.export_csv_button = QPushButton('导出tag到CSV')
        self.export_csv_button.clicked.connect(self.export_tags_csv)
        tag_btn_layout.addWidget(self.export_csv_button)

        tag_layout.addLayout(tag_btn_layout)

        self.tag_list = QListWidget()
        self.tag_list.setSelectionMode(QListWidget.MultiSelection)
        self.tag_list.itemSelectionChanged.connect(self.selected_tags_changed)
        tag_layout.addWidget(self.tag_list)

        tag_group.setLayout(tag_layout)
        left_layout.addWidget(tag_group)

        main_layout.addWidget(left_panel, 7)  # 左侧占70%

        # 右侧：控制面板
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Connection info
        info_layout = QVBoxLayout()
        self.plc_label = QLabel(f'PLC: {self.host}:{self.port}')
        self.status_label = QLabel('状态: 断开')
        self.status_label.setStyleSheet('color: red')
        info_layout.addWidget(self.plc_label)
        info_layout.addWidget(self.status_label)
        right_layout.addLayout(info_layout)

        # Control area
        control_group = QGroupBox('控制面板')
        control_layout = QVBoxLayout()

        # Tag设置值区域
        self.tag_settings_layout = QFormLayout()
        self.tag_inputs = {}  # 存储每个tag的输入框
        self.tag_set_buttons = {}  # 存储每个tag的设置按钮

        control_layout.addLayout(self.tag_settings_layout)
        control_group.setLayout(control_layout)
        right_layout.addWidget(control_group)

        right_layout.addStretch()
        main_layout.addWidget(right_panel, 3)  # 右侧占30%

        # Status bar
        self.statusBar().showMessage('就绪')

    def connect_to_plc(self):
        try:
            self.client.connect()
            self.status_label.setText('状态: 连接')
            self.status_label.setStyleSheet('color: green')
            self.statusBar().showMessage('已连接到PLC')
        except Exception as e:
            self.status_label.setText('状态: 连接失败')
            self.status_label.setStyleSheet('color: red')
            self.statusBar().showMessage(f'连接失败: {str(e)}')

    def start_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(1000)  # Update every second

    def update_data(self):
        if not self.client.connected or not self.registers:
            return

        try:
            current_time = datetime.datetime.now()
            for reg in self.registers:
                values = self.client.read_holding_register(reg, 1)
                if values:
                    if reg not in self.history:
                        self.history[reg] = []
                    self.history[reg].append((current_time, values[0]))
                    if len(self.history[reg]) > self.max_points:
                        self.history[reg].pop(0)
            self.update_chart()
            self.statusBar().showMessage('数据更新成功')
        except Exception as e:
            self.statusBar().showMessage(f'读取数据失败: {str(e)}')

    def update_chart(self):
        self.canvas.axes.clear()
        for reg in self.registers:
            if self.history[reg]:
                times = [t for t, v in self.history[reg]]
                values = [v for t, v in self.history[reg]]
                self.canvas.axes.plot(times, values, label=f'寄存器 {reg}')
        self.canvas.axes.legend()
        self.canvas.axes.set_title('寄存器值趋势')
        self.canvas.axes.set_xlabel('时间')
        self.canvas.axes.set_ylabel('值')
        self.canvas.axes.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        self.canvas.axes.xaxis.set_major_locator(mdates.AutoDateLocator())
        self.canvas.axes.figure.autofmt_xdate(rotation=45)
        self.canvas.draw()

    def set_register_value(self, reg):
        if not hasattr(self, 'client') or not self.client.connected:
            self.statusBar().showMessage('未连接到PLC')
            return

        try:
            value = int(self.register_inputs[reg].text())
            self.client.write_holding_register(reg, value)
            self.history[reg].append((datetime.datetime.now(), value))
            if len(self.history[reg]) > self.max_points:
                self.history[reg].pop(0)
            self.update_chart()
            self.statusBar().showMessage(f'成功设置寄存器 {reg} 为 {value}')
        except ValueError:
            self.statusBar().showMessage('请输入有效的整数值')
        except Exception as e:
            self.statusBar().showMessage(f'设置失败: {str(e)}')

    def load_tags(self):
        self.tag_list.clear()
        try:
            self.client.connect()
            for reg in self.all_tags:
                item = QListWidgetItem(f'寄存器 {reg}')
                item.setData(Qt.UserRole, reg)
                self.tag_list.addItem(item)
            self.statusBar().showMessage('已读取所有tag')
        except Exception as e:
            self.statusBar().showMessage(f'读取tag失败: {str(e)}')

    def export_tags_csv(self):
        if not self.registers:
            self.statusBar().showMessage('请先选择tag再导出')
            return

        file_path, _ = QFileDialog.getSaveFileName(self, '保存CSV文件', '', 'CSV Files (*.csv)')
        if not file_path:
            return

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['时间', '寄存器', '值'])
                for reg in self.registers:
                    rows = self.history.get(reg, [])
                    for t, v in rows:
                        writer.writerow([t.strftime('%Y-%m-%d %H:%M:%S'), reg, v])
            self.statusBar().showMessage(f'CSV导出完成: {file_path}')
        except Exception as e:
            self.statusBar.showMessage(f'CSV导出失败: {str(e)}')

    def selected_tags_changed(self):
        selected = [item.data(Qt.UserRole) for item in self.tag_list.selectedItems()]
        self.registers = selected
        for reg in selected:
            if reg not in self.history:
                self.history[reg] = []

        # 清除所有现有的输入框和按钮
        for reg in list(self.tag_inputs.keys()):
            self.tag_settings_layout.removeRow(self.tag_inputs[reg])
            del self.tag_inputs[reg]
            del self.tag_set_buttons[reg]

        # 重新添加选中tag的输入框
        for reg in selected:
            input_field = QLineEdit('0')
            input_field.setMaximumWidth(100)
            set_button = QPushButton(f'设置 {reg}')
            set_button.clicked.connect(partial(self.set_tag_value, reg))
            self.tag_inputs[reg] = input_field
            self.tag_set_buttons[reg] = set_button
            self.tag_settings_layout.addRow(f'设置tag {reg} 值:', input_field)
            self.tag_settings_layout.addRow('', set_button)

        self.update_chart()

    def set_tag_value(self, reg):
        if not self.client.connected:
            self.statusBar.showMessage('未连接到PLC')
            return

        try:
            value = int(self.tag_inputs[reg].text())
            self.client.write_holding_register(reg, value)
            self.history.setdefault(reg, []).append((datetime.datetime.now(), value))
            if len(self.history[reg]) > self.max_points:
                self.history[reg].pop(0)
            self.update_chart()
            self.statusBar.showMessage(f'成功设置tag {reg} 为 {value}')
        except ValueError:
            self.statusBar.showMessage('请输入有效整数')
        except Exception as e:
            self.statusBar.showMessage(f'设置失败: {str(e)}')

    def reconnect(self):
        try:
            self.host = self.host_input.text()
            self.port = int(self.port_input.text())
            self.client.disconnect()
            self.client = VirtualPLCClient(self.host, self.port)
            self.connect_to_plc()
            self.plc_label.setText(f'PLC: {self.host}:{self.port}')
        except ValueError:
            self.statusBar.showMessage('端口必须是数字')
        except Exception as e:
            self.statusBar.showMessage(f'重新连接失败: {str(e)}')

    def closeEvent(self, event):
        self.client.disconnect()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern style
    app.setFont(QFont("Microsoft YaHei", 9))  # Support Chinese
    window = PLCInterface()
    window.show()
    sys.exit(app.exec_())