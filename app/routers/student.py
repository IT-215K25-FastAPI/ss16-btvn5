from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/students", tags=["Students"])

@router.post("", response_model=schemas.StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    db_student = db.scalars(
        select(models.Student).where(
            (models.Student.email == student.email) | 
            (models.Student.student_code == student.student_code)
        )
    ).first()
    
    if db_student:
        raise HTTPException(status_code=400, detail="Mã sinh viên hoặc email đã tồn tại")
    
    new_student = models.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@router.get("", response_model=List[schemas.StudentResponse])
def get_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    students = db.scalars(select(models.Student).offset(skip).limit(limit)).all()
    return students

@router.get("/{id}/workshops", response_model=schemas.StudentWithWorkshopsResponse)
def get_student_workshops(id: int, db: Session = Depends(get_db)):
    student = db.scalars(select(models.Student).where(models.Student.id == id)).first()
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    
    stmt = (
        select(models.Workshop)
        .join(models.Registration, models.Workshop.id == models.Registration.workshop_id)
        .where(
            models.Registration.student_id == id,
            models.Registration.status == "REGISTERED"
        )
    )
    workshops = db.scalars(stmt).all()
    
    result = schemas.StudentResponse.model_validate(student).model_dump()
    result["workshops"] = workshops
    
    return result
