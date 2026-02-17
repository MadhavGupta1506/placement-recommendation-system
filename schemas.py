from pydantic import BaseModel
class StudentCreate(BaseModel):
    name: str
    skills: str
    cgpa: float


class JobCreate(BaseModel):
    company: str
    role: str
    required_skills: str
    min_cgpa: float

