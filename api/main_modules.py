from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from logger import GLOBAL_LOGGER as logger
from exception.custom_exception import ProjectCustomException
# from src.QuestionAnswer_Rag_v3_s3History import ConversationalRAG
from src.QuestionAnswer_Rag_withHistory import ConversationalRAG

from src.data_ingestion import DataIngestion
from utils.S3_operations import S3Operations
from utils.config_loader import load_config
from typing import List, Optional, Dict, Any
from pathlib import Path


async def upload_files(files: List[UploadFile], user_name: str) -> Any:
    
    try:
        logger.info(f"Uploading files for user: {user_name}")
        if not user_name:
            raise ProjectCustomException("user_name is required as a form field.")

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
        raise ProjectCustomException(f"An error occurred: {str(e)}")

def initialize_vector_db(user_name):
    
    try:
        if not user_name:
            raise ProjectCustomException("user_name is required as a form field.")
        
        data_ingestion = DataIngestion()

        file_keys = data_ingestion.get_files(user_name=user_name, bucket_name=None, folder_name=None, prefix="")
        documents = data_ingestion.read_files(file_keys = file_keys, bucket_name=None)
        split_documents = data_ingestion.split_documents(documents=documents, chunk_size=None, chunk_overlap=None)
        data_ingestion.save_documents_to_vectorstore(documents=split_documents, user_name=user_name, collection_name=None, embedding_model=None, embedding_size=None)
        data_ingestion.move_files_within_s3(user_name=user_name, source_file_keys=file_keys, destination_folder=None, bucket_name=None)
        return {"message": f"{len(file_keys)} Files added to Vector database: {user_name}_collection"}

    except Exception as e:
        logger.error(f"An error occurred while initializing vector database for user {user_name}: {str(e)}")
        raise ProjectCustomException(f"An error occurred: {str(e)}")

def ask_question(
    user_name, 
    question,
    session_id=None) -> Any:
    
    try:
        logger.info(f"Received question: {question}")
        collection_name = f"{user_name}_collection"
        rag = ConversationalRAG(user_name=user_name, collection_name=collection_name, session_id=session_id, search_type="similarity", search_kwargs={"k": 3})
        answer = rag.invoke(user_input=f"{question}", chat_history=[])
        return {"answer": answer}
    except Exception as e:
        logger.error(f"An error occurred while answering question for user {user_name}: {str(e)}")
        raise ProjectCustomException(f"An error occurred: {str(e)}")
