
from flask import Flask, render_template, request, jsonify, send_from_directory
import db
import logging
import os


UPLOAD_ROOT = os.path.join(os.path.dirname(__file__), 'task_files')
os.makedirs(UPLOAD_ROOT, exist_ok=True)


# Set up logging to file
logging.basicConfig(filename='server.log', level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
app = Flask(__name__)
db.init_app(app)

# Log each request
@app.after_request
def log_request(response):
    logging.info('%s %s %s', request.method, request.path, response.status_code)
    return response

@app.route('/')
def index():
    return render_template('index.html')



# API: Load all project data for a user (including resources and project PDF)
@app.route('/api/load', methods=['GET'])
def api_load():
    user_id = request.args.get('user_id', 'default')
    conn = db.get_db()
    tasks = [dict(row) for row in conn.execute('SELECT * FROM tasks WHERE user_id=?', (user_id,))]
    links = [dict(row) for row in conn.execute('SELECT * FROM links WHERE user_id=?', (user_id,))]
    pdf_assocs = [dict(row) for row in conn.execute('SELECT * FROM pdf_associations WHERE user_id=?', (user_id,))]
    resources = [dict(row) for row in conn.execute('SELECT * FROM resources WHERE user_id=?', (user_id,))]
    task_resources = [dict(row) for row in conn.execute('SELECT * FROM task_resources WHERE user_id=?', (user_id,))]
    task_files = [dict(row) for row in conn.execute('SELECT * FROM task_files WHERE user_id=?', (user_id,))]
    # Check for project PDF
    pdf_folder = os.path.join(UPLOAD_ROOT, f'user_{user_id}')
    pdf_path = os.path.join(pdf_folder, 'project.pdf')
    pdf_exists = os.path.exists(pdf_path)
    return jsonify({'tasks': tasks, 'links': links, 'pdf_associations': pdf_assocs, 'resources': resources, 'task_resources': task_resources, 'task_files': task_files, 'pdf_exists': pdf_exists})

# API: Upload project PDF
@app.route('/api/upload_project_pdf', methods=['POST'])
def upload_project_pdf():
    user_id = request.args.get('user_id', 'default')
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    pdf_folder = os.path.join(UPLOAD_ROOT, f'user_{user_id}')
    os.makedirs(pdf_folder, exist_ok=True)
    pdf_path = os.path.join(pdf_folder, 'project.pdf')
    file.save(pdf_path)
    return jsonify({'status': 'ok'})

# API: Download project PDF
@app.route('/api/download_project_pdf', methods=['GET'])
def download_project_pdf():
    user_id = request.args.get('user_id', 'default')
    pdf_folder = os.path.join(UPLOAD_ROOT, f'user_{user_id}')
    pdf_path = os.path.join(pdf_folder, 'project.pdf')
    if not os.path.exists(pdf_path):
        return jsonify({'error': 'No project PDF found'}), 404
    return send_from_directory(pdf_folder, 'project.pdf', as_attachment=True)


# API: Upload a file for a task
@app.route('/api/task/<int:task_id>/upload', methods=['POST'])
def upload_task_file(task_id):
    user_id = request.args.get('user_id', 'default')
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    # Save file to per-task folder
    task_folder = os.path.join(UPLOAD_ROOT, f'user_{user_id}', f'task_{task_id}')
    os.makedirs(task_folder, exist_ok=True)
    filepath = os.path.join(task_folder, file.filename)
    file.save(filepath)
    # Save metadata
    conn = db.get_db()
    conn.execute('INSERT INTO task_files (task_id, filename, filepath, user_id) VALUES (?, ?, ?, ?)',
                 (task_id, file.filename, filepath, user_id))
    conn.commit()
    return jsonify({'status': 'ok'})

# API: List files for a task
@app.route('/api/task/<int:task_id>/files', methods=['GET'])
def list_task_files(task_id):
    user_id = request.args.get('user_id', 'default')
    conn = db.get_db()
    files = [dict(row) for row in conn.execute('SELECT * FROM task_files WHERE task_id=? AND user_id=?', (task_id, user_id))]
    return jsonify({'files': files})

# API: Download a file for a task
@app.route('/api/task/<int:task_id>/download/<filename>', methods=['GET'])
def download_task_file(task_id, filename):
    user_id = request.args.get('user_id', 'default')
    task_folder = os.path.join(UPLOAD_ROOT, f'user_{user_id}', f'task_{task_id}')
    return send_from_directory(task_folder, filename, as_attachment=True)


# API: Save all project data for a user (overwrites existing, including resources)
@app.route('/api/save', methods=['POST'])
def api_save():
    user_id = request.args.get('user_id', 'default')
    data = request.get_json()
    conn = db.get_db()
    # Remove old data
    conn.execute('DELETE FROM tasks WHERE user_id=?', (user_id,))
    conn.execute('DELETE FROM links WHERE user_id=?', (user_id,))
    conn.execute('DELETE FROM pdf_associations WHERE user_id=?', (user_id,))
    conn.execute('DELETE FROM resources WHERE user_id=?', (user_id,))
    conn.execute('DELETE FROM task_resources WHERE user_id=?', (user_id,))
    # Insert tasks, skip if name is missing or empty
    for t in data.get('tasks', []):
        name = t.get('text', t.get('name'))
        if not name:
            continue
        # Save all fields, including pdfpage if present
        conn.execute('INSERT INTO tasks (id, name, start_date, duration, progress, parent, user_id{pdfpage}) VALUES (?, ?, ?, ?, ?, ?, ?{pdfpageq})'.format(
            pdfpage=', pdfpage' if 'pdfpage' in t else '',
            pdfpageq=', ?' if 'pdfpage' in t else ''),
            tuple([t.get('id'), name, t.get('start_date'), t.get('duration'), t.get('progress'), t.get('parent'), user_id] + ([t.get('pdfpage')] if 'pdfpage' in t else [])))
    # Insert links
    for l in data.get('links', []):
        conn.execute('INSERT INTO links (id, source, target, type, user_id) VALUES (?, ?, ?, ?, ?)',
            (l.get('id'), l.get('source'), l.get('target'), l.get('type'), user_id))
    # Insert PDF associations
    for p in data.get('pdf_associations', []):
        conn.execute('INSERT INTO pdf_associations (id, task_id, pdf_page, user_id) VALUES (?, ?, ?, ?)',
            (p.get('id'), p.get('task_id'), p.get('pdf_page'), user_id))
    # Insert resources
    for r in data.get('resources', []):
        name = r.get('name')
        if not name:
            continue
        # Save all fields for resources if present
        conn.execute('INSERT INTO resources (id, name, user_id) VALUES (?, ?, ?)',
            (r.get('id'), name, user_id))
    # Insert task_resources
    for tr in data.get('task_resources', []):
        conn.execute('INSERT INTO task_resources (id, task_id, resource_id, allocation, user_id) VALUES (?, ?, ?, ?, ?)',
            (tr.get('id'), tr.get('task_id'), tr.get('resource_id'), tr.get('allocation', 1.0), user_id))
    conn.commit()
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(debug=True)
