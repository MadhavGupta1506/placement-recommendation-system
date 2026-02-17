from database import get_db
from schemas import StudentCreate
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models import Student
from text_utils import student_to_text
from embedding import create_embedding
from qdrant_client.models import PointStruct
from qdrant_setup import client
router = APIRouter(prefix="/students", tags=["students"])

@router.get("/students")
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(Student).all()
    return {
        "students": [
            {
                "id": student.id,
                "name": student.name,
                "skills": student.skills,
                "cgpa": student.cgpa
            }
            for student in students
        ]
    }


@router.post("/students")
def add_student(data: StudentCreate, db: Session = Depends(get_db)):
    student = Student(**data.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)

    # Convert to text
    text = student_to_text(student)

    # Create embedding
    vector = create_embedding(text)

    # Store in Qdrant
    client.upsert(
    collection_name="students",
    points=[
        PointStruct(
            id=student.id,
            vector=vector,
            payload={
                "name": student.name,
                "cgpa": student.cgpa
                }
            )
        ]
    )


    return {"message": "Student added"}

