from fastapi import FastAPI, UploadFile, File, Form
import os
import tempfile

from app.db import SessionLocal
from app.models import Student, Resume, ResumeVersion
from app.storage import upload_resume_to_storage
from app.parser import parse_resume
from app.clients import get_embedding, add_to_vector_db

app = FastAPI(title="Resume Ingestion Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload_resume(
    candidate_id: str = Form(...),
    file: UploadFile = File(...)
):
    db = SessionLocal()
    try:
        # 1️⃣ Ensure student exists
        student = db.query(Student).filter_by(candidate_id=candidate_id).first()
        if not student:
            student = Student(candidate_id=candidate_id)
            db.add(student)
            db.commit()
            db.refresh(student)

        # 2️⃣ Ensure resume entity exists
        resume = db.query(Resume).filter_by(student_id=student.id).first()
        if not resume:
            resume = Resume(student_id=student.id)
            db.add(resume)
            db.commit()
            db.refresh(resume)

        # 3️⃣ Compute next resume version
        last_version = (
            db.query(ResumeVersion)
            .filter_by(resume_id=resume.id)
            .order_by(ResumeVersion.version.desc())
            .first()
        )
        version = 1 if not last_version else last_version.version + 1

        # 4️⃣ Save uploaded file to temp location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file.file.read())
            temp_path = tmp.name

        # 5️⃣ Upload PDF to MinIO
        file_path = upload_resume_to_storage(
            temp_path=temp_path,
            candidate_id=candidate_id,
            version=version
        )

        # 6️⃣ Mark old versions inactive
        db.query(ResumeVersion).filter_by(resume_id=resume.id).update(
            {"is_active": False}
        )

        # 7️⃣ Insert new resume version
        rv = ResumeVersion(
            resume_id=resume.id,
            version=version,
            file_path=file_path,
            is_active=True
        )
        db.add(rv)
        db.commit()

        # 8️⃣ Parse resume text
        text = parse_resume(temp_path)

        # 9️⃣ Generate embedding
        vector = get_embedding(text)

        # 🔟 Add vector to FAISS
        add_to_vector_db(
            vector=vector,
            metadata={
                "candidate_id": candidate_id,
                "resume_version": version,
                "active": True,
                "file_name": f"{candidate_id}-v{version}.pdf"
            }
        )

        return {
            "status": "uploaded",
            "candidate_id": candidate_id,
            "version": version
        }

    finally:
        db.close()
        if "temp_path" in locals() and os.path.exists(temp_path):
            os.remove(temp_path)
