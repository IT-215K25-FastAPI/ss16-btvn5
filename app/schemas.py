from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional

# ---- Student Schemas ----
class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    email: EmailStr

class StudentResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    email: EmailStr
    status: str

    class Config:
        from_attributes = True

# ---- Workshop Schemas ----
class WorkshopCreate(BaseModel):
    title: str
    description: Optional[str] = None
    maximum_participants: int
    start_time: datetime

class WorkshopResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    maximum_participants: int
    start_time: datetime
    status: str

    class Config:
        from_attributes = True

# ---- Registration Schemas ----
class RegistrationCreate(BaseModel):
    student_id: int
    workshop_id: int

class RegistrationResponse(BaseModel):
    id: int
    student_id: int
    workshop_id: int
    registered_at: datetime
    status: str

    class Config:
        from_attributes = True

# ---- Nested/Cross Schemas ----
class StudentWithWorkshopsResponse(StudentResponse):
    workshops: List[WorkshopResponse]

class WorkshopWithStudentsResponse(WorkshopResponse):
    students: List[StudentResponse]
