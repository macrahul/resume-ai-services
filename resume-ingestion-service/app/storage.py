import boto3
import os

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY", "minioadmin")
)

BUCKET = "resumes"


def upload_resume_to_storage(file_path, candidate_id, version):
    key = f"candidate_{candidate_id}/v{version}.pdf"
    s3.upload_file(file_path, BUCKET, key)
    return f"{BUCKET}/{key}"
