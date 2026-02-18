from PySide6.QtWidgets import QApplication
from MyWindow import MainWindow
from PySide6.QtGui import QFont

app = QApplication()

font = QFont()
font.setPointSize(14)
app.setFont(font)

window = MainWindow()
window.show()
app.exec()