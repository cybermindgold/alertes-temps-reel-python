import sqlite3
import threading
from pathlib import Path
from datetime import datetime

class Database:
    def __init__(self, db_path="data/alerter.db"):
        # Créer le dossier data s'il n'existe pas
        Path("data").mkdir(exist_ok=True)
        # Connexion à la base
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.lock = threading.Lock()  # une seule écriture à la fois entre les threads
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                source TEXT NOT NULL,
                message TEXT NOT NULL,
                email TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def insert_alert(self, level, source, message, email):
        with self.lock:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO alerts (timestamp, level, source, message, email)
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                level,
                source,
                message,
                email
            ))
            self.conn.commit()
