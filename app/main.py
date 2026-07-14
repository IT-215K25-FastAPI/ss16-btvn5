from fastapi import FastAPI
from app import models
from app.database import engine
from app.routers import student, workshop, registration

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Workshop Registration System")

app.include_router(student.router)
app.include_router(workshop.router)
app.include_router(registration.router)
