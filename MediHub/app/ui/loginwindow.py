from PyQt6.QtGui import QPixmap, QAction, QIcon
from PyQt6.QtCore import Qt
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QCheckBox,
    QMessageBox,
    QFrame,
)

from infrastructure.database import Database

from utils.session import session

CURRENT_FILE = Path(__file__).resolve()
APP_DIR = CURRENT_FILE.parent.parent      # app/
LOGO_PATH = APP_DIR / "assets" / "logo" / "medihublogo.png"
EYE_ICON = APP_DIR / "assets" / "eye.png"
EYE_OFF_ICON = APP_DIR / "assets" / "eye-off.png"


class LoginWindow(QWidget):
    def _toggle_password_visibility(self):
        if self._password_visible:
            self._password_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self._toggle_password_action.setIcon(QIcon(str(EYE_ICON)))
        else:
            self._password_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self._toggle_password_action.setIcon(QIcon(str(EYE_OFF_ICON)))

        self._password_visible = not self._password_visible

    def __init__(self, controller):
        super().__init__()
        self.__controller = controller
        self.setWindowTitle("MediHub - Login")
        
        screen = QApplication.primaryScreen().geometry()
        self.setFixedSize(screen.width(), screen.height())
        
        self.setObjectName("rootWindow")

        self._build_ui()
        self._apply_styles()

        self.__db = Database()

    # ------------- UI construction -------------
    def _build_ui(self):
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.setStretch(0, 1)  # Left panel stretch factor
        root_layout.setStretch(1, 1)  # Right panel stretch factor

        # Left branding panel
        left_panel = QWidget()
        left_panel.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(40, 40, 40, 40)
        left_layout.setSpacing(10)

        # Logo 
        logo = QLabel()
        pixmap = QPixmap(str(LOGO_PATH))
        logo.setPixmap(pixmap.scaled(490, 490, 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("logoCircle")

        title_label = QLabel("MediHub")
        title_label.setObjectName("brandTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        tagline = QLabel("Modern, secure access to your medical platform.")
        tagline.setObjectName("tagline")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setWordWrap(True)

        left_layout.addStretch(1)
        left_layout.addWidget(logo, 0, Qt.AlignmentFlag.AlignHCenter)
        left_layout.addSpacing(16)
        left_layout.addWidget(title_label)
        left_layout.addWidget(tagline)
        left_layout.addStretch(3)

        footer = QLabel("© MediHub · All rights reserved")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(footer)

        # Right login panel
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(80, 40, 80, 40)
        right_layout.setSpacing(0)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        right_layout.addStretch(1)

        card_shadow = QFrame()
        card_shadow.setObjectName("cardShadow")
        card_shadow_layout = QVBoxLayout(card_shadow)
        card_shadow_layout.setContentsMargins(8, 8, 8, 8)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(10)

        # Heading
        heading = QLabel("Welcome!")
        heading.setObjectName("heading")

        subheading = QLabel("Sign in with your credentials to access MediHub.")
        subheading.setObjectName("subheading")
        subheading.setWordWrap(True)

        card_layout.addWidget(heading)
        card_layout.addWidget(subheading)
        card_layout.addSpacing(12)

        # Username
        username_label = QLabel("Username")
        username_label.setObjectName("fieldLabel")
        self._username_edit = QLineEdit()
        self._username_edit.setObjectName("textInput")
        self._username_edit.setMinimumHeight(38)
        self._username_edit.setPlaceholderText("Enter your username")

        card_layout.addWidget(username_label)
        card_layout.addWidget(self._username_edit)

        # Password
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")

        self._password_edit = QLineEdit()
        self._password_edit.setObjectName("textInput")
        self._password_edit.setMinimumHeight(38)
        self._password_edit.setPlaceholderText("Enter your password")
        self._password_edit.setEchoMode(QLineEdit.EchoMode.Password)

        # --- Eye icon inside the input ---
        self._password_visible = False

        self._toggle_password_action = QAction(self)
        self._toggle_password_action.setIcon(QIcon(str(EYE_ICON)))
        self._toggle_password_action.triggered.connect(self._toggle_password_visibility)

        self._password_edit.addAction(
            self._toggle_password_action,
            QLineEdit.ActionPosition.TrailingPosition
        )

        card_layout.addWidget(password_label)
        card_layout.addWidget(self._password_edit)


        # Error warning
        self._error_label = QLabel(" ")
        self._error_label.setObjectName("errorLabel")
        self._error_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        card_layout.addWidget(self._error_label)

        # Options row
        options_row = QHBoxLayout()
        self._remember_me_check = QCheckBox("Remember me")
        self._remember_me_check.setObjectName("rememberCheck")
        self._remember_me_check.setChecked(True)

        forgot_button = QPushButton("Forgot password?")
        forgot_button.setObjectName("linkButton")
        forgot_button.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot_button.setFlat(True)
        forgot_button.clicked.connect(self._on_forgot_password)

        signup_button = QPushButton("No account? Sign up")
        signup_button.setObjectName("linkButton")
        signup_button.setCursor(Qt.CursorShape.PointingHandCursor)
        signup_button.setFlat(True)
        signup_button.clicked.connect(self._on_signup_clicked)

        options_row.addWidget(self._remember_me_check)
        options_row.addStretch(1)
        options_row.addWidget(forgot_button)
        options_row.addWidget(signup_button)
        card_layout.addLayout(options_row)

        # Login button
        self._login_button = QPushButton("Sign in")
        self._login_button.setObjectName("primaryButton")
        self._login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._login_button.clicked.connect(self._on_login_clicked)
        card_layout.addWidget(self._login_button)

        # Info text
        info_label = QLabel(
            "Access is restricted to authorized MediHub doctors, staff, and patients."
        )
        info_label.setObjectName("infoLabel")
        info_label.setWordWrap(True)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addSpacing(6)
        card_layout.addWidget(info_label)

        card_shadow_layout.addWidget(card)
        right_layout.addWidget(card_shadow)
        right_layout.addStretch(1)

        root_layout.addWidget(left_panel)
        root_layout.addWidget(right_panel)

        # Keyboard: Enter triggers login
        self._username_edit.returnPressed.connect(self._on_login_clicked)
        self._password_edit.returnPressed.connect(self._on_login_clicked)

    # ------------- Styling -------------
    def _apply_styles(self):
        self.setStyleSheet("""
            QWidget#rootWindow {
                background-color: #ffffff;
                color: #333333;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10pt;
            }

            QWidget#leftPanel {
                background-color: #e3f2fd;
                min-width: 620px;
                padding: 70px;
            }

            QLabel#logoCircle {
                color: white;
                border-radius: 100%;
                min-width: 500px;
                min-height: 500px;
                max-width: 500px;
                max-height: 500px;
            }

            QLabel#brandTitle {
                color: #1976d2;
                font-size: 42px;
                font-weight: 700;
            }

            QLabel#tagline {
                color: #666666;
                font-size: 20px;
            }

            QLabel#footer {
                color: #888888;
                font-size: 18px;
            }

            QWidget#rightPanel {
                background-color: #ffffff;
            }

            QFrame#cardShadow {
                background-color: #f5f5f5;
                border-radius: 18px;
                min-width: 530px;
                max-width: 530px;
            }

            QFrame#card {
                background-color: #ffffff;
                border-radius: 16px;
                min-width: 510px;
                min-height: 550px;
                max-width: 510px;
                max-height: 550px;
            }

            QLabel#heading {
                color: #1976d2;
                font-size: 32px;
                font-weight: 700;
            }

            QLabel#subheading {
                color: #666666;
                font-size: 14px;
            }

            QLabel#fieldLabel {
                color: #333333;
                font-size: 14px;
                margin-top: 25px;
            }

            QLabel#errorLabel {
                color: #ff0000;
                font-size: 12px;
                margin-bottom: 2px;
                font-style: italic;
            }

            QLineEdit#textInput {
                background-color: #ffffff;
                color: #333333;
                border: 1px solid #2196f3;
                border-radius: 6px;
                padding: 6px 30px 6px 8px;  /* top, right, bottom, left */
                selection-background-color: #2196f3;
            }

            QLineEdit#textInput:focus {
                border: 2px solid #2196f3;
            }

            QCheckBox#rememberCheck,
            QCheckBox#showPasswordCheck {
                color: #666666;
                font-size: 14px;
            }

            QPushButton#linkButton {
                color: #2196f3;
                font-size: 14px;
                text-decoration: underline;
                padding: 0;
            }

            QPushButton#linkButton:hover {
                color: #1976d2;
            }

            QPushButton#primaryButton {
                background-color: #2196f3;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 15px;
                font-weight: 600;
                margin-top: 20px;
                min-height: 10px;
                font-size: 16px;
            }

            QPushButton#primaryButton:hover {
                background-color: #1976d2;
            }

            QPushButton#primaryButton:pressed {
                background-color: #1565c0;
            }

            QLabel#infoLabel {
                color: #888888;
                font-size: 12px;
            }
        """)

    # ------------- Logic / events -------------
    def get_username(self) -> str:
        """Return the trimmed username entered in the form."""
        return self._username_edit.text().strip()

    def get_password(self) -> str:
        """Return the trimmed password entered in the form."""
        return self._password_edit.text().strip()

    def is_remember_me_checked(self) -> bool:
        """Indicate whether the user chose to be remembered."""
        return self._remember_me_check.isChecked()

    def clear_credentials(self) -> None:
        """Clear username and password fields."""
        self._username_edit.clear()
        self._password_edit.clear()

    def set_login_enabled(self, enabled: bool) -> None:
        """Enable or disable the login button."""
        self._login_button.setEnabled(enabled)

    def _on_forgot_password(self):
        QMessageBox.information(
            self,
            "Forgot password",
            "Please contact your system administrator to reset your credentials.",
        )

    def _on_signup_clicked(self):
        self.__controller.show_signup_window()
        self.close()

    def _on_login_clicked(self):
        username = self.get_username()
        password = self.get_password()

        if not username or not password:
            self._error_label.setText("Please enter both username and password.")
            return

        # TODO: Replace with real authentication (DB/API)
        if self._authenticate(username, password):
            self.accept_login()
        else:
            self._error_label.setText("Invalid username or password. Please try again.")

    def _authenticate(self, username: str, password: str) -> bool:
        # Placeholder authentication – replace with database/API check
        return self.__db.is_user_exists(username, password)

    def accept_login(self):
        """
        Called when login succeeds. For now we just close the login window.
        main.py will decide what to open next.
        """
        username = self.get_username()
        role = self.__db.getRole(username)

        session.username = username
        session.role = role
        session.user_id = self.__db.get_user_id(username)
        
        print(session.username)

        self.__controller.show_patient_dashboard()
        if role == "Patient":
            self.__controller.show_patient_dashboard()
        elif role == "Doctor":
            self.__controller.show_doctor_dashboard()
        elif role == "Staff":
            self.__controller.show_staff_dashboard()
        else:
            # Fallback to patient dashboard if role is not found
            self.__controller.show_patient_dashboard()
        

        self.close()
        