# operation_frame.py
import os
import sys

from PyQt5.QtWidgets import QFrame, QTableWidget, QTableWidgetItem, QLabel, QAbstractItemView
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class OperationFrame(QFrame):
    # 定义信号，用于传递图像路径到 ResultFrame
    display_image = pyqtSignal(str)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        self.detection_results = []  # 存储所有检测结果

    def init_ui(self):
        """初始化操作框架的UI，去除按钮并调整大小"""
        self.setStyleSheet("background-color: white; border: 2px solid white;")
        # 调整检测结果界面大小，使其更小，不遮盖图片显示
        self.setGeometry(1570, 100, 770, 850)  # 位置(x=1570, y=100)，大小(宽=770, 高=850)

        # 创建标题
        title = QLabel("检测结果", self)
        title.setFont(QFont("仿宋", 18))
        title.setAlignment(Qt.AlignCenter)
        title.setGeometry(0, 10, self.width(), 40)  # 标题位置和大小
        title.setStyleSheet("color: black; font-weight: bold;")

        # 创建表格（不包含任何按钮）
        self.init_table()

    def init_table(self):
        """初始化表格组件，调整大小以适应框架"""
        self.table = QTableWidget(self)
        self.table.setColumnCount(3)  # 保持三列：序号、路径、尺寸
        self.table.setHorizontalHeaderLabels(["序号", "结果保存路径", "尺寸(宽x高)"])

        # 表格位置和大小，适应较小的框架
        self.table.setGeometry(5, 60, 770, 780)  # 表格高度减小到220

        # 表格样式设置
        self.table.horizontalHeader().setStyleSheet("""
            QHeaderView::section {
                background-color: #f0f0f0;
                color: black;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                border: 1px solid #ddd;
            }
        """)

        # 表格选择行为
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)

        # 启用右键菜单
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)

        # 调整列宽
        self.table.setColumnWidth(0, 80)  # 序号列
        self.table.setColumnWidth(1, 450)  # 路径列
        self.table.setColumnWidth(2, 220)  # 尺寸列

        # 表格项双击事件（用于显示图片）
        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)

    def new_detection_result(self, results):
        """添加新的检测结果"""
        self.detection_results.extend(results)
        self.update_table(results)

    def update_table(self, new_results):
        """更新表格数据"""
        for result in new_results:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)

            # 序号列
            item = QTableWidgetItem(str(row_position + 1))
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_position, 0, item)

            # 图片路径列
            item = QTableWidgetItem(result["路径"])
            self.table.setItem(row_position, 1, item)

            # 尺寸信息列
            if "尺寸" in result:
                item = QTableWidgetItem(result["尺寸"])
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row_position, 2, item)
            else:
                item = QTableWidgetItem("未知")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row_position, 2, item)

    def on_cell_double_clicked(self, row, column):
        """双击表格项显示对应的图片"""
        image_path_item = self.table.item(row, 1)
        if image_path_item:
            image_path = image_path_item.text()
            if os.path.exists(image_path):
                self.display_image.emit(image_path)  # 发送信号显示图片

    def show_context_menu(self, position):
        """右键菜单功能保持不变"""
        from PyQt5.QtWidgets import QMenu, QAction, QMessageBox
        menu = QMenu()
        open_action = QAction("打开文件", self)
        open_folder_action = QAction("打开文件夹", self)

        open_action.triggered.connect(self.open_selected_file)
        open_folder_action.triggered.connect(self.open_selected_folder)

        menu.addAction(open_action)
        menu.addAction(open_folder_action)
        menu.exec_(self.table.mapToGlobal(position))

    def open_selected_file(self):
        """打开选中行对应的文件"""
        selected_items = self.table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            file_path = self.table.item(row, 1).text()
            if os.path.exists(file_path):
                if sys.platform.startswith('win'):
                    os.startfile(file_path)
                elif sys.platform.startswith('darwin'):
                    os.system(f'open "{file_path}"')
                else:
                    os.system(f'xdg-open "{file_path}"')

    def open_selected_folder(self):
        """打开选中行对应的文件夹"""
        selected_items = self.table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            file_path = self.table.item(row, 1).text()
            if os.path.exists(file_path):
                folder_path = os.path.dirname(file_path)
                if sys.platform.startswith('win'):
                    os.startfile(folder_path)
                elif sys.platform.startswith('darwin'):
                    os.system(f'open "{folder_path}"')
                else:
                    os.system(f'xdg-open "{folder_path}"')