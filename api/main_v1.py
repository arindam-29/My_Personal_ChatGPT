from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from logger import GLOBAL_LOGGER as logger
from src.QuestionAnswer_Rag_v3_s3History import ConversationalRAG
from src.data_ingestion import DataIngestion
from utils.S3_operations import S3Operations
from utils.config_loader import load_config
from typing import List, Optional, Dict, Any
from pathlib import Path

app = FastAPI(title="My Personal ChatGPT API", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health_check() -> Dict[str, str]:
    logger.info("Health check endpoint called")
    return {"status": "ok", "message": "Health check successful"}


@app.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...), 
    user_name: str = Form(...)) -> Any:
    
    try:
        logger.info(f"Uploading files for user: {user_name}")
        if not user_name:
            raise HTTPException(status_code=400, detail="user_name is required as a form field.")

        s3_ops = S3Operations()
        config = load_config().get('AWS-S3', {})
        bucket_name = config.get('bucket_name')
        preindex_folder_name = config.get('preindex_folder_name')
        object_prefix = f"{preindex_folder_name}/{user_name}/"

        # Iterate over each file and upload to S3
        for file in files:
            temp_file_path = f"/tmp/{file.filename}"
            with open(temp_file_path, "wb") as temp_file:
                temp_file.write(await file.read())
            object_name = f"{object_prefix}{file.filename}"
            s3_ops.save_file(file_path=temp_file_path, bucket_name=bucket_name, object_name=object_name)
            logger.info(f"Uploaded file {file.filename} to S3 at {object_name}")
        logger.info(f"All files uploaded successfully for user: {user_name}")
        return {"message": f"{len(files)} Files Uploaded successfully to S3 (bucket: {bucket_name}/{preindex_folder_name})"}

    except Exception as e:
        logger.error(f"An error occurred while uploading files for user {user_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@app.post("/initialize_vector_db")
async def initialize_vector_db(user_name: str = Form(...)):
    
    try:
        if not user_name:
            raise HTTPException(status_code=400, detail="user_name is required as a form field.")
        
        data_ingestion = DataIngestion()

        file_keys = data_ingestion.get_files(user_name=user_name, bucket_name=None, folder_name=None, prefix="")
        documents = data_ingestion.read_files(file_keys = file_keys, bucket_name=None)
        split_documents = data_ingestion.split_documents(documents=documents, chunk_size=None, chunk_overlap=None)
        data_ingestion.save_documents_to_vectorstore(documents=split_documents, user_name=user_name, collection_name=None, embedding_model=None, embedding_size=None)
        data_ingestion.move_files_within_s3(user_name=user_name, source_file_keys=file_keys, destination_folder=None, bucket_name=None)
        return {"message": f"{len(file_keys)} Files added to Vector database: {user_name}_collection"}

    except Exception as e:
        logger.error(f"An error occurred while initializing vector database for user {user_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@app.post("/ask_question")
async def ask_question(
    user_name: str = Form(...), 
    question: str = Form(...),
    session_id: str = Form(None)) -> Any:
    
    try:
        logger.info(f"Received question: {question}")
        collection_name = f"{user_name}_collection"
        rag = ConversationalRAG(user_name=user_name, collection_name=collection_name, session_id=session_id, search_type="similarity", search_kwargs={"k": 3})
        answer = rag.invoke(user_input=f"{question}", chat_history=[])
        return {"answer": answer}
    except Exception as e:
        logger.error(f"An error occurred while answering question for user {user_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

# uvicorn api.main:app --host 0.0.0.0 --port 8080 --reload