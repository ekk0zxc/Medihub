from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame,
    QScrollArea,
    QDialog,
    QComboBox,
)
class StaffWindow(QWidget) :
    def __init__(self, controller) :
        self.__controller = controller
        self.setWindowTitle("MediHub - Signup")
        
        screen = QApplication.primaryScreen().geometry()
        self.setFixedSize(screen.width(), screen.height()-135)

        self.setObjectName("rootWindow")

        self._build_ui()
        self._apply_styles()

    def _build_ui(self) :
        pass

    def _apply_styles(self) :
        pass