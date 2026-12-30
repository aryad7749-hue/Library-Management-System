from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import Base, engine, get_db
import models
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library Management System", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Library Management System API is running"}

@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return {
        "total_books": db.query(models.Book).count(),
        "total_students": db.query(models.Student).count(),
        "issued_books": db.query(models.BookIssue).filter(models.BookIssue.status == "Issued").count(),
        "available_copies": sum(x.available_copies for x in db.query(models.Book).all()),
    }

# BOOKS
@app.post("/books", response_model=schemas.BookOut, status_code=201)
def create_book(data: schemas.BookCreate, db: Session = Depends(get_db)):
    if data.isbn and db.query(models.Book).filter(models.Book.isbn == data.isbn).first():
        raise HTTPException(409, "ISBN already exists")
    book = models.Book(**data.model_dump(), available_copies=data.total_copies)
    db.add(book); db.commit(); db.refresh(book)
    return book

@app.get("/books", response_model=list[schemas.BookOut])
def list_books(search: str = Query(default=""), db: Session = Depends(get_db)):
    query = db.query(models.Book)
    if search:
        term = f"%{search}%"
        query = query.filter(or_(models.Book.title.ilike(term), models.Book.author.ilike(term), models.Book.category.ilike(term)))
    return query.order_by(models.Book.id.desc()).all()

@app.put("/books/{book_id}", response_model=schemas.BookOut)
def update_book(book_id: int, data: schemas.BookUpdate, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book: raise HTTPException(404, "Book not found")
    if data.isbn and db.query(models.Book).filter(models.Book.isbn == data.isbn, models.Book.id != book_id).first():
        raise HTTPException(409, "ISBN already exists")
    issued_count = book.total_copies - book.available_copies
    if data.total_copies < issued_count:
        raise HTTPException(400, f"Cannot set total copies below currently issued copies ({issued_count})")
    for key, value in data.model_dump().items():
        setattr(book, key, value)
    book.available_copies = data.total_copies - issued_count
    db.commit(); db.refresh(book)
    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book: raise HTTPException(404, "Book not found")
    if db.query(models.BookIssue).filter(models.BookIssue.book_id == book_id, models.BookIssue.status == "Issued").first():
        raise HTTPException(400, "Cannot delete a book that is currently issued")
    db.delete(book); db.commit()
    return {"message": "Book deleted"}

# STUDENTS
@app.post("/students", response_model=schemas.StudentOut, status_code=201)
def create_student(data: schemas.StudentCreate, db: Session = Depends(get_db)):
    if db.query(models.Student).filter(models.Student.email == data.email).first():
        raise HTTPException(409, "Email already registered")
    student = models.Student(**data.model_dump())
    db.add(student); db.commit(); db.refresh(student)
    return student

@app.get("/students", response_model=list[schemas.StudentOut])
def list_students(search: str = Query(default=""), db: Session = Depends(get_db)):
    query = db.query(models.Student)
    if search:
        term = f"%{search}%"
        query = query.filter(or_(models.Student.name.ilike(term), models.Student.email.ilike(term), models.Student.department.ilike(term)))
    return query.order_by(models.Student.id.desc()).all()

@app.put("/students/{student_id}", response_model=schemas.StudentOut)
def update_student(student_id: int, data: schemas.StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student: raise HTTPException(404, "Student not found")
    duplicate = db.query(models.Student).filter(models.Student.email == data.email, models.Student.id != student_id).first()
    if duplicate: raise HTTPException(409, "Email already registered")
    for key, value in data.model_dump().items(): setattr(student, key, value)
    db.commit(); db.refresh(student)
    return student

@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student: raise HTTPException(404, "Student not found")
    if db.query(models.BookIssue).filter(models.BookIssue.student_id == student_id, models.BookIssue.status == "Issued").first():
        raise HTTPException(400, "Cannot delete a student with an active issued book")
    db.delete(student); db.commit()
    return {"message": "Student deleted"}

# ISSUE / RETURN
@app.post("/issues", status_code=201)
def issue_book(data: schemas.IssueCreate, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == data.book_id).first()
    student = db.query(models.Student).filter(models.Student.id == data.student_id).first()
    if not book: raise HTTPException(404, "Book not found")
    if not student: raise HTTPException(404, "Student not found")
    if book.available_copies < 1: raise HTTPException(400, "No available copies")
    if data.due_date < date.today(): raise HTTPException(400, "Due date cannot be in the past")
    active = db.query(models.BookIssue).filter(
        models.BookIssue.book_id == data.book_id,
        models.BookIssue.student_id == data.student_id,
        models.BookIssue.status == "Issued"
    ).first()
    if active: raise HTTPException(400, "This student already has this book issued")
    issue = models.BookIssue(book_id=data.book_id, student_id=data.student_id, due_date=data.due_date)
    book.available_copies -= 1
    db.add(issue); db.commit(); db.refresh(issue)
    return {"message": "Book issued successfully", "issue_id": issue.id}

@app.get("/issues")
def list_issues(status: str = Query(default=""), db: Session = Depends(get_db)):
    query = db.query(models.BookIssue)
    if status: query = query.filter(models.BookIssue.status == status)
    rows = query.order_by(models.BookIssue.id.desc()).all()
    return [{
        "id": row.id, "book_id": row.book_id, "book_title": row.book.title,
        "student_id": row.student_id, "student_name": row.student.name,
        "issue_date": row.issue_date, "due_date": row.due_date,
        "return_date": row.return_date, "status": row.status
    } for row in rows]

@app.put("/issues/{issue_id}/return")
def return_book(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(models.BookIssue).filter(models.BookIssue.id == issue_id).first()
    if not issue: raise HTTPException(404, "Issue record not found")
    if issue.status == "Returned": raise HTTPException(400, "Book already returned")
    issue.status = "Returned"
    issue.return_date = date.today()
    issue.book.available_copies += 1
    db.commit()
    return {"message": "Book returned successfully"}
