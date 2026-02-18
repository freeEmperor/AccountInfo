from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtCore import QPropertyAnimation



class Toast(QWidget):
    def __init__(self, parent=None, message="提示", duration=2000):
        super().__init__(parent)

        # 无边框 + 置顶 + 不抢焦点
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.Tool |
            Qt.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.finished.connect(self.close)

        layout = QVBoxLayout(self)
        label = QLabel(message)
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 10))
        label.setStyleSheet("""
            QLabel {
                color: white;
                padding: 10px 20px;
                background-color: rgba(0, 0, 0, 180);
                border-radius: 10px;
            }
        """)
        layout.addWidget(label)

        self.adjustSize()

        # 自动关闭
        QTimer.singleShot(duration, self.fade_out)

    def fade_out(self):
        self.animation.start()

    def show_toast(self):
        if self.parent():
            parent = self.parent()

            # 获取父窗口内部区域
            parent_rect = parent.rect()

            # 计算中心位置（相对于父窗口）
            x = (parent_rect.width() - self.width()) // 2
            y = (parent_rect.height() - self.height()) // 2

            # 转换为屏幕坐标
            global_pos = parent.mapToGlobal(parent_rect.topLeft())
            self.move(global_pos.x() + x, global_pos.y() + y)

        self.show()