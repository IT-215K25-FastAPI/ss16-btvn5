from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/registrations", tags=["Registrations"])

@router.post("", response_model=schemas.RegistrationResponse, status_code=status.HTTP_201_CREATED)
def register_workshop(reg: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    student = db.scalars(select(models.Student).where(models.Student.id == reg.student_id)).first()
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    if student.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Sinh viên không còn hoạt động")

    workshop = db.scalars(select(models.Workshop).where(models.Workshop.id == reg.workshop_id)).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")
    
    if workshop.status == "CLOSED":
        raise HTTPException(status_code=400, detail="Workshop đã đóng đăng ký")
    if workshop.status == "FULL":
        raise HTTPException(status_code=400, detail="Workshop đã đủ người")
    if workshop.status == "CANCELLED":
        raise HTTPException(status_code=400, detail="Workshop đã bị hủy")

    existing_reg = db.scalars(
        select(models.Registration).where(
            models.Registration.student_id == reg.student_id,
            models.Registration.workshop_id == reg.workshop_id,
            models.Registration.status == "REGISTERED"
        )
    ).first()
    if existing_reg:
        raise HTTPException(status_code=400, detail="Sinh viên đã đăng ký workshop này rồi")

    current_regs_count = db.scalar(
        select(func.count(models.Registration.id)).where(
            models.Registration.workshop_id == reg.workshop_id,
            models.Registration.status == "REGISTERED"
        )
    )
    
    if current_regs_count >= workshop.maximum_participants:
        workshop.status = "FULL"
        db.commit()
        raise HTTPException(status_code=400, detail="Workshop đã đủ người")

    new_reg = models.Registration(student_id=reg.student_id, workshop_id=reg.workshop_id)
    db.add(new_reg)
    
    if current_regs_count + 1 >= workshop.maximum_participants:
        workshop.status = "FULL"
        
    db.commit()
    db.refresh(new_reg)
    return new_reg

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def cancel_registration(id: int, db: Session = Depends(get_db)):
    reg = db.scalars(select(models.Registration).where(models.Registration.id == id)).first()
    if not reg:
        raise HTTPException(status_code=404, detail="Không tìm thấy đăng ký")
    if reg.status == "CANCELLED":
        raise HTTPException(status_code=400, detail="Đăng ký đã bị hủy từ trước")
    
    reg.status = "CANCELLED"
    
    workshop = db.scalars(select(models.Workshop).where(models.Workshop.id == reg.workshop_id)).first()
    if workshop and workshop.status == "FULL":
        workshop.status = "OPEN"
        
    db.commit()
    return {"message": "Đã hủy đăng ký thành công"}
