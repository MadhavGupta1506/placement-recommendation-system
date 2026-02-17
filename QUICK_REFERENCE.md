# Quick Reference Guide - Placement AI

## 📚 All Files at a Glance

| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| **main.py** | API endpoints & app lifecycle | `app`, `lifespan()`, `get_db()`, 5 endpoints |
| **models.py** | Database schema | `Student`, `Job` |
| **database.py** | Database connection | `engine`, `SessionLocal`, `Base` |
| **embedding.py** | Vector generation | `create_embedding(text)` |
| **text_utils.py** | Text formatting | `student_to_text()`, `job_to_text()` |
| **qdrant_setup.py** | Vector DB config | `client`, `create_collections()` |
| **index_data.py** | Data indexing | `index_existing_data()` |

---

## 🔄 Data Flow Patterns

### Pattern 1: Create Entity (Student/Job)
```
Request → Validate → Save to DB → Get ID → Text Convert → Embed → Store Vector → Response
```

### Pattern 2: List Entities
```
Request → Query DB → Format Response → Send
```

### Pattern 3: Match Jobs (Most Complex)
```
Request → Get Student → Text Convert → Embed → Vector Search → Format Results → Response
```

---

## 🗂️ File Dependencies

```
main.py
  ├── imports: database.py (SessionLocal, engine, Base)
  ├── imports: models.py (Student, Job)
  ├── imports: embedding.py (create_embedding)
  ├── imports: text_utils.py (student_to_text, job_to_text)
  ├── imports: qdrant_setup.py (client, create_collections)
  └── imports: index_data.py (index_existing_data)

models.py
  └── imports: database.py (Base)

embedding.py
  └── imports: sentence_transformers (SentenceTransformer)

qdrant_setup.py
  └── imports: qdrant_client (QdrantClient, VectorParams, Distance)

index_data.py
  ├── imports: database.py (SessionLocal)
  ├── imports: models.py (Student, Job)
  ├── imports: embedding.py (create_embedding)
  ├── imports: text_utils.py (student_to_text, job_to_text)
  └── imports: qdrant_setup.py (client)

text_utils.py
  └── NO external imports (pure Python functions)

database.py
  └── imports: sqlalchemy (create_engine, sessionmaker, declarative_base)
```

---

## 🎯 API Endpoints Cheat Sheet

| Method | Endpoint | Purpose | Request Body | Response |
|--------|----------|---------|--------------|----------|
| POST | `/students` | Add student | `{name, skills, cgpa}` | `{message}` |
| GET | `/students` | List students | None | `{students: [...]}` |
| POST | `/jobs` | Add job | `{company, role, required_skills, min_cgpa}` | `{message}` |
| GET | `/jobs` | List jobs | None | `{jobs: [...]}` |
| GET | `/match-jobs/{id}` | Find matches | None | `{student, matches: [...]}` |

---

## 💾 Database Schemas

### Student Table
```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR,
    skills TEXT,
    cgpa FLOAT
);
```

### Job Table
```sql
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    company VARCHAR,
    role VARCHAR,
    required_skills TEXT,
    min_cgpa FLOAT
);
```

---

## 🧠 Vector Collections

### Students Collection (Qdrant)
```json
{
  "id": 123,
  "vector": [0.023, -0.156, ..., 0.234],  // 384 dimensions
  "payload": {
    "name": "John Doe",
    "cgpa": 8.5
  }
}
```

### Jobs Collection (Qdrant)
```json
{
  "id": 456,
  "vector": [0.145, -0.267, ..., 0.789],  // 384 dimensions
  "payload": {
    "company": "Google",
    "role": "ML Engineer",
    "min_cgpa": 8.0
  }
}
```

---

## 🔧 Key Functions Explained

### 1. create_embedding(text: str) → list[float]
**File:** embedding.py  
**Input:** Any text string  
**Output:** List of 384 floating-point numbers  
**Purpose:** Converts text to semantic vector using AI model

### 2. student_to_text(student: Student) → str
**File:** text_utils.py  
**Input:** Student object from database  
**Output:** Formatted text string  
**Purpose:** Converts student data into text for embedding

### 3. job_to_text(job: Job) → str
**File:** text_utils.py  
**Input:** Job object from database  
**Output:** Formatted text string  
**Purpose:** Converts job data into text for embedding

### 4. create_collections()
**File:** qdrant_setup.py  
**Input:** None  
**Output:** None (creates collections)  
**Purpose:** Initialize Qdrant vector collections

### 5. index_existing_data()
**File:** index_data.py  
**Input:** None  
**Output:** None (prints progress)  
**Purpose:** Index all existing DB records into Qdrant

