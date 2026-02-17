from database import SessionLocal
from models import Student, Job
from embedding import create_embedding
from text_utils import student_to_text, job_to_text
from qdrant_setup import client
from qdrant_client.models import PointStruct


def index_existing_data():
    db = SessionLocal()

    print("Indexing existing students...")
    students = db.query(Student).all()

    for student in students:
        text = student_to_text(student)
        vector = create_embedding(text)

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

    print(f"Indexed {len(students)} students")


    print("Indexing existing jobs...")
    jobs = db.query(Job).all()

    for job in jobs:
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


    print(f"Indexed {len(jobs)} jobs")

    db.close()
