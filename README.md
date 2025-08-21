# Project Management App with PDF Reader and Gantt Chart Planner

This is a Python-based web application that integrates a PDF reader with a project planner capable of generating Gantt charts.

## Features
- Upload and view PDF documents in the browser (using PDF.js)
- Create, edit, and manage project tasks
- Visualize project timelines with interactive Gantt charts
- All features accessible from a single web interface

## Technology Stack
- Python 3.x
- Flask (web framework)
- PDF.js (for PDF viewing, embedded in the web page)
- JavaScript Gantt chart library (embedded via CDN)

## Getting Started
1. Ensure you have Python 3.x installed
2. Install dependencies:
   ```sh
   pip install flask
   ```
3. Run the app:
   ```sh
   python app.py
   ```
4. Open your browser and go to `http://localhost:5000`

## Project Structure
- `app.py` - Main Flask application
- `templates/` - HTML templates
- `static/` - Static files (JS, CSS, PDF.js, Gantt chart library)

## License
MIT
