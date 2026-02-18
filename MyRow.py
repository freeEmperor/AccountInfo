from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import (
    QApplication, QWidget,
    QLineEdit, QPushButton,
    QHBoxLayout, QLabel
)
from MyToast import Toast

class CopyRow(QWidget):
    """右侧：值 + 复制按钮"""
    def __init__(self, text="", parent=None):
        super().__init__(parent)

        self.value = QLineEdit(text)
        self.value.setReadOnly(True)
        self.value.setPlaceholderText("无")

        self.copy_btn = QPushButton("复制")
        self.copy_btn.setFixedWidth(50)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.value)
        layout.addWidget(self.copy_btn)

        self.copy_btn.clicked.connect(self.copy)

    def set_text(self, text):
        self.value.setText(text)

    def copy(self):
        QApplication.clipboard().setText(self.value.text())
        toast = Toast(self, "已复制", 500)
        toast.show_toast()

class NotCopyRow(QWidget):
    """右侧：值 + 复制按钮"""
    def __init__(self, text="", parent=None):
        super().__init__(parent)

        self.value = QLineEdit(text)
        self.value.setReadOnly(False)
        self.value.setPlaceholderText("无")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.value)

    def set_text(self, text):
        self.value.setText(text)