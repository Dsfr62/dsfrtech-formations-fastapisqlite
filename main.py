from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel

from db_session import create_db_and_tables, get_session, Student

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
async def root():
    return {"message": "Hello World"}


class CreateStudent(BaseModel):
    name: str
    age: int | None = None


@app.post("/students", response_model=Student)
async def create_student(data: CreateStudent, session: SessionDep):
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


@app.get("/students", response_model=list[Student])
async def get_students(session: SessionDep):
    students = session.exec(select(Student).limit(3))
    return students


@app.get("/students/{id}", response_model=Student)
async def get_student(id: int, session: SessionDep):
    student = session.get(Student, id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


class UpdateStudent(BaseModel):
    name: str | None = None
    age: int | None = None


@app.put("/students/{id}", response_model=Student)
async def update_student(id: int, data: UpdateStudent, session: SessionDep):
    student = session.get(Student, id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    student_data = data.model_dump(exclude_unset=True)
    for key, value in student_data.items():
        setattr(student, key, value)
    session.commit()
    session.refresh(student)
    return student


@app.delete("/students/{id}", response_model=Student)
async def delete_student(id: int, session: SessionDep):
    student = session.get(Student, id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    session.delete(student)
    session.commit()
    return student
