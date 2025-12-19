import mysql.connector
from argon2 import PasswordHasher   
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

class Database:
    def __init__(self):
        self.__connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            port=3306,
            database="medihub"
        )

        self.__myCursor = self.__connection.cursor()

    def is_username_exists(self, username):
        self.__myCursor.execute("SELECT * FROM users WHERE username = %s ", (username,))
        result = self.__myCursor.fetchone()
        if result :
            return True
        return False

    def is_user_exists(self, username, password):
        self.__myCursor.execute("SELECT * FROM users WHERE username = %s ", (username,))
        result = self.__myCursor.fetchone()
        try :
            if result and ph.verify(result[2], password) :
                return True
            return False
        except VerifyMismatchError :
            return False

    def get_user_id(self, username):
        self.__myCursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        result = self.__myCursor.fetchone()
        if result :
            return result[0]
        return None

    def get_patient_id(self, user_id):
        self.__myCursor.execute("SELECT id FROM patients WHERE user_id = %s", (user_id,))
        result = self.__myCursor.fetchone()
        if result :
            return result[0]
        return None

    def get_doctor_id(self, user_id):
        self.__myCursor.execute("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
        result = self.__myCursor.fetchone()
        if result :
            return result[0]
        return None

    def get_staff_id(self, user_id):
        self.__myCursor.execute("SELECT id FROM staff WHERE user_id = %s", (user_id,))
        result = self.__myCursor.fetchone()
        if result :
            return result[0]
        return None

    def getRole(self, username):
        self.__myCursor.execute("""
            SELECT r.name
            FROM users u
            JOIN user_roles ur ON u.id = ur.user_id
            JOIN roles r ON r.id = ur.role_id
            WHERE u.username = %s
        """, (username,))
    
        row = self.__myCursor.fetchone()
        return row[0] if row else None


    def create_user(self, username, password):
        hashed_password = ph.hash(password)
        self.__myCursor.execute(
            "INSERT INTO users "
            "(username, password_hash) VALUES (%s, %s)", 
            (username, hashed_password)
        )
        self.__connection.commit()

    def update_user(self, username, password):
        hashed_password = ph.hash(password)
        self.__myCursor.execute("UPDATE users SET password_hash = %s WHERE username = %s", (hashed_password, username))
        self.__connection.commit()

    def delete_user(self, username):
        self.__myCursor.execute("DELETE FROM users WHERE username = %s", (username,))
        self.__connection.commit()



    def read(self, query) :
        self.__myCursor.execute(query)
        return self.__myCursor.fetchall()

    def insert(self, query, values) :
        self.__myCursor.execute(query, values)
        self.__connection.commit()

    def update(self, query, values) :
        self.__myCursor.execute(query, values)
        self.__connection.commit()

    def delete(self, query, values) :
        self.__myCursor.execute(query, values)
        self.__connection.commit()

    def close(self):
        self.__connection.close()

    def migrate(self):
        create_tables_sql = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(50) NOT NULL,
                password_hash VARCHAR(255) NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS patients (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                birthday DATE NOT NULL,
                sex ENUM('Male', 'Female') NOT NULL,
                contact VARCHAR(20) NOT NULL,
                email VARCHAR(50) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS specialty (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                specialty_name VARCHAR(100) NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS doctors (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                specialty_id INT,
                contact VARCHAR(20) NOT NULL,
                email VARCHAR(50) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (specialty_id) REFERENCES specialty(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS symptoms (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                description TEXT
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS time_slots (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                display_name VARCHAR(50) NOT NULL,
                start_time TIME NOT NULL,
                end_time TIME NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS appointments (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                patient_id INT NOT NULL,
                specialty_id INT NOT NULL,
                doctor_id INT NOT NULL,
                appointment_date DATE NOT NULL,
                timeslot_id INT NOT NULL,
                symptoms TEXT,
                diagnosis TEXT,
                diagnosis_date DATE,
                prescription TEXT,
                status ENUM('Pending', 'Approved', 'Completed', 'Cancelled'),
                created_at DATETIME,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (specialty_id) REFERENCES specialty(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id),
                FOREIGN KEY (timeslot_id) REFERENCES time_slots(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS staff (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS logs (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                staff_id INT NOT NULL,
                action VARCHAR(255),
                timestamp DATETIME,
                FOREIGN KEY (staff_id) REFERENCES staff(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS roles (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(255) NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS user_roles (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                role_id INT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (role_id) REFERENCES roles(id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS doctor_specialties (
                id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                doctor_id INT NOT NULL,
                specialty_id INT NOT NULL,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id),
                FOREIGN KEY (specialty_id) REFERENCES specialty(id)
            );
            """
        ]

        # Execute each SQL query and commit it one by one
        for query in create_tables_sql:
            self.__myCursor.execute(query)
            self.__connection.commit()  # Commit after each query

        print("Database migration completed successfully.")


    def seed(self):
        # Seed Roles
        roles = ['Patient', 'Staff', 'Doctor']
        for role in roles:
            self.__myCursor.execute("SELECT * FROM roles WHERE name = %s", (role,))
            result = self.__myCursor.fetchone()
            if not result:  # Insert only if the role does not exist
                self.__myCursor.execute("INSERT INTO roles (name) VALUES (%s)", (role,))
                self.__connection.commit()
                print(f"Role '{role}' inserted.")
            else:
                print(f"Role '{role}' already exists.")

        # Seed Specialties
        specialties = [
            'General Medicine', 'Cardiology', 'Orthopedics', 'Pediatrics', 
            'Dermatology', 'Neurology', 'Psychiatry', 'Gynecology', 'ENT', 'Radiology'
        ]
        for specialty in specialties:
            self.__myCursor.execute("SELECT * FROM specialty WHERE specialty_name = %s", (specialty,))
            result = self.__myCursor.fetchone()
            if not result:  # Insert only if the specialty does not exist
                self.__myCursor.execute("INSERT INTO specialty (specialty_name) VALUES (%s)", (specialty,))
                self.__connection.commit()
                print(f"Specialty '{specialty}' inserted.")
            else:
                print(f"Specialty '{specialty}' already exists.")

        # Seed Sample Users for Doctors
        doctor_users = [
            ('drsmith', 'doctor123'),
            ('drjohnson', 'doctor123'),
            ('drwilliams', 'doctor123'),
            ('drbrown', 'doctor123'),
            ('drdavis', 'doctor123'),
            ('drmiller', 'doctor123'),
            ('drwilson', 'doctor123'),
            ('drmoore', 'doctor123'),
            ('drtaylor', 'doctor123'),
            ('dranderson', 'doctor123')
        ]
        
        for username, password in doctor_users:
            self.__myCursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            result = self.__myCursor.fetchone()
            if not result:
                hashed_password = ph.hash(password)
                self.__myCursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (username, hashed_password)
                )
                self.__connection.commit()
                print(f"Doctor user '{username}' inserted.")
            else:
                print(f"Doctor user '{username}' already exists.")

        # Seed Doctors
        doctors_data = [
            ('John', 'Smith', 'drsmith', '+1-555-0101', 'john.smith@medihub.com'),
            ('Sarah', 'Johnson', 'drjohnson', '+1-555-0102', 'sarah.johnson@medihub.com'),
            ('Michael', 'Williams', 'drwilliams', '+1-555-0103', 'michael.williams@medihub.com'),
            ('Emily', 'Brown', 'drbrown', '+1-555-0104', 'emily.brown@medihub.com'),
            ('David', 'Davis', 'drdavis', '+1-555-0105', 'david.davis@medihub.com'),
            ('Lisa', 'Miller', 'drmiller', '+1-555-0106', 'lisa.miller@medihub.com'),
            ('James', 'Wilson', 'drwilson', '+1-555-0107', 'james.wilson@medihub.com'),
            ('Jennifer', 'Moore', 'drmoore', '+1-555-0108', 'jennifer.moore@medihub.com'),
            ('Robert', 'Taylor', 'drtaylor', '+1-555-0109', 'robert.taylor@medihub.com'),
            ('Maria', 'Anderson', 'dranderson', '+1-555-0110', 'maria.anderson@medihub.com')
        ]
        
        for first_name, last_name, username, contact, email in doctors_data:
            self.__myCursor.execute("SELECT * FROM doctors WHERE email = %s", (email,))
            result = self.__myCursor.fetchone()
            if not result:
                # Get user_id
                self.__myCursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                user_result = self.__myCursor.fetchone()
                user_id = user_result[0] if user_result else None
                
                if user_id:
                    self.__myCursor.execute(
                        "INSERT INTO doctors (user_id, first_name, last_name, contact, email) VALUES (%s, %s, %s, %s, %s)",
                        (user_id, first_name, last_name, contact, email)
                    )
                    self.__connection.commit()
                    print(f"Dr. {first_name} {last_name} inserted.")
            else:
                print(f"Dr. {first_name} {last_name} already exists.")

        # Seed Doctor-Specialty Relationships
        doctor_specialties = [
            ('drsmith', ['Cardiology', 'Internal Medicine']),
            ('drjohnson', ['General Medicine', 'Family Medicine']),
            ('drwilliams', ['Dermatology', 'Cosmetic Dermatology']),
            ('drbrown', ['Neurology', 'Sleep Medicine']),
            ('drdavis', ['Orthopedics', 'Sports Medicine']),
            ('drmiller', ['Pediatrics', 'Neonatology']),
            ('drwilson', ['Psychiatry', 'Addiction Medicine']),
            ('drmoore', ['Gynecology', 'Obstetrics']),
            ('drtaylor', ['ENT', 'Allergy']),
            ('dranderson', ['Radiology', 'Interventional Radiology'])
        ]
        
        for username, specialties in doctor_specialties:
            # Get doctor_id
            self.__myCursor.execute("""
                SELECT d.id FROM doctors d 
                JOIN users u ON d.user_id = u.id 
                WHERE u.username = %s
            """, (username,))
            doctor_result = self.__myCursor.fetchone()
            
            if doctor_result:
                doctor_id = doctor_result[0]
                
                for specialty_name in specialties:
                    # Get specialty_id
                    self.__myCursor.execute("SELECT id FROM specialty WHERE specialty_name = %s", (specialty_name,))
                    specialty_result = self.__myCursor.fetchone()
                    
                    if specialty_result:
                        specialty_id = specialty_result[0]
                        
                        # Check if relationship already exists
                        self.__myCursor.execute(
                            "SELECT * FROM doctor_specialties WHERE doctor_id = %s AND specialty_id = %s",
                            (doctor_id, specialty_id)
                        )
                        rel_result = self.__myCursor.fetchone()
                        
                        if not rel_result:
                            self.__myCursor.execute(
                                "INSERT INTO doctor_specialties (doctor_id, specialty_id) VALUES (%s, %s)",
                                (doctor_id, specialty_id)
                            )
                            self.__connection.commit()
                            print(f"Linked {username} with {specialty_name}.")
                        else:
                            print(f"{username} already linked with {specialty_name}.")
                    else:
                        # Insert new specialty if it doesn't exist
                        self.__myCursor.execute("INSERT INTO specialty (specialty_name) VALUES (%s)", (specialty_name,))
                        self.__connection.commit()
                        print(f"Added new specialty '{specialty_name}' and linked to {username}.")

        # Seed Time Slots
        time_slots = [
            ('8:00 AM - 9:00 AM', '08:00:00', '09:00:00'),
            ('9:00 AM - 10:00 AM', '09:00:00', '10:00:00'),
            ('10:00 AM - 11:00 AM', '10:00:00', '11:00:00'),
            ('11:00 AM - 12:00 PM', '11:00:00', '12:00:00'),
            ('1:00 PM - 2:00 PM', '13:00:00', '14:00:00'),
            ('2:00 PM - 3:00 PM', '14:00:00', '15:00:00'),
            ('3:00 PM - 4:00 PM', '15:00:00', '16:00:00'),
            ('4:00 PM - 5:00 PM', '16:00:00', '17:00:00')
        ]
        
        for display_name, start_time, end_time in time_slots:
            self.__myCursor.execute("SELECT * FROM time_slots WHERE display_name = %s", (display_name,))
            result = self.__myCursor.fetchone()
            if not result:
                self.__myCursor.execute(
                    "INSERT INTO time_slots (display_name, start_time, end_time) VALUES (%s, %s, %s)",
                    (display_name, start_time, end_time)
                )
                self.__connection.commit()
                print(f"Time slot '{display_name}' inserted.")
            else:
                print(f"Time slot '{display_name}' already exists.")

        print("Seeding completed successfully.")

    def get_time_slots(self):
        """Get all available time slots"""
        query = """
            SELECT id, display_name, start_time, end_time 
            FROM time_slots 
            ORDER BY start_time
        """
        self.__myCursor.execute(query)
        return self.__myCursor.fetchall()

    def get_doctor_appointments_for_date(self, doctor_id, date):
        """Get all appointments for a specific doctor on a specific date"""
        query = """
            SELECT 
                ts.start_time,
                ts.end_time,
                a.status
            FROM appointments a
            JOIN time_slots ts ON a.timeslot_id = ts.id
            WHERE a.doctor_id = %s AND DATE(ts.start_time) = %s
            AND a.status != 'Cancelled'
        """
        self.__myCursor.execute(query, (doctor_id, date))
        return self.__myCursor.fetchall()

    def get_patient_id(self, user_id):
        """Get patient ID from user ID"""
        self.__myCursor.execute("SELECT id FROM patients WHERE user_id = %s", (user_id,))
        result = self.__myCursor.fetchone()
        if result:
            return result[0]
        return None

    def get_timeslot_id(self, start_time, end_time):
        self.__myCursor.execute("SELECT id FROM time_slots WHERE start_time = %s AND end_time = %s", (start_time, end_time))
        result = self.__myCursor.fetchone()
        if result:
            return result[0]
        return None

    def get_doctor_id(self, first_name, last_name):
        self.__myCursor.execute("SELECT id FROM doctors WHERE first_name = %s AND last_name = %s", (first_name, last_name))
        result = self.__myCursor.fetchone()
        if result:
            return result[0]
        return None


    def get_specialties(self):
        self.__myCursor.execute("SELECT specialty_name FROM specialty")
        result = self.__myCursor.fetchall()
        if result:
            return result
        return None

    def get_specialty_id(self, specialty_name):
        self.__myCursor.execute("SELECT id FROM specialty WHERE specialty_name = %s", (specialty_name,))
        result = self.__myCursor.fetchone()
        if result:
            return result[0]
        return None

    def get_patient_appointments(self, patient_id):
        """Get all appointments for a specific patient"""
        query = """
            SELECT 
                DATE(ds.schedule_date) as appointment_date,
                TIME_FORMAT(ds.start_time, '%h:%i %p') as appointment_time,
                CONCAT(d.first_name, ' ', d.last_name) as doctor_name,
                a.status,
                a.id as appointment_id
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN doctor_schedule ds ON a.schedule_id = ds.id
            LEFT JOIN doctor_specialties dspec ON d.id = dspec.doctor_id
            LEFT JOIN specialty s ON dspec.specialty_id = s.id
            WHERE a.patient_id = %s
            ORDER BY ds.schedule_date, ds.start_time
        """
        self.__myCursor.execute(query, (patient_id,))
        return self.__myCursor.fetchall()

    def get_doctor_appointments_for_date(self, doctor_id, date):
        """Get all appointments for a specific doctor on a specific date"""
        query = """
            SELECT 
                ts.start_time,
                ts.end_time,
                a.status
            FROM appointments a
            JOIN time_slots ts ON a.timeslot_id = ts.id
            WHERE a.doctor_id = %s AND DATE(ts.start_time) = %s
            AND a.status != 'Cancelled'
        """
        self.__myCursor.execute(query, (doctor_id, date))
        return self.__myCursor.fetchall()


    def get_doctors(self):
        query = """
            SELECT 
                d.id,
                d.first_name,
                d.last_name,
                s.specialty_name
            FROM doctors d
            LEFT JOIN doctor_specialties ds ON d.id = ds.doctor_id
            LEFT JOIN specialty s ON ds.specialty_id = s.id
            ORDER BY d.id
        """
        self.__myCursor.execute(query)
        return self.__myCursor.fetchall()


    def get_doctors_by_specialty(self, specialty_name):
        query = """
            SELECT 
                d.id,
                d.first_name,
                d.last_name,
                s.specialty_name
            FROM doctors d
            JOIN doctor_specialties ds ON d.id = ds.doctor_id
            JOIN specialty s ON ds.specialty_id = s.id
            WHERE s.specialty_name = %s
        """
        self.__myCursor.execute(query, (specialty_name,))
        result = self.__myCursor.fetchall()
        return result or []  # always return a list, even if empty

    def get_doctor_specialties(self, doctor_id):
        self.__myCursor.execute("SELECT s.specialty_name FROM doctor_specialties ds JOIN specialty s ON ds.specialty_id = s.id WHERE ds.doctor_id = %s", (doctor_id,))
        result = self.__myCursor.fetchall()
        if result:
            return result
        return None


    def get_appointments(self):
        query = """
            SELECT 
            a.id AS appointment_id,
            CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
            a.appointment_date,
            ts.display_name AS timeslot
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN time_slots ts ON a.timeslot_id = ts.id
            ORDER BY a.appointment_date, ts.start_time;
        """
        self.__myCursor.execute(query)
        return self.__myCursor.fetchall()

    def get_medical_records(self, user_id):
        query = f"""
            SELECT 
                s.specialty_name AS department,
                CONCAT(d.first_name, ' ', d.last_name) AS doctor,
                a.diagnosis_date AS date_of_diagnosis
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN specialty s ON a.specialty_id = s.id
            WHERE a.patient_id = {self.get_patient_id(user_id)}
            ORDER BY a.diagnosis_date DESC;
        """
        self.__myCursor.execute(query)
        return self.__myCursor.fetchall()



    def close(self):
        self.__connection.close()