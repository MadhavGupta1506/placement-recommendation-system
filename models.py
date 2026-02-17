from sqlalchemy import Column, Integer, String, Float, Text
from database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    skills = Column(Text)
    cgpa = Column(Float)


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String)
    role = Column(String)
    required_skills = Column(Text)
    min_cgpa = Column(Float)
