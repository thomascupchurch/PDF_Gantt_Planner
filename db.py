import sqlite3

# Run this script to initialize the database schema

import os

def init_db():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'planner.db')
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    # Projects table
    c.execute('''CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    # Tasks table
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        parent INTEGER,
        start_date TEXT,
        duration INTEGER,
        pdf_page INTEGER,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )''')
    # Links table (dependencies)
    c.execute('''CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        source INTEGER,
        target INTEGER,
        type TEXT,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )''')
    # PDF files table
    c.execute('''CREATE TABLE IF NOT EXISTS pdf_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        data BLOB NOT NULL,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )''')
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print('Database initialized.')
