import sqlite3
import re
class OrganizationData:
    def __init__(self, db_name):
        """
        Initialize the database connection and create the tables if they don't exist.
        """
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_doctors_table()
        self.create_patients_table()
        self.create_appointments_table()

    def create_doctors_table(self):
        """
        Create the doctors table if it doesn't already exist.
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                available_start_time TIME NOT NULL,
                available_end_time TIME NOT NULL
            )
        ''')
        self.connection.commit()

    def create_patients_table(self):
        """
        Create the patients table if it doesn't already exist.
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL
            )
        ''')
        self.connection.commit()

    def create_appointments_table(self):
        """
        Create the appointments table with start_time as DATETIME.
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT NOT NULL,
                description TEXT,
                doctor_name TEXT NOT NULL,
                start_time DATETIME NOT NULL
            )
        ''')
        self.connection.commit()

    def insert_doctors_data(self, doctors):
        """
        Insert multiple rows of data into the doctors table.

        Args:
            doctors (list of tuples): List of doctor details (name, specialization, available time).
        """
        self.cursor.executemany('''
            INSERT INTO doctors (name, specialization, available_time)
            VALUES (?, ?, ?)
        ''', doctors)
        self.connection.commit()

    def insert_patients_data(self, patients):
        """
        Insert multiple rows of data into the patients table.

        Args:
            patients (list of tuples): List of patient details (name, contact).
        """
        self.cursor.executemany('''
            INSERT INTO patients (name, contact)
            VALUES (?, ?)
        ''', patients)
        self.connection.commit()

    def insert_appointment_data(self, appointments):
        """
        Insert multiple rows of data into the appointments table.

        Args:
            appointments (list of tuples): List of appointment details (patient_name, description, doctor_name, start_time).
        """
        print("-----------------------------------------", appointments)
        self.cursor.executemany('''
            INSERT INTO appointments (patient_name, description, doctor_name, start_time)
            VALUES (?, ?, ?, ?)
        ''', appointments)
        self.connection.commit()

    def fetch_doctors_data(self):
        """
        Fetch all rows from the doctors table.
        Returns:
            list: A list of tuples containing doctor records.
        """
        self.cursor.execute("SELECT * FROM doctors")
        result = self.cursor.fetchall()
        return result

    def fetch_patients_data(self):
        """
        Fetch all rows from the patients table.
        Returns:
            list: A list of tuples containing patient records.
        """
        self.cursor.execute("SELECT * FROM patients")
        result = self.cursor.fetchall()
        return result

    def fetch_appointments_data(self):
        """
        Fetch all rows from the appointments table.
        Returns:
            list: A list of tuples containing appointment records.
        """
        self.cursor.execute("SELECT * FROM appointments")
        result = self.cursor.fetchall()
        return result

    def close_connection(self):
        """
        Close the database connection.
        """
        self.connection.close()
        
    def check_doctor_exists(self, doctor_name):
    # Use regex to remove variations of "Dr."
        cleaned_name = re.sub(r'\bdr[\. ]*\b', '', doctor_name, flags=re.IGNORECASE).strip()
        
        print("->>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>", cleaned_name)
        
        # Use the LIKE operator to perform a partial match
        self.cursor.execute('''
            SELECT * FROM doctors WHERE LOWER(name) LIKE ?
        ''', (f'%{cleaned_name}%',))  # Add wildcards around the cleaned_name
        
        # Fetch one result
        doctor = self.cursor.fetchone()
        
        # If a result is found, return the doctor record
        return doctor
    def get_doctors_by_specialization(self, specialization: str) -> list:
            """
            Fetch doctors by specialization from the database.

            Parameters:
            specialization (str): Specialization to filter doctors (e.g., 'Cardiologist').

            Returns:
            list: A list of dictionaries with doctor details (name, specialization, available time).
            """
       
            # SQL query to select doctors based on specialization using wildcard search
            query = "SELECT name, specialization, available_time FROM doctors WHERE specialization LIKE ?"
            
            # Execute the query with parameterized input to prevent SQL injection
            self.cursor.execute(query, (f"%{specialization}%",))

            # Fetch all results
            results = self.cursor.fetchall()
            
            # Debugging: Print the raw results if needed
            print("Results from query:", results)
            
            # Transform results into a list of dictionaries
            doctors = [{"name": row[0], "specialization": row[1], "available_time": row[2]} for row in results]

            return doctors

    


        
