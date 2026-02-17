def student_to_text(student):
    return f"""
    Student {student.name}
    Skills: {student.skills}
    CGPA: {student.cgpa}
    """

def job_to_text(job):
    return f"""
    Company: {job.company}
    Role: {job.role}
    Skills: {job.required_skills}
    Minimum CGPA: {job.min_cgpa}
    """
