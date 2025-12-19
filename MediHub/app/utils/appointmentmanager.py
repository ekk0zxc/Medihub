class AppointmentManager :
    def __init__(self, db) :
        self.__db = db
    
    def book_appointment(self, patient_id, specialty_id, doctor_id, appointment_date, timeslot_id, symptoms) :
        self.__db.insert("INSERT INTO appointments (patient_id, specialty_id, doctor_id, appointment_date, timeslot_id, symptoms, status) VALUES (%s, %s, %s, %s, %s, %s, 'Pending')", (patient_id, specialty_id, doctor_id, appointment_date, timeslot_id, symptoms))

    def get_appointments(self, user_id):
        query = f"""
            SELECT 
                CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
                s.specialty_name AS department,
                a.appointment_date,
                ts.display_name AS time,
                a.status
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN specialty s ON a.specialty_id = s.id
            JOIN time_slots ts ON a.timeslot_id = ts.id
            WHERE a.patient_id = {self.__db.get_patient_id(user_id)}
            ORDER BY a.appointment_date, ts.start_time;
        """
        return self.__db.read(query)



    def get_upcoming_appointments(self, user_id):
        query = f"""
            SELECT 
                a.appointment_date,
                ts.display_name AS time,
                CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
                s.specialty_name AS department,
                a.status
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN specialty s ON a.specialty_id = s.id
            JOIN time_slots ts ON a.timeslot_id = ts.id
            WHERE a.patient_id = {self.__db.get_patient_id(user_id)}
            AND TIMESTAMP(a.appointment_date, ts.start_time) >= NOW()
            ORDER BY a.appointment_date, ts.start_time;
        """
        return self.__db.read(query)



    def get_doctors_by_specialty(self, specialty_name):
        return self.__db.get_doctors_by_specialty(specialty_name)

    def get_medical_records(self, user_id):
        return self.__db.get_medical_records(user_id)