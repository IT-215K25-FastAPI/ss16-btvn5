from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    status = Column(String(50), nullable=False, default="ACTIVE")  # ACTIVE / INACTIVE

    registrations = relationship("Registration", back_populates="student")
    workshops = relationship("Workshop", secondary="registrations", back_populates="students")

class Workshop(Base):
    __tablename__ = "workshops"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    maximum_participants = Column(Integer, nullable=False)
    start_time = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False, default="OPEN")  # OPEN / CLOSED / FULL / CANCELLED

    registrations = relationship("Registration", back_populates="workshop")
    students = relationship("Student", secondary="registrations", back_populates="workshops")

class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    workshop_id = Column(Integer, ForeignKey("workshops.id"))
    registered_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), nullable=False, default="REGISTERED")  # REGISTERED / CANCELLED

    student = relationship("Student", back_populates="registrations")
    workshop = relationship("Workshop", back_populates="registrations")
