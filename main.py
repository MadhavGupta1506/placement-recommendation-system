from fastapi import FastAPI
from database import engine, Base
from qdrant_setup import client, create_collections
from contextlib import asynccontextmanager
from index_data import index_existing_data
from routes.student import router as student_router
from routes.jobs import router as jobs_router

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_collections()
    index_existing_data()
    yield
    # Shutdown (if needed in future)

app = FastAPI(lifespan=lifespan)

app.include_router(student_router)
app.include_router(jobs_router)