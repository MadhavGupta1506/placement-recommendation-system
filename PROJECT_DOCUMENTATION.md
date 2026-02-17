# Placement AI - Complete Project Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [File-by-File Explanation](#file-by-file-explanation)
5. [Complete Data Flow](#complete-data-flow)
6. [API Endpoints Flow](#api-endpoints-flow)
7. [Vector Similarity Matching](#vector-similarity-matching)
8. [How to Run](#how-to-run)

---

## 🎯 Project Overview

**Placement AI** is an intelligent job placement matching system that uses **AI-powered vector embeddings** to match students with suitable job opportunities based on their skills and academic performance.

### Core Concept
Instead of simple keyword matching, this system:
1. Converts student profiles into semantic vectors (numerical representations)
2. Converts job requirements into semantic vectors
3. Uses cosine similarity to find the best matches
4. This means students can match with jobs even if exact keywords don't match, because the AI understands semantic meaning

---

## 🛠 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend Framework** | FastAPI | RESTful API server |
| **Database** | PostgreSQL | Relational data storage |
| **ORM** | SQLAlchemy | Database operations |
| **Vector Database** | Qdrant | Similarity search |
| **Embedding Model** | SentenceTransformers | Text → Vector conversion |
| **Model Used** | all-MiniLM-L6-v2 | 384-dimensional embeddings |

---

## 📁 Project Structure

```
placement_ai/
├── main.py              # FastAPI application & API endpoints
├── models.py            # SQLAlchemy database models
├── database.py          # Database configuration
├── embedding.py         # Text embedding generation
├── text_utils.py        # Text formatting utilities
├── qdrant_setup.py      # Vector database setup
├── index_data.py        # Reindex existing data
└── __pycache__/         # Python cache files
```

---

## 📄 File-by-File Explanation

### 1. **database.py** - Database Configuration
```python
PURPOSE: Sets up PostgreSQL connection
```

**What it does:**
- Defines database connection URL
- Creates SQLAlchemy engine
- Creates SessionLocal for database sessions
- Provides Base class for ORM models

**Key Components:**
- `DATABASE_URL`: PostgreSQL connection string
- `engine`: SQLAlchemy engine instance
- `SessionLocal`: Factory for creating database sessions
- `Base`: Declarative base for models

---

### 2. **models.py** - Database Schema
```python
PURPOSE: Defines database table structures
```

**Student Model:**
- `id`: Primary key (auto-generated)
- `name`: Student name
- `skills`: Text field for skills (e.g., "Python, Java, Machine Learning")
- `cgpa`: Grade point average (0.0 - 10.0)

**Job Model:**
- `id`: Primary key (auto-generated)
- `company`: Company name
- `role`: Job role/title
- `required_skills`: Required skills description
- `min_cgpa`: Minimum CGPA requirement

---

### 3. **text_utils.py** - Text Formatting
```python
PURPOSE: Convert database objects into text for embedding
```

**Functions:**

**`student_to_text(student)`**
- Converts student object into descriptive text
- Format: "Student {name}\nSkills: {skills}\nCGPA: {cgpa}"
- This text is what gets converted to a vector

**`job_to_text(job)`**
- Converts job object into descriptive text
- Format: "Company: {company}\nRole: {role}\nSkills: {skills}\nMinimum CGPA: {cgpa}"
- This text is what gets converted to a vector

**Why?** The AI model needs text input, not raw database objects.

---

### 4. **embedding.py** - AI Vector Generation
```python
PURPOSE: Convert text into numerical vectors
```

**How it works:**
1. Loads pre-trained model: `all-MiniLM-L6-v2`
2. This model was trained on millions of sentences
3. It understands semantic meaning of text

**Function: `create_embedding(text)`**
- **Input**: Any text string
- **Process**: Model converts text → 384-dimensional vector
- **Output**: List of 384 floating-point numbers
- **Why 384?** That's the size of this particular model's output

**Example:**
```python
text = "Student with Python and Machine Learning skills"
vector = create_embedding(text)
# Returns: [0.023, -0.156, 0.789, ..., 0.234]  (384 numbers)
```

---

### 5. **qdrant_setup.py** - Vector Database
```python
PURPOSE: Setup vector storage and similarity search
```

**Configuration:**
- **Mode**: In-memory (no external server needed)
- **Vector Size**: 384 (matches embedding model)
- **Distance Metric**: Cosine similarity

**Function: `create_collections()`**
- Creates 2 collections (like tables):
  - `students` - stores student vectors
  - `jobs` - stores job vectors
- Each collection configured for 384-dimensional vectors
- Uses cosine similarity for matching

**Collections Structure:**
```
students collection:
├── id: student ID
├── vector: [384 numbers]
└── payload: {name, cgpa}

jobs collection:
├── id: job ID
├── vector: [384 numbers]
└── payload: {company, role, min_cgpa}
```

---

### 6. **index_data.py** - Data Indexing
```python
PURPOSE: Index existing database records into Qdrant
```

**Function: `index_existing_data()`**

**Process:**
1. **Connect to database**
2. **For each student:**
   - Retrieve from PostgreSQL
   - Convert to text
   - Generate embedding
   - Store in Qdrant students collection
3. **For each job:**
   - Retrieve from PostgreSQL
   - Convert to text
   - Generate embedding
   - Store in Qdrant jobs collection
4. **Close database connection**

**When it runs:** Automatically during application startup

---

### 7. **main.py** - FastAPI Application
```python
PURPOSE: HTTP API server and endpoints
```

**Application Lifecycle:**

**Startup (lifespan function):**
1. Create Qdrant collections
2. Index all existing data
3. Application ready to serve requests

**Dependency: `get_db()`**
- Provides database session to endpoints
- Automatically closes session after request

**Pydantic Models:**
- `StudentCreate` - validates student creation requests
- `JobCreate` - validates job creation requests

---

## 🔄 Complete Data Flow

### **Flow 1: Adding a Student**

```
1. CLIENT REQUEST
   POST /students
   Body: {"name": "John", "skills": "Python, AI", "cgpa": 8.5}
   
2. FASTAPI VALIDATION
   ↓ Validates against StudentCreate schema
   
3. DATABASE STORAGE
   ↓ Creates Student record in PostgreSQL
   ↓ Gets auto-generated ID (e.g., 123)
   
4. TEXT CONVERSION
   ↓ student_to_text(student)
   ↓ "Student John\nSkills: Python, AI\nCGPA: 8.5"
   
5. EMBEDDING GENERATION
   ↓ create_embedding(text)
   ↓ [0.023, -0.156, 0.789, ..., 0.234]  (384 numbers)
   
6. VECTOR STORAGE
   ↓ Upsert to Qdrant students collection
   ↓ id=123, vector=[...], payload={name, cgpa}
   
7. RESPONSE
   {"message": "Student added"}
```

---

### **Flow 2: Adding a Job**

```
1. CLIENT REQUEST
   POST /jobs
   Body: {"company": "Google", "role": "ML Engineer", 
          "required_skills": "Python, TensorFlow", "min_cgpa": 8.0}
   
2. FASTAPI VALIDATION
   ↓ Validates against JobCreate schema
   
3. DATABASE STORAGE
   ↓ Creates Job record in PostgreSQL
   ↓ Gets auto-generated ID (e.g., 456)
   
4. TEXT CONVERSION
   ↓ job_to_text(job)
   ↓ "Company: Google\nRole: ML Engineer\nSkills: Python, TensorFlow\nMinimum CGPA: 8.0"
   
5. EMBEDDING GENERATION
   ↓ create_embedding(text)
   ↓ [0.145, -0.267, 0.456, ..., 0.789]  (384 numbers)
   
6. VECTOR STORAGE
   ↓ Upsert to Qdrant jobs collection
   ↓ id=456, vector=[...], payload={company, role, min_cgpa}
   
7. RESPONSE
   {"message": "Job added"}
```

---

### **Flow 3: Matching Jobs for a Student** ⭐ (Most Important)

```
1. CLIENT REQUEST
   GET /match-jobs/123
   (Looking for jobs matching student ID=123)
   
2. FETCH STUDENT
   ↓ Query PostgreSQL for student with ID=123
   ↓ Student(id=123, name="John", skills="Python, AI", cgpa=8.5)
   ↓ If not found → Return 404 error
   
3. TEXT CONVERSION
   ↓ student_to_text(student)
   ↓ "Student John\nSkills: Python, AI\nCGPA: 8.5"
   
4. EMBEDDING GENERATION
   ↓ create_embedding(text)
   ↓ [0.023, -0.156, 0.789, ..., 0.234]  (384 numbers)
   ↓ This is the QUERY VECTOR
   
5. VECTOR SIMILARITY SEARCH
   ↓ Search Qdrant jobs collection
   ↓ Find 5 most similar job vectors
   ↓ Uses COSINE SIMILARITY
   
   How Cosine Similarity Works:
   ┌─────────────────────────────────────┐
   │ Student Vector: [0.023, -0.156, ...] │
   │        VS                             │
   │ Job 1 Vector:   [0.145, -0.267, ...] │ → Score: 0.89 (High match!)
   │ Job 2 Vector:   [0.234, 0.123, ...]  │ → Score: 0.72 (Medium match)
   │ Job 3 Vector:   [-0.456, 0.789, ...] │ → Score: 0.45 (Low match)
   └─────────────────────────────────────┘
   
   Score Range: 0.0 (no match) to 1.0 (perfect match)
   
6. RESULTS PROCESSING
   ↓ Qdrant returns top 5 matches with scores
   ↓ Each result contains: id, score, payload
   
7. RESPONSE FORMATTING
   {
     "student": "John",
     "matches": [
       {
         "job_id": 456,
         "score": 0.89,
         "company": "Google",
         "role": "ML Engineer"
       },
       {
         "job_id": 457,
         "score": 0.82,
         "company": "Microsoft",
         "role": "AI Developer"
       },
       ...
     ]
   }
```

---

### **Flow 4: Retrieving All Students**

```
1. CLIENT REQUEST
   GET /students
   
2. DATABASE QUERY
   ↓ Query all students from PostgreSQL
   
3. RESPONSE FORMATTING
   ↓ Convert each student to dictionary
   {
     "students": [
       {"id": 1, "name": "John", "skills": "Python, AI", "cgpa": 8.5},
       {"id": 2, "name": "Alice", "skills": "Java, React", "cgpa": 9.0},
       ...
     ]
   }
```

---

### **Flow 5: Retrieving All Jobs**

```
1. CLIENT REQUEST
   GET /jobs
   
2. DATABASE QUERY
   ↓ Query all jobs from PostgreSQL
   
3. RESPONSE FORMATTING
   {
     "jobs": [
       {"id": 1, "company": "Google", "role": "ML Engineer", 
        "required_skills": "Python, TensorFlow", "min_cgpa": 8.0},
       {"id": 2, "company": "Amazon", "role": "Backend Developer", 
        "required_skills": "Java, AWS", "min_cgpa": 7.5},
       ...
     ]
   }
```

---

## 🎯 Vector Similarity Matching

### Why Vector Embeddings?

**Traditional Keyword Matching:**
```
Student: "Python, Machine Learning"
Job 1: "Python, ML required"         → MATCH ✓
Job 2: "AI and Deep Learning skills" → NO MATCH ✗
```

**Vector Similarity Matching (This system):**
```
Student: "Python, Machine Learning"
Job 1: "Python, ML required"         → Score: 0.92 ✓
Job 2: "AI and Deep Learning skills" → Score: 0.85 ✓
```

Even though Job 2 doesn't have exact keywords, the AI understands that:
- "Machine Learning" ≈ "Deep Learning" (related concepts)
- "ML" ≈ "AI" (related concepts)

### How Cosine Similarity Works

**Mathematical Representation:**
```
cosine_similarity(A, B) = (A · B) / (||A|| × ||B||)

Where:
- A · B = dot product of vectors
- ||A|| = magnitude of vector A
- ||B|| = magnitude of vector B
```

**Practical Example:**
```python
Student Vector: [0.5, 0.3, 0.8] (simplified to 3D)
Job Vector:     [0.6, 0.4, 0.7]

Similarity = High → Student is a good match for this job!
```

---

## 🔗 API Endpoints Flow

### **Endpoint 1: POST /students**
**Purpose:** Add a new student

**Request:**
```json
POST http://localhost:8000/students
Content-Type: application/json

{
  "name": "John Doe",
  "skills": "Python, Django, PostgreSQL",
  "cgpa": 8.5
}
```

**Response:**
```json
{
  "message": "Student added"
}
```

**Internal Flow:**
1. Validate input
2. Save to PostgreSQL
3. Convert to text
4. Generate vector embedding
5. Store vector in Qdrant

---

### **Endpoint 2: GET /students**
**Purpose:** Get all students

**Request:**
```
GET http://localhost:8000/students
```

**Response:**
```json
{
  "students": [
    {
      "id": 1,
      "name": "John Doe",
      "skills": "Python, Django, PostgreSQL",
      "cgpa": 8.5
    }
  ]
}
```

**Internal Flow:**
1. Query PostgreSQL for all students
2. Format as JSON array
3. Return response

---

### **Endpoint 3: POST /jobs**
**Purpose:** Add a new job

**Request:**
```json
POST http://localhost:8000/jobs
Content-Type: application/json

{
  "company": "Google",
  "role": "Backend Developer",
  "required_skills": "Python, FastAPI, Docker",
  "min_cgpa": 8.0
}
```

**Response:**
```json
{
  "message": "Job added"
}
```

**Internal Flow:**
1. Validate input
2. Save to PostgreSQL
3. Convert to text
4. Generate vector embedding
5. Store vector in Qdrant

---

### **Endpoint 4: GET /jobs**
**Purpose:** Get all jobs

**Request:**
```
GET http://localhost:8000/jobs
```

**Response:**
```json
{
  "jobs": [
    {
      "id": 1,
      "company": "Google",
      "role": "Backend Developer",
      "required_skills": "Python, FastAPI, Docker",
      "min_cgpa": 8.0
    }
  ]
}
```

**Internal Flow:**
1. Query PostgreSQL for all jobs
2. Format as JSON array
3. Return response

---

### **Endpoint 5: GET /match-jobs/{student_id}** ⭐
**Purpose:** Find best matching jobs for a student

**Request:**
```
GET http://localhost:8000/match-jobs/1
```

**Response:**
```json
{
  "student": "John Doe",
  "matches": [
    {
      "job_id": 1,
      "score": 0.89,
      "company": "Google",
      "role": "Backend Developer"
    },
    {
      "job_id": 2,
      "score": 0.76,
      "company": "Microsoft",
      "role": "Software Engineer"
    }
  ]
}
```

**Internal Flow:**
1. Fetch student from PostgreSQL
2. Convert student to text
3. Generate vector embedding
4. Search Qdrant for similar job vectors
5. Return top 5 matches with scores

---

## 🚀 How to Run

### Prerequisites
```bash
# PostgreSQL database running
# Python 3.8+
# Virtual environment
```

### Setup
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary sentence-transformers qdrant-client

# Run the application
uvicorn main:app --reload
```

### Access
- **API Docs**: http://localhost:8000/docs
- **API Base**: http://localhost:8000

---

## 🔍 Key Concepts Summary

| Concept | Explanation |
|---------|-------------|
| **Embedding** | Converting text into numerical vectors (384 numbers) |
| **Vector Database** | Qdrant stores vectors for fast similarity search |
| **Cosine Similarity** | Measures how similar two vectors are (0-1 score) |
| **Semantic Matching** | Understanding meaning, not just keywords |
| **Dual Storage** | PostgreSQL (structured data) + Qdrant (vectors) |

---

## 💡 Why This Architecture?

1. **PostgreSQL** - Reliable storage for structured data (students, jobs)
2. **Qdrant** - Lightning-fast vector similarity search
3. **SentenceTransformers** - Pre-trained AI model, no training needed
4. **FastAPI** - Modern, fast, automatic API documentation
5. **In-Memory Qdrant** - No external dependencies for development

---

## 🎓 Example Use Case

**Scenario:**
- Student: "John" with skills "Python, Machine Learning, TensorFlow"
- Jobs in system:
  - Job A: "Python Developer" (requires: Python, Django)
  - Job B: "ML Engineer" (requires: TensorFlow, PyTorch, AI)
  - Job C: "Frontend Developer" (requires: React, JavaScript)

**When John searches for jobs:**
1. System converts John's profile → vector
2. System compares with all job vectors
3. Results:
   - Job B: 0.91 (High match - ML + TensorFlow overlap)
   - Job A: 0.75 (Medium match - Python overlap)
   - Job C: 0.32 (Low match - no overlap)

**John sees Job B first!** Even though he doesn't have "PyTorch" or "AI" explicitly, the system understands his ML and TensorFlow skills are relevant.

---

## 📊 System Architecture Diagram

```
┌─────────────┐
│   CLIENT    │
│  (Browser)  │
└──────┬──────┘
       │ HTTP Request
       ↓
┌─────────────────────┐
│     FastAPI         │ main.py
│   (API Server)      │
└──────┬──────┬───────┘
       │      │
       │      └─────────────────┐
       ↓                        ↓
┌─────────────┐        ┌──────────────┐
│ PostgreSQL  │        │   Qdrant     │
│  Database   │        │   (Vectors)  │
│             │        │              │
│ Students    │        │  students    │
│ Jobs        │        │  jobs        │
└─────────────┘        └──────────────┘
       ↑                        ↑
       │                        │
       └────────┬───────────────┘
                │
         ┌──────┴──────┐
         │  Embedding  │
         │   Model     │
         │ (MiniLM-L6) │
         └─────────────┘
```

---

## 🏁 Conclusion

This system combines:
- **Traditional database** for structured storage
- **AI embeddings** for semantic understanding
- **Vector search** for intelligent matching

The result is a placement system that thinks like a human recruiter, understanding that "Machine Learning" and "Deep Learning" are related, even if the exact words don't match!
