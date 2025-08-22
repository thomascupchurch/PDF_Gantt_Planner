from flask import Flask, request, jsonify, send_file, render_template
import sqlite3
import io
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'planner.db')

# --- Database helpers ---
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def query_db(query, args=(), one=False):
    conn = get_db()
    cur = conn.execute(query, args)
    rv = cur.fetchall()
    cur.close()
    conn.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    conn = get_db()
    cur = conn.execute(query, args)
    conn.commit()
    lastrowid = cur.lastrowid
    cur.close()
    conn.close()
    return lastrowid

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/projects', methods=['GET'])
def list_projects():
    rows = query_db('SELECT id, name FROM projects ORDER BY created_at DESC')
    return jsonify([dict(row) for row in rows])

@app.route('/api/projects', methods=['POST'])
def create_project():
    data = request.json
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Project name required'}), 400
    pid = execute_db('INSERT INTO projects (name) VALUES (?)', (name,))
    return jsonify({'id': pid, 'name': name})

@app.route('/api/tasks/<int:project_id>', methods=['GET'])
def get_tasks(project_id):
    rows = query_db('SELECT * FROM tasks WHERE project_id = ?', (project_id,))
    return jsonify([dict(row) for row in rows])

@app.route('/api/tasks/<int:project_id>', methods=['POST'])
def save_tasks(project_id):
    data = request.json
    tasks = data.get('tasks', [])
    # Remove old tasks
    execute_db('DELETE FROM tasks WHERE project_id = ?', (project_id,))
    # Insert new tasks
    for t in tasks:
        execute_db('''INSERT INTO tasks (project_id, name, parent, start_date, duration, pdf_page)
                      VALUES (?, ?, ?, ?, ?, ?)''',
                   (project_id, t.get('name'), t.get('parent'), t.get('start_date'), t.get('duration'), t.get('pdf_page')))
    return jsonify({'status': 'ok'})

@app.route('/api/links/<int:project_id>', methods=['GET'])
def get_links(project_id):
    rows = query_db('SELECT * FROM links WHERE project_id = ?', (project_id,))
    return jsonify([dict(row) for row in rows])

@app.route('/api/links/<int:project_id>', methods=['POST'])
def save_links(project_id):
    data = request.json
    links = data.get('links', [])
    execute_db('DELETE FROM links WHERE project_id = ?', (project_id,))
    for l in links:
        execute_db('''INSERT INTO links (project_id, source, target, type)
                      VALUES (?, ?, ?, ?)''',
                   (project_id, l.get('source'), l.get('target'), l.get('type')))
    return jsonify({'status': 'ok'})

@app.route('/api/pdf/<int:project_id>', methods=['POST'])
def upload_pdf(project_id):
    file = request.files['file']
    data = file.read()
    filename = file.filename
    # Remove old PDF
    execute_db('DELETE FROM pdf_files WHERE project_id = ?', (project_id,))
    execute_db('INSERT INTO pdf_files (project_id, filename, data) VALUES (?, ?, ?)', (project_id, filename, data))
    return jsonify({'status': 'ok'})

@app.route('/api/pdf/<int:project_id>', methods=['GET'])
def download_pdf(project_id):
    row = query_db('SELECT filename, data FROM pdf_files WHERE project_id = ?', (project_id,), one=True)
    if not row:
        return '', 404
    return send_file(io.BytesIO(row['data']), download_name=row['filename'], mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)
