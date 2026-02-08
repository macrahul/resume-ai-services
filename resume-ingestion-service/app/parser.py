from pypdf import PdfReader
import docx2txt
import os


def parse_resume(file_path: str) -> str:
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if file_path.endswith(".docx"):
        return docx2txt.process(file_path)

    raise ValueError("Unsupported file type")
