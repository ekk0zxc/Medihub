import sys
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
from ui.loginwindow import LoginWindow
from ui.signupwindow import SignupWindow
from ui.patientdashboard import PatientDashboard
from infrastructure.database import Database
from PyQt6.QtGui import QGuiApplication

class AppController:
    def __init__(self):
        self._login_window = None
        self._signup_window = None
        self._patient_dashboard = None
        self.app = QApplication.instance()
        if not self.app:
            self.app = QApplication(sys.argv)

    def show_login_window(self):
        if self._login_window is None:
            self._login_window = LoginWindow(controller=self)
            self._login_window.show()
        else:
            self._login_window.show()
            self._login_window.activateWindow()
            self._login_window.raise_()

    def show_signup_window(self):
        if self._signup_window is None:
            self._signup_window = SignupWindow(controller=self)
            self._signup_window.show()
        else:
            self._signup_window.show()
            self._signup_window.activateWindow()
            self._signup_window.raise_()

    def show_patient_dashboard(self):
        if self._patient_dashboard is None:
            self._patient_dashboard = PatientDashboard(controller=self)
            self._patient_dashboard.show()
        else:
            self._patient_dashboard.show()
            self._patient_dashboard.activateWindow()
            self._patient_dashboard.raise_()

    def cleanup(self):
        # Clean up windows
        if self._login_window:
            self._login_window.close()
            self._login_window = None
        if self._signup_window:
            self._signup_window.close()
            self._signup_window = None
        if self._patient_dashboard:
            self._patient_dashboard.close()
            self._patient_dashboard = None

    def migrate(self):
        self.__db = Database()
        self.__db.migrate()

    def seed(self):
        self.__db = Database()
        self.__db.seed()


def main():
    app = QApplication(sys.argv)
    QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Light)
    controller = AppController()
    controller.show_login_window()
    controller.migrate()
    controller.seed()
    ret = app.exec()
    # Cleanup before exiting
    controller.cleanup()
    sys.exit(ret)


if __name__ == "__main__":
    main()