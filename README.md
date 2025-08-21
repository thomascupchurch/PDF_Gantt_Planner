# PDF Gantt Planner

A project management web application that integrates a PDF viewer with a Gantt chart planner. Built with Python (Flask), SQLite, and dhtmlxGantt.

## Features
- Upload and view project PDFs
- Create, edit, and manage tasks with a Gantt chart
- Save and load multiple projects
- Assign resources and dependencies
- Export/import project data

## Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation
1. Clone this repository:
   ```
   git clone <repo-url>
   cd PDF_Gantt_Planner
   ```
2. Install dependencies:
   ```
   pip install flask
   ```
3. Initialize the database:
   ```
   python db.py
   ```
4. Run the app:
   ```
   python app.py
   ```
5. Open your browser and go to `http://localhost:5000`

## Project Structure
- `app.py` - Main Flask backend
- `db.py` - Database initialization
- `schema.sql` - Database schema
- `templates/` - HTML templates
- `static/` - Static files (JS, CSS)

## License
MIT License
