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
    QStyle
)

import re
from utils.validator import Validator

from argon2 import PasswordHasher
ph = PasswordHasher()

from domain.patient import Patient
from domain.doctor import Doctor
from domain.staff import Staff

from utils.notification import Notification

CURRENT_FILE = Path(__file__).resolve()
APP_DIR = CURRENT_FILE.parent.parent      # app/
LOGO_PATH = APP_DIR / "assets" / "logo" / "medihublogo.png"


class SignupWindow(QDialog):
    def __init__(self, controller):
        super().__init__()
        self.__controller = controller
        self.setWindowTitle("MediHub - Signup")
        
        screen = QApplication.primaryScreen().geometry()
        self.setGeometry(0,0,0,0)
        self.setFixedSize(screen.width(), screen.height()-80)

        self.setObjectName("rootWindow")

        self._build_ui()
        self._apply_styles()

    def _build_ui(self) :
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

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

        # Right signup panel (scrollable)
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(40, 20, 40, 10)
        right_layout.setSpacing(0)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        right_layout.addStretch(1)

        # Scroll area around card
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setObjectName("scrollArea")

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
        heading = QLabel("Create an account")
        heading.setObjectName("heading")

        subheading = QLabel("Sign up with your information to access MediHub.")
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
        self._username_edit.setPlaceholderText("Enter your username")

        card_layout.addWidget(username_label)
        card_layout.addWidget(self._username_edit)

        # Password
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")
        self._password_edit = QLineEdit()
        self._password_edit.setObjectName("textInput")
        self._password_edit.setPlaceholderText("Enter your password")
        self._password_edit.setEchoMode(QLineEdit.EchoMode.Password)

        card_layout.addWidget(password_label)
        card_layout.addWidget(self._password_edit)

        # Confirm Password
        confirm_password_label = QLabel("Confirm Password")
        confirm_password_label.setObjectName("fieldLabel")
        self._confirm_password_edit = QLineEdit()
        self._confirm_password_edit.setObjectName("textInput")
        self._confirm_password_edit.setPlaceholderText("Confirm your password")
        self._confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)

        card_layout.addWidget(confirm_password_label)
        card_layout.addWidget(self._confirm_password_edit)
        
        firstname_label = QLabel("First Name")
        firstname_label.setObjectName("fieldLabel")
        self._firstname_edit = QLineEdit()
        self._firstname_edit.setObjectName("textInput")
        self._firstname_edit.setPlaceholderText("Enter your first name")

        card_layout.addWidget(firstname_label)
        card_layout.addWidget(self._firstname_edit)

        lastname_label = QLabel("Last Name")
        lastname_label.setObjectName("fieldLabel")
        self._lastname_edit = QLineEdit()
        self._lastname_edit.setObjectName("textInput")
        self._lastname_edit.setPlaceholderText("Enter your last name")

        card_layout.addWidget(lastname_label)
        card_layout.addWidget(self._lastname_edit)

        birthday_label = QLabel("Birthday")
        birthday_label.setObjectName("fieldLabel")
        self._birthday_edit = QLineEdit()
        self._birthday_edit.setObjectName("textInput")
        self._birthday_edit.setPlaceholderText("Enter your birthday (YYYY-MM-DD)")

        card_layout.addWidget(birthday_label)
        card_layout.addWidget(self._birthday_edit)

        sex_label = QLabel("Sex")
        sex_label.setObjectName("fieldLabel")
        self._sex_combo = QComboBox()
        self._sex_combo.setObjectName("comboBox")
        
        self._sex_combo.setFixedHeight(self._firstname_edit.height())

        # Make it behave like a text field
        self._sex_combo.setEditable(True)
        self._sex_combo.lineEdit().setReadOnly(True)
        self._sex_combo.lineEdit().setPlaceholderText("Select Sex")

        # Items (empty first = placeholder)
        self._sex_combo.addItems(["", "Male", "Female"])
        self._sex_combo.setCurrentIndex(0)

        # Change text color depending on selection
        self._sex_combo.currentTextChanged.connect(
            lambda text: self._sex_combo.lineEdit().setStyleSheet(
                "color: #333333;" if text else "color: #9e9e9e;"
            )
        )

        card_layout.addWidget(sex_label)
        card_layout.addWidget(self._sex_combo)

        contact_label = QLabel("Contact Number")
        contact_label.setObjectName("fieldLabel")
        self._contact_edit = QLineEdit()
        self._contact_edit.setObjectName("textInput")
        self._contact_edit.setPlaceholderText("Enter your contact number")

        card_layout.addWidget(contact_label)
        card_layout.addWidget(self._contact_edit)

        email_label = QLabel("Email")
        email_label.setObjectName("fieldLabel")
        self._email_edit = QLineEdit()
        self._email_edit.setObjectName("textInput")
        self._email_edit.setPlaceholderText("Enter your email address")

        card_layout.addWidget(email_label)
        card_layout.addWidget(self._email_edit)

        # Error warning
        self._error_label = QLabel(" ")
        self._error_label.setObjectName("errorLabel")
        self._error_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        card_layout.addWidget(self._error_label)

        # Signup button
        self._signup_button = QPushButton("Sign up")
        self._signup_button.setObjectName("signUpButton")
        self._signup_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._signup_button.clicked.connect(self._on_signup_clicked)
        card_layout.addWidget(self._signup_button)

        signin_button = QPushButton("Already have an account? Sign in")
        signin_button.setObjectName("linkButton")
        signin_button.setCursor(Qt.CursorShape.PointingHandCursor)
        signin_button.setFlat(True)
        signin_button.clicked.connect(self._on_signin_clicked)

        card_shadow_layout.addWidget(card)
        scroll_area.setWidget(card_shadow)
        right_layout.addWidget(scroll_area)
        right_layout.addWidget(signin_button)
        right_layout.addStretch(1)


        root_layout.addWidget(left_panel)
        root_layout.addWidget(right_panel)

    def _apply_styles(self) :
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

            QScrollArea#scrollArea {
                border: none;
                background-color: #ffffff;
                margin-bottom: 20px;
                min-width: 500px;
                min-height: 700px;
                max-width: 500px;
                max-height: 700px;
            }

            QWidget#rightPanel {
                background-color: #ffffff;
            }

            QFrame#cardShadow {
                background-color: #ffffff;
                border-radius: 16px;
            }

            QFrame#card {
                background-color: #ffffff;
                border-radius: 16px;
            }

            QLabel#heading {
                color: #1976d2;
                font-size: 40px;
                font-weight: 700;
            }

            QLabel#subheading {
                color: #666666;
                font-size: 16px;
            }

            QLabel#fieldLabel {
                color: #333333;
                font-size: 14px;
                margin-top: 10px;
                margin-bottom: 2px;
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
                padding: 6px 8px;
                selection-background-color: #2196f3;
                min-height: 25px;
            }

            QLineEdit#textInput:focus {
                border: 2px solid #2196f3;
            }
           
            QComboBox#comboBox:editable {
                background-color: #ffffff;
                border: 1px solid #2196f3;
                border-radius: 6px;
                padding: 0px;
                min-height: 37px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10pt;
            }

            QComboBox#comboBox QLineEdit {
                background-color: transparent;
                color: #9e9e9e;
                border: none;
                padding: 6px 8px;
                min-height: 25px;
            }

            QComboBox#comboBox:editable:focus {
                border: 2px solid #2196f3;
            }

            QComboBox#comboBox QLineEdit:focus {
                color: #333333;
            }

            QComboBox#comboBox::drop-down {
                border: none;
                width: 24px;
            }

            QComboBox#comboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #2196f3;
                margin-right: 8px;
            }

            QComboBox#comboBox QAbstractItemView {
                background-color: #ffffff;
                color: #333333;
                selection-background-color: #e3f2fd;
                selection-color: #1976d2;
                border: 1px solid #2196f3;
                outline: 0;
                font-size: 10pt;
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

            QPushButton#signUpButton {
                background-color: #2196f3;
                min-height: 25px;
                font-size: 16px;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px;
                font-weight: 600;
                margin-top: 20px;
            }

            QPushButton#signUpButton:hover {
                background-color: #1976d2;
            }

            QPushButton#signUpButton:pressed {
                background-color: #1565c0;
            }

            QLabel#infoLabel {
                color: #888888;
                font-size: 9px;
            }
        """)

    def _on_signup_clicked(self):
        sex_value = self.get_sex()
        print(f"Debug - Sex value: '{sex_value}'")
        if self.validate_fields() :
            username = self.get_username()
            password = self.get_password()
            firstname = self.get_firstname()
            lastname = self.get_lastname()
            birthday = self.get_birthday()
            sex = self.get_sex()
            contact = self.get_contact()
            email = self.get_email()

            new_patient = Patient(firstname, lastname, birthday, sex, contact, email, username, password)

            if new_patient.is_username_exists(username) :
                QMessageBox.warning(self, "Error", "User already exists")
                return

            try :
                new_patient.create()
                welcome_message = f"""Hello, {firstname}! and welcome to MediHub.
                    Your patient account has been successfully created. You may now:
                    • Schedule medical consultations
                    • View and download your medical records
                    • Track your appointments and updates

                    We’re here to support your healthcare journey.
                    """
                Notification.send_email(
                    "Your MediHub Patient Account is now ready!", 
                    welcome_message, 
                    email
                )
            except Exception as e :
                QMessageBox.critical(self, "Error", "Error creating account.")
                return

            self.clear_fields()
            QMessageBox.information(self, "Success", "Account created successfully")
            self.close()
            self.__controller.show_login_window()
            
    def _on_signin_clicked(self) :
        self.__controller.show_login_window()
        self.close()
    
    # Getters
    def get_username(self):
        return self._username_edit.text()

    def get_password(self):
        return self._password_edit.text()

    def get_confirm_password(self):
        return self._confirm_password_edit.text()

    def get_firstname(self):
        return self._firstname_edit.text()

    def get_lastname(self):
        return self._lastname_edit.text()

    def get_birthday(self):
        return self._birthday_edit.text()

    def get_sex(self):
        # Return the selected text, but not the placeholder "Select Sex"
        if self._sex_combo.currentIndex() == 0:
            return ""  # Return empty string if placeholder is selected
        return self._sex_combo.currentText()

    def get_contact(self):
        return self._contact_edit.text()

    def get_email(self):
        return self._email_edit.text()

    # Clear all input fields
    def clear_fields(self) :
        self._username_edit.clear()
        self._password_edit.clear()
        self._firstname_edit.clear()
        self._lastname_edit.clear()
        self._birthday_edit.clear()
        self._sex_combo.setCurrentIndex(0)  # Reset to placeholder
        self._contact_edit.clear()
        self._email_edit.clear()

    # Validate all input fields and return True if valid, False otherwise.
    def validate_fields(self) :
        username = self.get_username()
        password = self.get_password()
        confirm_password = self.get_confirm_password()
        firstname = self.get_firstname()
        lastname = self.get_lastname()
        birthday = self.get_birthday()
        sex = self.get_sex()
        contact = self.get_contact()
        email = self.get_email()

        if not username or not password or not confirm_password or not firstname or not lastname or not birthday or not sex or not contact or not email :
            self._error_label.setText("All fields are required. Please fill in all fields.")
            return False

        if not Validator.is_valid_username(username):
            self._error_label.setText("Username must be at least 5 characters long.")
            return False

        if len(password) < 8 or len(password) > 20:
            self._error_label.setText("Password must be between 8 and 20 characters long.")
            return False

        if not Validator.is_valid_password(password):
            self._error_label.setText("Password must contain at least one uppercase letter, one lowercase letter, one digit, and one special character.")
            return False

        if not Validator.is_valid_confirm_password(password, confirm_password):
            self._error_label.setText("Passwords do not match.")
            return False

        if not confirm_password:
            self._error_label.setText("Please confirm your password.")
            return False
        
        if not Validator.is_valid_birthday(birthday):
            self._error_label.setText("Please enter a valid birthday (YYYY-MM-DD format).")
            return False

        if not Validator.is_valid_email(email):
            self._error_label.setText("Please enter a valid email address.")
            return False
        
        return True