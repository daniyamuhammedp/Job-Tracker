"""
db.py
Handles the MySQL connection for the Job Application Tracker.
Pattern: connect -> cursor -> execute() -> commit() -> close()
"""

import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password_here",   # change this to your actual MySQL password
    "database": "job_tracker"
}


def get_connection():
    """
    Opens and returns a new connection to the job_tracker database.
    Raises the error upward so calling code can decide what to do.
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[DB ERROR] Could not connect to database: {e}")
        raise


def create_tables():
    """
    Creates companies, applications, and interview_rounds tables
    if they don't already exist. Safe to run multiple times.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                industry VARCHAR(50)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INT PRIMARY KEY AUTO_INCREMENT,
                company_id INT,
                role VARCHAR(100) NOT NULL,
                applied_date DATE NOT NULL,
                source VARCHAR(50),
                status VARCHAR(20) DEFAULT 'applied',
                last_updated DATE,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interview_rounds (
                id INT PRIMARY KEY AUTO_INCREMENT,
                application_id INT,
                round_name VARCHAR(50),
                round_date DATE,
                outcome VARCHAR(20) DEFAULT 'pending',
                FOREIGN KEY (application_id) REFERENCES applications(id)
            )
        """)

        conn.commit()
        print("Tables created successfully (or already existed).")

    except Error as e:
        print(f"[DB ERROR] Failed to create tables: {e}")

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def run_query(query, params=None, fetch=False):
    """
    Generic helper to run any query.
    - Use fetch=True for SELECT queries (returns rows).
    - Use fetch=False for INSERT/UPDATE/DELETE (returns nothing, but commits).
    Always uses %s placeholders via params to prevent SQL injection.
    """
    conn = None
    cursor = None
    result = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())

        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()

    except Error as e:
        print(f"[DB ERROR] Query failed: {e}")
        if conn and not fetch:
            conn.rollback()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return result


if __name__ == "__main__":
    # Run this file directly once to set up your tables
    create_tables()

