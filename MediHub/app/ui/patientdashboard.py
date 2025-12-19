from PyQt6.QtWidgets import QTableWidgetItem
from PyQt6.QtGui import QColor, QBrush, QFont
from PyQt6.QtCore import Qt, QDate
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
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QSizePolicy,
    QDateEdit,
    QTimeEdit,
    QTextEdit,
)

from utils.session import session

from .bookappointment import BookAppointment
from infrastructure.database import Database
from utils.appointmentmanager import AppointmentManager

CURRENT_FILE = Path(__file__).resolve()
APP_DIR = CURRENT_FILE.parent.parent      # app/
LOGO_PATH = APP_DIR / "assets" / "logo" / "medihublogo.png"

class PatientDashboard(QWidget) :
    def __init__(self, controller) :
        super().__init__()
        self.__controller = controller
        self.setWindowTitle("MediHub - Patient Dashboard")
        
        screen = QApplication.primaryScreen().geometry()
        self.setFixedSize(screen.width(), screen.height()-80)
        self.setObjectName("rootWindow")

        self.__db = Database()
        self.__apm = AppointmentManager(self.__db)
        self._build_ui()
        self._apply_styles()


    def _build_ui(self):
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        
        # Left panel (sidebar)
        left_panel = QWidget()
        left_panel.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(15)

        # Logo 
        logo = QLabel()
        pixmap = QPixmap(str(LOGO_PATH))
        logo.setPixmap(pixmap.scaled(200, 200, 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("logoCircle")
        
        # Navigation buttons
        self.dashboard_btn = QPushButton("Dashboard")
        self.dashboard_btn.setObjectName("navButton")
        
        self.appointments_btn = QPushButton("Appointments")
        self.appointments_btn.setObjectName("navButton")
        
        self.records_btn = QPushButton("Medical Records")
        self.records_btn.setObjectName("navButton")
        
        self.prescriptions_btn = QPushButton("Prescriptions")
        self.prescriptions_btn.setObjectName("navButton")
        
        self.messages_btn = QPushButton("Messages")
        self.messages_btn.setObjectName("navButton")
        
        # Logout button
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.setObjectName("logoutButton")
        
        # Add widgets to left panel
        left_layout.addWidget(logo)
        left_layout.addWidget(self.dashboard_btn)
        left_layout.addWidget(self.appointments_btn)
        left_layout.addWidget(self.records_btn)
        # left_layout.addWidget(self.prescriptions_btn)
        # left_layout.addWidget(self.messages_btn)
        left_layout.addStretch()
        left_layout.addWidget(self.logout_btn)

        # Separator with shadow
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedWidth(2)
        
        # Right panel (content)
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(30, 30, 30, 30)
        right_layout.setSpacing(20)
        
        # Create stacked widget for pages
        self.stacked_widget = QStackedWidget()
        
        # Create pages
        self.dashboard_page = self._create_dashboard_page()
        self.appointments_page = self._create_appointments_page()
        self.records_page = self._create_medical_records_page()
        # self.prescriptions_page = self._create_prescriptions_page()
        # self.messages_page = self._create_placeholder_page("Messages")
        
        # Add pages to stacked widget
        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.appointments_page)
        self.stacked_widget.addWidget(self.records_page)
        # self.stacked_widget.addWidget(self.prescriptions_page)
        # self.stacked_widget.addWidget(self.messages_page)
        
        right_layout.addWidget(self.stacked_widget)
        
        # Add panels to main layout
        root_layout.addWidget(left_panel)
        root_layout.addWidget(separator)
        root_layout.addWidget(right_panel, 1)
        
        # Connect signals
        self.dashboard_btn.clicked.connect(lambda: self._navigate_to(0))
        self.appointments_btn.clicked.connect(lambda: self._navigate_to(1))
        self.records_btn.clicked.connect(lambda: self._navigate_to(2))
        # self.prescriptions_btn.clicked.connect(lambda: self._navigate_to(3))
        # self.messages_btn.clicked.connect(lambda: self._navigate_to(4))
        self.logout_btn.clicked.connect(self._on_logout)
        
        # Set initial page
        self._navigate_to(0)
        
    def _apply_styles(self) :
        self.setStyleSheet("""
            QWidget#rootWindow {
                background-color: #f8f9fa;
                color: #333333;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10pt;
            }

            QWidget#leftPanel { 
                background-color: #ffffff;
                min-width: 280px;
                max-width: 280px;
                padding: 0;
                border: none;
            }
            
            #separator {
                background-color: #e0e0e0;
                border: none;
            }
            
            #separator::shadow {
                background-color: #000000;
                opacity: 0.1;
                blur: 10px;
            }

            QLabel#logoCircle {
                min-width: 200px;
                min-height: 200px;
            }

            QWidget#rightPanel {
                background-color: #e8f5e9;
                padding: 0;
                border: none;
            }
            
            /* Navigation Buttons */
            #navButton {
                text-align: left;
                padding: 12px 15px;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin: 0;
                color: #555555;
                font-weight: 500;
                background-color: #f8f9fa;
                min-height: 15px;
            }
            
            #navButton:hover {
                background-color: #e3f2fd;
                border-color: #1976d2;
                color: #1976d2;
            }
            
            #navButton:checked {
                background-color: #1976d2;
                border-color: #1976d2;
                color: #ffffff;
                font-weight: 600;
            }
            
            /* Page Content */
            #pageTitle {
                font-size: 32px;
                font-weight: 600;
                color: #1976d2;
                margin: 0;
                padding: 0;
            }
            
            #pageSubtitle {
                font-size: 16px;
                color: #666666;
                margin-top: 5px;
            }
            
            /* Stats Cards */
            #statCard {
                background-color: #ffffff;
                border-radius: 12px;
                padding: 20px;
                border: 1px solid #e0e0e0;
                min-width: 180px;
                margin: 4px;
            }
            
            #statValue {
                font-size: 48px;
                font-weight: 700;
                margin-bottom: 5px;
            }
            
            #statTitle {
                font-size: 16px;
                color: #666666;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            
            /* Section Headers */
            #sectionTitle {
                font-size: 24px;
                font-weight: 600;
                color: #333333;
                margin: 0;
            }
            
            /* Buttons */
            #primaryButton {
                background-color: #1976d2;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 16px;
                font-weight: 500;
                min-height: 40px;
            }
            
            #primaryButton:hover {
                background-color: #1565c0;
            }
            
            #viewButton {
                background-color: #e3f2fd;
                color: #1976d2;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 16px;
                font-weight: 500;
                min-width: 70px;
            }
            
            #viewButton:hover {
                background-color: #bbdefb;
            }
            
            #logoutButton {
                background-color: #ffebee;
                color: #d32f2f;
                border: 1px solid #ffcdd2;
                border-radius: 8px;
                padding: 12px 15px;
                margin: 20px 0 0 0;
                font-weight: 500;
                min-height: 15px;
            }
            
            #logoutButton:hover {
                background-color: #ffcdd2;
                border-color: #ef9a9a;
            }
            
            #dashboardTable QHeaderView::section, #appointmentsTable QHeaderView::section {
                background-color: #f8f9fa;
                padding: 12px 15px;
                border: none;
                border-bottom: 1px solid #e0e0e0;
                font-weight: 500;
                font-size: 16px;
                text-align: center;
            }
            
            #dashboardTable QTableWidget::item, #appointmentsTable QTableWidget::item {
                padding: 12px 15px;
                border: none;
                text-align: center;
            }
            
            /* Remove grid lines */
            QTableWidget {
                gridline-color: transparent;
                show-decoration-selected: 0;
                outline: 0;
                selection-background-color: #1976d2;
                selection-color: #ffffff;
            }
            
            /* Remove focus rectangle */
            QTableWidget:item:focus {
                border: none;
                outline: none;
            }
            
            /* Table hover and selection */
            QTableWidget::item {
                min-height: 40px;
            }
            
            QTableWidget::item:selected {
                
            }
            
            QTableWidget::item:selected:hover {
                
            }
        """)
    
    def _create_dashboard_page(self):
        """Create the main dashboard page with stats and appointments preview"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # Welcome section
        welcome_section = QWidget()
        welcome_section.setObjectName("welcomeSection")
        welcome_layout = QVBoxLayout(welcome_section)
        welcome_layout.setContentsMargins(0, 0, 0, 0)
        
        welcome_label = QLabel("Patient Dashboard")
        welcome_label.setObjectName("pageTitle")
        
        subtitle = QLabel("Your health management portal")
        subtitle.setObjectName("pageSubtitle")
        
        welcome_layout.addWidget(welcome_label)
        welcome_layout.addWidget(subtitle)
        layout.addWidget(welcome_section)
        
        # Stats cards
        self.stats_widget = QWidget()
        self.stats_layout = QHBoxLayout(self.stats_widget)
        self.stats_layout.setContentsMargins(0, 0, 0, 0)
        self.stats_layout.setSpacing(15)
        
        number_of_appointments = len(self.__apm.get_upcoming_appointments(session.user_id))

        stats_data = [
            ("Upcoming Appointments", str(number_of_appointments), "#1976d2"),
            ("Active Doctors", "10", "#388e3c"),
            ("Active Staff", "5", "#7b1fa2")
        ]
        
        for title, value, color in stats_data:
            card = self._create_stat_card(title, value, color)
            self.stats_layout.addWidget(card)
        
        layout.addWidget(self.stats_widget)
        
        # Recent appointments preview
        appointments_widget = QWidget()
        appointments_widget.setObjectName("appointmentsWidget")
        appointments_layout = QVBoxLayout(appointments_widget)
        appointments_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        appointments_title = QLabel("Upcoming Appointments")
        appointments_title.setObjectName("sectionTitle")
        
        view_all_btn = QPushButton("View All")
        view_all_btn.setObjectName("viewButton")
        view_all_btn.clicked.connect(lambda: self._navigate_to(1))
        
        header_layout.addWidget(appointments_title)
        header_layout.addStretch()
        header_layout.addWidget(view_all_btn)
        appointments_layout.addWidget(header_widget)
        
        # Create table for dashboard (smaller version)
        self.dashboard_table = QTableWidget()
        self.dashboard_table.setObjectName("dashboardTable")
        self.dashboard_table.setColumnCount(5)
        self.dashboard_table.setHorizontalHeaderLabels(["Date", "Time", "Doctor", "Department", "Status"])
        self.dashboard_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dashboard_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.dashboard_table.verticalHeader().setVisible(True)
        self.dashboard_table.verticalHeader().setDefaultSectionSize(50)
        self.dashboard_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.dashboard_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.dashboard_table.setMaximumHeight(700)
        self.dashboard_table.setMouseTracking(True)  # Enable hover tracking
        
        # Connect selection clearing when clicking outside
        self.dashboard_table.viewport().installEventFilter(self)
        
        # Add sample data (only first 2 appointments for dashboard)
        self._populate_dashboard_appointments()
        appointments_layout.addWidget(self.dashboard_table)
        
        layout.addWidget(appointments_widget, 1)
        
        return page

    
        
        for i, (title, value, color) in enumerate(stats_data):
            card = self._create_stat_card(title, value, color)
            self.stats_layout.addWidget(card)
        
    
    def _create_appointments_page(self):
        """Create the full appointments page"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("All Appointments")
        title.setObjectName("pageTitle")
        
        book_btn = QPushButton("Book Appointment")
        book_btn.setObjectName("primaryButton")
        book_btn.clicked.connect(self._on_book_appointment)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(book_btn)
        layout.addWidget(header_widget)
        
        # Full appointments table
        self.appointments_table = QTableWidget()
        self.appointments_table.setObjectName("appointmentsTable")
        self.appointments_table.setColumnCount(5)
        self.appointments_table.setHorizontalHeaderLabels(["Doctor", "Department", "Date", "Time", "Status"])
        self.appointments_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.appointments_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        self.appointments_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.appointments_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.appointments_table.setMouseTracking(True)  # Enable hover tracking
        self.appointments_table.verticalHeader().setVisible(True)
        self.appointments_table.verticalHeader().setDefaultSectionSize(50)
        self.appointments_table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Fixed
        )
        self.appointments_table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        
        # Set minimum height and make scrollable
        self.appointments_table.setMinimumHeight(400)
        
        # Connect selection clearing when clicking outside
        self.appointments_table.viewport().installEventFilter(self)
        
        layout.addWidget(self.appointments_table)
        self._populate_appointments()
        
        return page
    
    def _create_prescriptions_page(self):
        """Create a placeholder page for sections not yet implemented"""
        pass
        
    def _create_medical_records_page(self):
        """Create a medical records page"""
        main_page = QWidget()
        main_layout = QVBoxLayout(main_page)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        
        left_page = QWidget()
        left_layout = QVBoxLayout(left_page)
        left_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Medical Records")
        title_label.setObjectName("pageTitle")

        main_layout.addWidget(title_label)

        subtitle = QLabel("Your medical records will be displayed here.")
        subtitle.setObjectName("pageSubtitle")

        self.medical_records_table = QTableWidget()
        self.medical_records_table.setObjectName("medicalRecordsTable")
        self.medical_records_table.setColumnCount(3)
        self.medical_records_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.medical_records_table.setHorizontalHeaderLabels(["Department", "Doctor", "Date of Diagnosis"])
        self.medical_records_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.medical_records_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.medical_records_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.medical_records_table.setMouseTracking(True)
        self.medical_records_table.verticalHeader().setVisible(True)
        self.medical_records_table.verticalHeader().setDefaultSectionSize(50)
        self.medical_records_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.medical_records_table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.medical_records_table.setMinimumHeight(400)
        
        left_layout.addWidget(subtitle)
        left_layout.addWidget(self.medical_records_table)

        right_page = QWidget()
        right_layout = QVBoxLayout(right_page)
        right_layout.setContentsMargins(0, 0, 0, 0)

        notes_label = QLabel("Notes and Prescriptions")
        notes_label.setObjectName("pageSubtitle")
        notes_text = QTextEdit()
        notes_text.setObjectName("notesText")
        
        right_layout.addWidget(notes_label)
        right_layout.addWidget(notes_text)
        
        layout.addWidget(left_page)
        layout.addWidget(right_page)
        
        main_layout.addWidget(page)
        self._populate_medical_records()
        
        return main_page

    
    def _create_stat_card(self, title, value, color):
        """Create a statistics card"""
        card = QFrame()
        card.setObjectName("statCard")
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)
        
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setStyleSheet(f"color: {color};")
        
        title_label = QLabel(title)
        title_label.setObjectName("statTitle")
        
        layout.addWidget(value_label)
        layout.addWidget(title_label)
        
        return card

    
    def _populate_dashboard_appointments(self):
        """Populate the dashboard with a preview of appointments"""
        upcoming_appointments = self.__apm.get_upcoming_appointments(session.user_id)
        self.dashboard_table.setRowCount(len(upcoming_appointments))
        print(upcoming_appointments)
        for row_idx, appointment in enumerate(upcoming_appointments):
            for col_idx, value in enumerate(appointment):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.dashboard_table.setItem(row_idx, col_idx, item)
            
       
    def _populate_appointments(self):
        """Populate the full appointments page"""
        appointments = self.__apm.get_appointments(session.user_id)
        self.appointments_table.setRowCount(len(appointments))
        for row_idx, appointment in enumerate(appointments):
            # appointment should be a tuple: (doctor_name, date, time, status)
            for col_idx, value in enumerate(appointment):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.appointments_table.setItem(row_idx, col_idx, item)
            

    def _populate_medical_records(self):
        """Populate the medical records table"""
        records = self.__apm.get_medical_records(session.user_id)
        self.medical_records_table.setRowCount(len(records))
        
        for row_idx, record in enumerate(records):
            # record is a tuple: (department, doctor, date_of_diagnosis)
            for col_idx, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.medical_records_table.setItem(row_idx, col_idx, item)


    
    def _navigate_to(self, index):
        """Navigate to the specified page index"""
        self.stacked_widget.setCurrentIndex(index)

        if index == 1 :
            self._populate_appointments()
        elif index == 0 :
            self._populate_dashboard_appointments()
        elif index == 2 :
            self._populate_medical_records()
        
        # Update active button style
        buttons = [
            self.dashboard_btn,
            self.appointments_btn,
            self.records_btn,
            self.prescriptions_btn,
            self.messages_btn
        ]
        
        for i, btn in enumerate(buttons):
            if i == index:
                btn.setStyleSheet("""
                    background-color: #1976d2;
                    border-color: #1976d2;
                    color: #ffffff;
                    font-weight: 600;
                """)
            else:
                btn.setStyleSheet("""
                    background-color: #f8f9fa;
                    border: 1px solid #e0e0e0;
                    color: #555555;
                    font-weight: 500;
                """)
    
    def _on_book_appointment(self):
        """Open the book appointment dialog"""
        try:
            dialog = BookAppointment(session.username, self.__db)
            dialog.exec()
        except Exception as e:
            print(f"Error opening book appointment dialog: {e}")
        finally:
            self._populate_appointments()
            # self.update_stats_data()
            print("Reached populate finally")
        
        
    
    def _on_logout(self):
        print("Logging out...")
        self.close()
        if hasattr(self.__controller, 'show_login_window'):
            self.__controller.show_login_window()
    
    def eventFilter(self, obj, event):
        """Event filter to clear table selection when clicking outside"""
        if event.type() == event.Type.MouseButtonPress:
            # Check if the click is on a table viewport
            if obj == self.dashboard_table.viewport() or obj == self.appointments_table.viewport():
                # Get the clicked position
                pos = event.position().toPoint()
                # Check if click is within the table items area
                if obj == self.dashboard_table.viewport():
                    item = self.dashboard_table.itemAt(pos)
                    if item is None:
                        self.dashboard_table.clearSelection()
                elif obj == self.appointments_table.viewport():
                    item = self.appointments_table.itemAt(pos)
                    if item is None:
                        self.appointments_table.clearSelection()
        return super().eventFilter(obj, event)
