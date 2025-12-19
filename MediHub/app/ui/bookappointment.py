from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QVBoxLayout, 
    QLabel, QComboBox, QDateEdit, QPushButton, 
    QTextEdit, QMessageBox)
from PyQt6.QtCore import Qt

from infrastructure.database import Database
from utils.appointmentmanager import AppointmentManager
from utils.session import session

class BookAppointment(QDialog) :
    def __init__(self, username, db) :
        super().__init__()
        self.setWindowTitle("Book Appointment")
        self.setFixedSize(700, 600)

        self.doctor_id = None
        self.timeslot_id = None

        self.apm = AppointmentManager(db)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(100, 0, 100, 50)
        sub_layout = QVBoxLayout()

        self.department_label = QLabel("Department")
        self.department_label.setObjectName("input_label")
        self.department_input = QComboBox()
        for department in self.get_specialties():
            self.department_input.addItem(department[0], department[0])
        self.department_input.setObjectName("department_input")
        self.department_input.currentIndexChanged.connect(self.on_department_changed)
        sub_layout.addWidget(self.department_label)
        sub_layout.addWidget(self.department_input)
        
        self.doctor_label = QLabel("Doctor")
        self.doctor_label.setObjectName("input_label")
        self.doctor_input = QComboBox()
        self.doctor_input.setObjectName("doctor_input")
        sub_layout.addWidget(self.doctor_label)
        sub_layout.addWidget(self.doctor_input)

        self.on_department_changed()

        self.date_label = QLabel("Appointment Date")
        self.date_label.setObjectName("input_label")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(self.date_input.date().currentDate())
        self.date_input.setMinimumDate(self.date_input.date().currentDate())

        sub_layout.addWidget(self.date_label)
        sub_layout.addWidget(self.date_input)

        self.timeslot_label = QLabel("Timeslot")
        self.timeslot_label.setObjectName("input_label")
        self.timeslot_input = QComboBox()
        for timeslot in self.get_timeslots():
            self.timeslot_input.addItem(
                f"{timeslot[2]} - {timeslot[3]}",
                timeslot[0]  # timeslot_id stored here
            )
        self.timeslot_input.setObjectName("timeslot_input")

        sub_layout.addWidget(self.timeslot_label)
        sub_layout.addWidget(self.timeslot_input)

        self.symptoms_label = QLabel("Symptoms Description")
        self.symptoms_label.setObjectName("input_label")
        self.symptoms_input = QTextEdit()
        self.symptoms_input.setPlaceholderText("Please describe your symptoms...")
        self.symptoms_input.setMaximumHeight(100)

        sub_layout.addWidget(self.symptoms_label)
        sub_layout.addWidget(self.symptoms_input)

        submit_button = QPushButton("Submit")
        submit_button.setObjectName("submit_button")
        sub_layout.addWidget(submit_button)
        submit_button.clicked.connect(self.on_book_appointment)

        main_layout.addLayout(sub_layout)

        self.setStyleSheet("""
            QDialog {
                background-color: #e8f5e9;  /* light green */
            }
            #input_label {
                font-size: 14px;
                font-weight: bold;
                margin-top: 15px;
            }
            #submit_button {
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
            #submit_button:hover {
                background-color: #1976d2;

            }
            #submit_button:pressed {
                background-color: #1565c0;
            }
            #symptoms_input {
                font-size: 14px;
                font-weight: bold;
                margin-top: 15px;
            }
        """)

    def get_doctors(self) :
        db = Database()
        return db.get_doctors()

    def get_timeslots(self) :
        db = Database()
        return db.get_time_slots()

    def on_book_appointment(self) :
        db = Database()
        user_id = db.get_user_id(session.username)
        try :
            self.apm.book_appointment(db.get_patient_id(user_id), db.get_specialty_id(self.department_input.currentData()), self.doctor_input.currentData(), self.date_input.date().toPyDate(), self.timeslot_input.currentData(), self.symptoms_input.toPlainText())
            QMessageBox.information(self, "Success", "Appointment booked successfully!")
            self.close()
        except Exception as e :
            QMessageBox.critical(self, "Error", "Error booking appointment: " + str(e))

    def get_specialties(self) :
        db = Database()
        return db.get_specialties()

    def on_department_changed(self):
        specialty_name = self.department_input.currentData()
        doctors = self.apm.get_doctors_by_specialty(specialty_name)
        
        self.doctor_input.clear()  # clear previous items
        for doctor in doctors:
            self.doctor_input.addItem(
                f"Dr. {doctor[1]} {doctor[2]} - {doctor[3] or 'General Practice'}",
                doctor[0]  # doctor_id stored here
            )
