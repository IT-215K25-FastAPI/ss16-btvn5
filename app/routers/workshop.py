from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/workshops", tags=["Workshops"])

@router.post("", response_model=schemas.WorkshopResponse, status_code=status.HTTP_201_CREATED)
def create_workshop(workshop: schemas.WorkshopCreate, db: Session = Depends(get_db)):
    new_workshop = models.Workshop(**workshop.model_dump())
    db.add(new_workshop)
    db.commit()
    db.refresh(new_workshop)
    return new_workshop

@router.get("", response_model=List[schemas.WorkshopResponse])
def get_workshops(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    workshops = db.scalars(select(models.Workshop).offset(skip).limit(limit)).all()
    return workshops

@router.get("/{id}", response_model=schemas.WorkshopResponse)
def get_workshop(id: int, db: Session = Depends(get_db)):
    workshop = db.scalars(select(models.Workshop).where(models.Workshop.id == id)).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")
    return workshop

@router.get("/{id}/students", response_model=schemas.WorkshopWithStudentsResponse)
def get_workshop_students(id: int, db: Session = Depends(get_db)):
    workshop = db.scalars(select(models.Workshop).where(models.Workshop.id == id)).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")
        
    stmt = (
        select(models.Student)
        .join(models.Registration, models.Student.id == models.Registration.student_id)
        .where(
            models.Registration.workshop_id == id,
            models.Registration.status == "REGISTERED"
        )
    )
    students = db.scalars(stmt).all()
    
    result = schemas.WorkshopResponse.model_validate(workshop).model_dump()
    result["students"] = students
    
    return result
