from pydantic import BaseModel, Field, ConfigDict
from datetime import date


class BookCreate(BaseModel):
    title: str
    author: str
    category: str
    total_copies: int = Field(ge=1)
    isbn: str | None = None


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    category: str
    total_copies: int
    available_copies: int

    model_config = ConfigDict(from_attributes=True)


class StudentCreate(BaseModel):
    name: str
    email: str
    department: str


class StudentOut(BaseModel):
    id: int
    name: str
    email: str
    department: str

    model_config = ConfigDict(from_attributes=True)


class IssueCreate(BaseModel):
    book_id: int
    student_id: int
    due_date: date

class BookUpdate(BaseModel):
    title: str
    author: str
    category: str
    total_copies: int = Field(ge=1)


class StudentUpdate(BaseModel):
    name: str
    email: str
    department: str    