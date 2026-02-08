from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    candidate_id = Column(String, unique=True, index=True)

    resumes = relationship("Resume", back_populates="student")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"))

    student = relationship("Student", back_populates="resumes")
    versions = relationship("ResumeVersion", back_populates="resume")


class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id = Column(Integer, primary_key=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    version = Column(Integer)
    file_path = Column(String)
    is_active = Column(Boolean, default=True)

    resume = relationship("Resume", back_populates="versions")
