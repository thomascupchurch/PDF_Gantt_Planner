DROP TABLE IF EXISTS task_files;

CREATE TABLE task_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    user_id TEXT
);
DROP TABLE IF EXISTS resources;
DROP TABLE IF EXISTS task_resources;

CREATE TABLE resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    user_id TEXT
);

CREATE TABLE task_resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    resource_id INTEGER NOT NULL,
    allocation REAL DEFAULT 1.0, -- 1.0 = full allocation
    user_id TEXT
);
-- Database schema for tasks, links, and PDF associations
DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS links;
DROP TABLE IF EXISTS pdf_associations;

CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    start_date TEXT,
    duration INTEGER,
    progress REAL,
    parent INTEGER,
    pdfpage INTEGER,
    user_id TEXT
);

CREATE TABLE links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source INTEGER NOT NULL,
    target INTEGER NOT NULL,
    type TEXT,
    user_id TEXT
);

CREATE TABLE pdf_associations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    pdf_page INTEGER,
    user_id TEXT
);
