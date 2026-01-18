from pathlib import Path
from typing import Optional, Iterable, List, Any, Dict
from logger import GLOBAL_LOGGER as logger
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.model_loader import ModelLoader
from utils.config_loader import load_config
from utils.S3_operations import S3Operations
from utils.qdrant_vdb import QdrantVDB
from utils.file_content_reader import FileContentReader

SUPPORTED_FILE_TYPES = [".txt", ".pdf", ".docx", ".md", ".pptx"]

class DataIngestion:
    def __init__(self):
        self.S3 = S3Operations()
        
        models = ModelLoader()
        self.embedding_model = models.load_embeddings()

        self.vectorstore = QdrantVDB()
        
        config = load_config()
        aws_config = config.get('AWS-S3', {})
        self.bucket_name = aws_config.get('bucket_name')
        self.preindex_folder_name = aws_config.get('preindex_folder_name')
        self.postindex_folder_name = aws_config.get('postindex_folder_name')
        
        text_splitter_config = config.get('text_splitter', {})
        self.chunk_size=text_splitter_config.get("chunk_size", 1000)
        self.chunk_overlap=text_splitter_config.get("chunk_overlap", 200)

        collection_name_config = config.get('collection', {})
        self.collection_name = collection_name_config.get("name")

        provider_config = config.get('providers', {})
        self.embedding_dimension = provider_config.get("embedding_dimension")
        
    def get_files(self, user_name: str,bucket_name: str = None, folder_name: str = None, prefix: str = "") -> List[str]:
        if folder_name is None:
            folder_name = self.preindex_folder_name   

        if bucket_name is None:
            bucket_name = self.bucket_name
        
        object_prefix = f"{folder_name}/{user_name}/{prefix}"

        file_keys = self.S3.list_files(bucket_name, prefix=object_prefix)
        return file_keys

    def read_files(self, file_keys: List[str], bucket_name: str = None) -> List[Document]:
        documents = []
        for file in file_keys:
            file_extension = Path(file).suffix.lower()
            
            if file_extension not in SUPPORTED_FILE_TYPES:
                logger.warning("Unsupported file type, skipping file", file=file)
                continue
            
            # Download the file locally
            download_path = f"/tmp/{Path(file).name}"
            self.S3.download_file(bucket_name=bucket_name or self.bucket_name, object_name=file, download_path=download_path)
            
            content = FileContentReader.get_content(download_path, file, file_extension)
            documents.append(Document(page_content=content, metadata={"source": file}))
        
        return documents
    
    def split_documents(self, documents: List[Document], chunk_size: int = None, chunk_overlap: int = None) -> List[Document]:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size or self.chunk_size,
            chunk_overlap=chunk_overlap or self.chunk_overlap
        )
        
        split_docs = []
        for doc in documents:
            splits = text_splitter.split_text(doc.page_content)
            for i, split in enumerate(splits):
                split_docs.append(Document(page_content=split, metadata={**doc.metadata, "chunk_index": i}))
        
        return split_docs

    def save_documents_to_vectorstore(self, documents: List[Document], user_name: str, collection_name: str = None, embedding_model: str = None, embedding_size: int = None):
        collection_name = collection_name or f"{user_name}_collection"
        self.vectorstore.add_vector_store(embedding_model=embedding_model or self.embedding_model,
                                          collection_name=collection_name,
                                          documents=documents,
                                          embedding_size=embedding_size or self.embedding_dimension)

    def move_files_within_s3(self, user_name: str, source_file_keys: List[str], destination_folder: str = None, bucket_name: str = None):
        if not source_file_keys:
            logger.warning("No source files provided to move within S3")
            return
        if destination_folder == None:
            destination_folder = self.postindex_folder_name

        for source_file_key in source_file_keys:
            destination_file_key = f"{destination_folder}/{user_name}/{Path(source_file_key).name}"
            self.S3.move_file(bucket_name or self.bucket_name, source_file_key, destination_file_key)
            logger.info(f"Moved {source_file_key} to {destination_file_key} in S3")

    ### Testing to save split local #############################################################
    def save_documents_to_local(self, split_documents: List[Document], user_name: str):
        file_name = f"./data/{user_name}/split_document.txt"
        Path(file_name).parent.mkdir(parents=True, exist_ok=True)

        with open(file_name, "w") as f:
            for doc in split_documents:
                f.write(f"{doc}\n")
        logger.info(f"Saved split document locally: {file_name}")
    #############################################################################################


if __name__ == "__main__":
    data_ingestion = DataIngestion()
    user = "string"
    file_keys = data_ingestion.get_files(user_name=user, bucket_name=None, folder_name=None, prefix="")
    documents = data_ingestion.read_files(file_keys = file_keys, bucket_name=None)
    split_documents = data_ingestion.split_documents(documents=documents, chunk_size=None, chunk_overlap=None)
    data_ingestion.save_documents_to_vectorstore(documents=split_documents, user_name=user, collection_name=None, embedding_model=None, embedding_size=None)
    data_ingestion.move_files_within_s3(user_name=user, source_file_keys=file_keys, destination_folder=None, bucket_name=None)

    data_ingestion.save_documents_to_local(split_documents=split_documents, user_name=user)