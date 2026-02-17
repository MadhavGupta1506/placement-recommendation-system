from schemas import JobCreate
from database import get_db
from models import Student, Job
from text_utils import  job_to_text,student_to_text
from embedding import create_embedding
from sqlalchemy.orm import Session
from qdrant_client.models import PointStruct
from qdrant_setup import client
from fastapi import APIRouter, Depends,HTTPException
from qdrant_client.models import Filter, FieldCondition, Range


router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("/jobs")
def add_job(data: JobCreate, db: Session = Depends(get_db)):
    job = Job(**data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)

    text = job_to_text(job)
    vector = create_embedding(text)

    client.upsert(
    collection_name="jobs",
    points=[
        PointStruct(
            id=job.id,
            vector=vector,
            payload={
                "company": job.company,
                "role": job.role,
                "min_cgpa": job.min_cgpa
            }
        )
    ]
)


    return {"message": "Job added"}


@router.get("/jobs")
def get_all_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).all()
    return {
        "jobs": [
            {
                "id": job.id,
                "company": job.company,
                "role": job.role,
                "required_skills": job.required_skills,
                "min_cgpa": job.min_cgpa
            }
            for job in jobs
        ]
    }


@router.get("/match-jobs/{student_id}")
def match_jobs(student_id: int, db: Session = Depends(get_db)):
    
    # 1. Get student from database
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # 2. Convert student to text
    text = student_to_text(student)

    # 3. Create embedding
    vector = create_embedding(text)

    # 4. Search similar jobs in Qdrant
    results = client.query_points(
    collection_name="jobs",
    query=vector,
    query_filter=Filter(
        must=[
            FieldCondition(
                key="min_cgpa",
                range=Range(lte=student.cgpa)
            )
        ]
    ),
    limit=5
)


    # 5. Return results
    matched_jobs = []

    for item in results.points:
        matched_jobs.append({
            "job_id": item.id,
            "score": item.score,
            "company": item.payload.get("company"),
            "role": item.payload.get("role")
        })

    return {
        "student": student.name,
        "matches": matched_jobs
    }
