from PySide6.QtWidgets import (
    QAbstractItemView,
    QLineEdit, QListWidget,
    QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, 
    QFormLayout, QWidget,
    QMessageBox
)
import json
from PySide6.QtCore import (
    QModelIndex,
    Qt
)
from MyRow import CopyRow, NotCopyRow
import sys

def read_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Account Manager")
        self.resize(750, 500)

        # ===== 数据加载 =====
        self.json_data = None
        self.json_file_path = "./Info.json"
        self.platform_list = []
        self.edit_rows = {}
        self.load_data()

        # ===== 顶部搜索框 =====
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索平台...")
        self.search_box.textChanged.connect(self.filter_list)

        # ===== 左侧账号列表 =====
        self.list_widget = QListWidget()
        self.list_widget.clearSelection()
        self.select_idx = -1
        self.select_platform = None
        font = self.list_widget.font()
        font.setPointSize(font.pointSize() + 2)
        font.setBold(True)
        self.list_widget.setFont(font)
        self.update_list(self.platform_list)

        # ===== 右侧详情区域 =====

        self.form_layout = QVBoxLayout()
        self.detail_widget = QWidget()
        self.detail_widget.setLayout(self.form_layout)
        self.edit_mode = False
        self.update_form_layout()

        # ===== 中心左右布局 =====
        center_layout = QHBoxLayout()
        center_layout.addWidget(self.list_widget, 1)
        center_layout.addWidget(self.detail_widget, 2)

        # ===== 主布局 =====
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.search_box)
        main_layout.addLayout(center_layout)

        self.setLayout(main_layout)

        # ===== 信号绑定 =====
        self.list_widget.currentTextChanged.connect(self.modify_selected_platform)

        # 默认选中第一个
        # if self.list_widget.count() > 0:
        #     self.list_widget.setCurrentRow(0)
    def load_data(self):
        self.json_data = read_json(self.json_file_path)
        self.platform_list = [item["platform"] for item in self.json_data]

    def modify_selected_platform(self, text):
        if self.edit_mode:
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle("注意")
            msg_box.setText(f"当前正在编辑 {self.select_platform} 的账户信息，切换平台将会丢失未保存的更改。确认切换平台吗？")
            yes_btn = msg_box.addButton("继续", QMessageBox.AcceptRole)
            no_btn  = msg_box.addButton("取消", QMessageBox.RejectRole)
            msg_box.exec()
            
            if msg_box.clickedButton() == no_btn:
                # self.edit_mode = False
                # self.list_widget.blockSignals(True)
                # if self.select_platform:
                #     self.list_widget.setCurrentItem(self.list_widget.findItems(self.select_platform, Qt.MatchFlag.MatchExactly)[0])
                # else:
                #     self.list_widget.clearSelection()
                # self.list_widget.blockSignals(False)
                return
        
        self.edit_mode = False
        for idx, item in enumerate(self.json_data):
            if item["platform"] == text:
                self.select_idx = idx
                self.select_platform = text
                self.update_form_layout()
                return
        
        if text == "添加新账户":
            self.select_idx = -2
            self.select_platform = "新建账户"
            self.add_new_platform()
            return

        self.select_idx = -1
        self.update_form_layout()

    def filter_list(self, text):
        filtered = [key for key in self.platform_list if text.lower() in key.lower()]
        self.list_widget.clearSelection()
        self.list_widget.clear()
        self.select_idx = -1
        self.select_platform = None
        self.update_list(filtered)

    def update_list(self, platform_list):
        self.list_widget.clear()
        self.list_widget.addItem("添加新账户")
        for item in platform_list:
            self.list_widget.addItem(item)

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())
                item.layout().deleteLater()

    def update_form_layout(self):
        self.clear_layout(self.form_layout)

        if self.select_idx == -1:
            label = QLabel("未选择平台，请从左侧列表中选择一个平台查看详情。")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.form_layout.addWidget(label)
            return
        
        headers = ["UID：", "账号：", "用户名：", "密码：", "电话号码：", "邮箱："]
        items_name = ["uid", "account", "username", "password", "phone_number", "email"]
        dict_data = self.json_data[self.select_idx]["info"]
        platform_name = self.json_data[self.select_idx]["platform"]

        form = QFormLayout()
        form.addRow("平台：", QLabel(platform_name))
        for h, k in zip(headers, items_name):
            row_widget = CopyRow(str(dict_data.get(k, "")))
            form.addRow(h, row_widget)

        self.form_layout.addLayout(form)

        btn_layout = QHBoxLayout()
        edi_btn = QPushButton("编辑")
        edi_btn.clicked.connect(self.edit_platform_info)
        del_btn = QPushButton("删除该账户")
        del_btn.clicked.connect(self.delete_platform_info)
        btn_layout.addWidget(edi_btn)
        btn_layout.addWidget(del_btn)
        self.form_layout.addLayout(btn_layout)

    def delete_platform_info(self):
        if self.select_idx == -1:
            return

        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle("注意")
        msg_box.setText(f"请谨慎考虑，确认删除 {self.select_platform} 账户吗？")
        yes_btn = msg_box.addButton("确认", QMessageBox.AcceptRole)
        no_btn  = msg_box.addButton("取消", QMessageBox.RejectRole)
        msg_box.exec()

        if msg_box.clickedButton() == no_btn:
            return

        msg_box2 = QMessageBox(self)
        msg_box2.setIcon(QMessageBox.Icon.Warning)
        msg_box2.setWindowTitle("注意")
        msg_box2.setText(f"删除后无法找回，确认删除 {self.select_platform} 账户吗？")
        yes_btn = msg_box2.addButton("确认", QMessageBox.AcceptRole)
        no_btn  = msg_box2.addButton("取消", QMessageBox.RejectRole)
        msg_box2.exec()

        if msg_box2.clickedButton() == no_btn:
            return

        del self.json_data[self.select_idx]

        with open(self.json_file_path, "w", encoding="utf-8") as f:
            json.dump(self.json_data, f, ensure_ascii=False, indent=4)

        self.list_widget.clearSelection()
        self.select_idx = -1
        self.select_platform = None
        self.load_data()
        self.update_list(self.platform_list)
        self.update_form_layout()

    def edit_platform_info(self):
        if self.select_idx == -1:
            return

        self.edit_mode = True
        self.clear_layout(self.form_layout)

        headers = ["UID：", "账号：", "用户名：", "密码：", "电话号码：", "邮箱："]
        items_name = ["uid", "account", "username", "password", "phone_number", "email"]
        dict_data = self.json_data[self.select_idx]["info"]
        platform_name = self.json_data[self.select_idx]["platform"]

        form = QFormLayout()
        form.addRow("平台：", QLabel(platform_name))
        self.edit_rows = {}
        for h, k in zip(headers, items_name):
            row_widget = NotCopyRow(str(dict_data.get(k, "")))
            form.addRow(h, row_widget)
            self.edit_rows[k] = row_widget

        self.form_layout.addLayout(form)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_platform_info)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.cancel_edit)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        self.form_layout.addLayout(btn_layout)

    def save_platform_info(self):
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle("注意")
        msg_box.setText(f"确认保存对当前 {self.select_platform} 账户信息的修改？")
        yes_btn = msg_box.addButton("确认", QMessageBox.AcceptRole)
        no_btn  = msg_box.addButton("取消", QMessageBox.RejectRole)
        msg_box.exec()

        if msg_box.clickedButton() == no_btn:
            return

        for k, row_widget in self.edit_rows.items():
            self.json_data[self.select_idx]["info"][k] = row_widget.value.text()

        with open(self.json_file_path, "w", encoding="utf-8") as f:
            json.dump(self.json_data, f, ensure_ascii=False, indent=4)

        self.edit_mode = False
        self.update_form_layout()

    def cancel_edit(self):
        self.edit_mode = False
        self.update_form_layout()

    def add_new_platform(self):
        self.edit_mode = True
        self.clear_layout(self.form_layout)

        headers = ["平台：", "UID：", "账号：", "用户名：", "密码：", "电话号码：", "邮箱："]
        items_name = ["platform", "uid", "account", "username", "password", "phone_number", "email"]
        new_dict = {"platform": "", "info":{k:"" for k in items_name if k != "platform"}}

        form = QFormLayout()
        self.edit_rows = {}
        for h, k in zip(headers, items_name):
            row_widget = NotCopyRow("")
            form.addRow(h, row_widget)
            self.edit_rows[k] = row_widget

        self.form_layout.addLayout(form)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_add)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.cancel_add)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        self.form_layout.addLayout(btn_layout)

    def save_add(self):
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle("注意")
        msg_box.setText(f"确认添加新账户 {self.edit_rows['platform'].value.text()} 吗？")
        yes_btn = msg_box.addButton("确认", QMessageBox.AcceptRole)
        no_btn  = msg_box.addButton("取消", QMessageBox.RejectRole)
        msg_box.exec()

        if msg_box.clickedButton() == no_btn:
            return

        new_dict = {"platform": self.edit_rows["platform"].value.text(), 
                    "info":{k: row.value.text() for k, row in self.edit_rows.items() if k != "platform"}}
        self.json_data.append(new_dict)

        with open(self.json_file_path, "w", encoding="utf-8") as f:
            json.dump(self.json_data, f, ensure_ascii=False, indent=4)

        self.edit_mode = False
        self.list_widget.clearSelection()
        self.select_idx = -1
        self.select_platform = None
        self.load_data()
        self.update_list(self.platform_list)
        self.update_form_layout()

    def cancel_add(self):
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle("注意")
        msg_box.setText(f"确定要取消添加新账户吗？")
        yes_btn = msg_box.addButton("确定取消", QMessageBox.AcceptRole)
        no_btn  = msg_box.addButton("反悔取消", QMessageBox.RejectRole)
        msg_box.exec()

        if msg_box.clickedButton() == no_btn:
            return
        
        self.edit_mode = False
        self.list_widget.clearSelection()
        self.select_idx = -1
        self.select_platform = None
        self.update_form_layout()