### 6. get_db()
**File:** main.py  
**Input:** None  
**Output:** Database session (generator)  
**Purpose:** Dependency injection for database access

---

## 🚀 Startup Sequence

```
1. Import all modules
2. Create database tables (Base.metadata.create_all)
3. Initialize FastAPI app
4. Run lifespan startup:
   a. Create Qdrant collections
   b. Index existing data
5. App ready to accept requests
```

---

## 🎨 Request/Response Examples

### Add Student
```bash
curl -X POST http://localhost:8000/students \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Smith",
    "skills": "Java, Spring Boot, MySQL",
    "cgpa": 9.2
  }'

# Response:
{"message": "Student added"}
```

### Get All Students
```bash
curl http://localhost:8000/students

# Response:
{
  "students": [
    {
      "id": 1,
      "name": "Alice Smith",
      "skills": "Java, Spring Boot, MySQL",
      "cgpa": 9.2
    }
  ]
}
```

### Add Job
```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Microsoft",
    "role": "Software Engineer",
    "required_skills": "C#, .NET, Azure",
    "min_cgpa": 8.5
  }'

# Response:
{"message": "Job added"}
```

### Get All Jobs
```bash
curl http://localhost:8000/jobs

# Response:
{
  "jobs": [
    {
      "id": 1,
      "company": "Microsoft",
      "role": "Software Engineer",
      "required_skills": "C#, .NET, Azure",
      "min_cgpa": 8.5
    }
  ]
}
```

### Match Jobs for Student
```bash
curl http://localhost:8000/match-jobs/1

# Response:
{
  "student": "Alice Smith",
  "matches": [
    {
      "job_id": 1,
      "score": 0.87,
      "company": "Microsoft",
      "role": "Software Engineer"
    },
    {
      "job_id": 2,
      "score": 0.73,
      "company": "Amazon",
      "role": "Backend Developer"
    }
  ]
}
```

---

## 🧮 Similarity Score Interpretation

| Score Range | Match Quality | Meaning |
|-------------|---------------|---------|
| 0.90 - 1.00 | Excellent | Very strong match, highly recommended |
| 0.75 - 0.89 | Good | Strong match, good fit |
| 0.60 - 0.74 | Fair | Moderate match, worth considering |
| 0.40 - 0.59 | Weak | Low match, may not be suitable |
| 0.00 - 0.39 | Poor | Very weak match, likely not suitable |

---

## 🔍 Troubleshooting

### Issue: "Connection refused" to Qdrant
**Solution:** Using in-memory mode (`:memory:`), no server needed

### Issue: Database connection error
**Solution:** Check PostgreSQL is running and DATABASE_URL is correct

### Issue: Embeddings not matching well
**Solution:** Check text formatting in text_utils.py

### Issue: Slow startup
**Solution:** Model loading takes time on first run (normal)

---

## 📦 Dependencies

```
fastapi          # Web framework
uvicorn          # ASGI server
sqlalchemy       # ORM
psycopg2-binary  # PostgreSQL driver
sentence-transformers  # Embedding model
qdrant-client    # Vector database client
pydantic         # Data validation (included with FastAPI)
```

---

## 🎓 Learning Resources

**Vector Embeddings:**
- Embeddings convert text into mathematical vectors
- Similar meanings = similar vectors
- Enables semantic search

**Cosine Similarity:**
- Measures angle between vectors
- Range: -1 to 1 (we use 0 to 1)
- Higher = more similar

**SentenceTransformers:**
- Pre-trained on massive text datasets
- Understands context and meaning
- No training required

---

## 🌟 Best Practices

1. **Always close DB sessions** - `get_db()` handles this automatically
2. **Validate input** - Pydantic models do this automatically
3. **Keep text consistent** - Use text_utils.py functions
4. **Index after adding** - Done automatically in endpoints
5. **Handle errors** - Check for None/404 before processing

---

## 🎯 Common Operations

### Add multiple students programmatically:
```python
students = [
    {"name": "John", "skills": "Python, ML", "cgpa": 8.5},
    {"name": "Alice", "skills": "Java, React", "cgpa": 9.0}
]

for s in students:
    requests.post("http://localhost:8000/students", json=s)
```

### Find best matches for all students:
```python
for student_id in range(1, 100):
    response = requests.get(f"http://localhost:8000/match-jobs/{student_id}")
    if response.status_code == 200:
        print(f"Student {student_id}: {response.json()}")
```

---

This quick reference provides all essential information about the Placement AI system in one place!
