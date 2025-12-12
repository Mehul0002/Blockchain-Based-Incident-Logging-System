import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name='incidents.db'):
        self.db_name = db_name
        self.create_table()

    def create_table(self):
        # Create the incidents table if it doesn't exist
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def add_incident(self, title, description, severity):
        # Add a new incident to the database
        timestamp = datetime.now().isoformat()
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO incidents (title, description, severity, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (title, description, severity, timestamp))
        incident_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return incident_id

    def get_all_incidents(self):
        # Retrieve all incidents from the database
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM incidents')
        incidents = cursor.fetchall()
        conn.close()
        return incidents

    def get_incident_by_id(self, incident_id):
        # Retrieve a specific incident by ID
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM incidents WHERE id = ?', (incident_id,))
        incident = cursor.fetchone()
        conn.close()
        return incident
