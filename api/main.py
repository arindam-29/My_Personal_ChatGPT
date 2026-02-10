from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from logger import GLOBAL_LOGGER as logger
from api import main_modules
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
    
    response = await main_modules.upload_files(files, user_name)
    return response

@app.post("/initialize_vector_db")
async def initialize_vector_db(user_name: str = Form(...)):
    
    response = main_modules.initialize_vector_db(user_name)
    return response

@app.post("/ask_question")
async def ask_question(
    user_name: str = Form(...), 
    question: str = Form(...),
    session_id: str = Form(None)) -> Any:
    
    response = main_modules.ask_question(user_name, question, session_id)
    return response

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

# uvicorn api.main:app --host 0.0.0.0 --port 8080 --reload