from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from utils.S3_operations import S3SaveRead
from typing import List, Optional


app = FastAPI(title="My Personal ChatGPT API", version="1.0.0")
@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...), 
    user_name: Optional[str] = Form(...)
):
    try:
        # Initialize S3 operations
        s3_ops = S3SaveRead()
        bucket_name = "personal-chatgpt-s3-bucket"

        # Iterate over each file and upload to S3
        for file in files:
            temp_file_path = f"/tmp/{file.filename}"
            with open(temp_file_path, "wb") as temp_file:
                temp_file.write(await file.read())

            s3_ops.S3_save(temp_file_path, bucket_name, f"{user_name}/{file.filename}")

        return {"message": f"{len(files)} files uploaded successfully to S3 under {user_name}"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
