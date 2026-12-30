# Library Management System

A Library Management System built using **Python FastAPI, MySQL, HTML, CSS, and JavaScript**. This application helps manage books, students, and book issue/return records through a simple web interface.

## Features

- Dashboard with library statistics
- Add, view, update, and delete books
- Add, view, update, and delete students
- Issue books to students
- Return issued books
- Track available book copies
- MySQL database integration
- REST API using FastAPI

## Technologies Used

**Backend**
- Python
- FastAPI
- SQLAlchemy
- PyMySQL

**Frontend**
- HTML5
- CSS3
- JavaScript

**Database**
- MySQL

## Project Structure

```text
Library_Management_System/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Library_Management_System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate virtual environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure MySQL Database

Create a database in MySQL:

```sql
CREATE DATABASE library_db;
```

Update your MySQL username and password in `database.py`.

### 5. Run FastAPI Backend

From the backend folder:

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Run Frontend

Open `frontend/index.html` using the VS Code Live Server extension.

## Application Modules

- **Dashboard:** Displays library statistics.
- **Books:** Manages book information and copies.
- **Students:** Manages student records.
- **Issue / Return:** Handles book issuing and returning operations.

## Author

**Arya Dhuri**

Computer Engineering Student

## Project Purpose

This project was developed to practice backend development, REST API creation, database integration, and frontend-backend communication using Python and FastAPI.
