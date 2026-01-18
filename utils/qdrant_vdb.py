from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from utils.API_key_loader import APIKeyLoader
from utils.model_loader import ModelLoader
from exception.custom_exception import ProjectCustomException
from logger import GLOBAL_LOGGER as logger
from langchain_core.documents import Document
from typing import List

class QdrantVDB:
    def __init__(self):
        api_key_mgr = APIKeyLoader(['QDRANT_API_KEY', 'QDRANT_URL'])
        self.url = api_key_mgr.get("QDRANT_URL")
        self.api_key = api_key_mgr.get("QDRANT_API_KEY")
        if not self.api_key or not self.url:
            raise ValueError("Qdrant API key and URL must be provided in the env file.")
        
    def _initialize_client(self, collection_name: str, embedding_size: int = None) -> QdrantClient:   
        client = QdrantClient(
            url=self.url,
            prefer_grpc=True,
            api_key=self.api_key,
        )
        
        all_colls = client.get_collections().collections
        all_colls_names = [col.name for col in all_colls]

        if collection_name not in all_colls_names:
            
            client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=embedding_size, distance=Distance.COSINE)
            )
            logger.info("Created new Qdrant collection", collection_name=collection_name)
        
        return client
    
    def get_vector_store(self, embedding_model, collection_name: str, embedding_size: int) -> QdrantVectorStore:
        """
        Get a Qdrant vector store.
        embedding_model: The embedding model to use for the vector store
        collection_name: The name of the Qdrant collection
        embedding_size: The size of the embeddings
        Returns:
            QdrantVectorStore instance
        """
        client = self._initialize_client(collection_name, embedding_size)
        
        vector_store = QdrantVectorStore(
            client=client,
            embedding=embedding_model,
            collection_name=collection_name,
        )
        return vector_store

    def add_vector_store(self, embedding_model, collection_name: str, documents: List[Document], embedding_size: int) -> QdrantVectorStore:
        """
        Add documents to a Qdrant vector store.
        embedding_model: The embedding model to use for the vector store
        collection_name: The name of the Qdrant collection (A new collection will be created if it doesn't exist)
        documents: List of Document instances to add to the vector store
        embedding_size: The size of the embeddings
        Returns:
            QdrantVectorStore instance
        """
        vector_store = self.get_vector_store(embedding_model, collection_name, embedding_size=embedding_size)
        vector_store.add_documents(documents)
        logger.info("Added documents to Qdrant collection", collection_name=collection_name, num_documents=len(documents))
        return vector_store
    
    def delete_vector_store(self, collection_name: str):
        """
        Delete a Qdrant vector store collection.
        collection_name: The name of the Qdrant collection to delete
        """
        client = self._initialize_client(collection_name, embedding_size=None)
        client.delete_collection(collection_name)
        logger.info("Deleted Qdrant collection", collection_name=collection_name)


if __name__ == "__main__":
    
    from utils.config_loader import load_config
    loader = ModelLoader()
    qdrant_vdb = QdrantVDB()

    embedding_model = loader.load_embeddings()
    collection_name = "test_collection"
    
    document_1 = Document(page_content="I had chocolate chip pancakes and scrambled eggs for breakfast this morning.", metadata={"source": "tweet"},)
    document_2 = Document(page_content="The weather today is sunny with a high of 75 degrees.", metadata={"source": "blog"},)
    documents = [document_1, document_2]

    embedding_dimension = load_config().get("providers").get("embedding_dimension")
    vectorstore = qdrant_vdb.get_vector_store(embedding_model=embedding_model,
        collection_name=collection_name,
        embedding_size=embedding_dimension)
    print("Vector store retrieved successfully.")

    qdrant_vdb.add_vector_store(embedding_model=embedding_model, collection_name=collection_name, documents=documents, embedding_size=embedding_dimension)
    print("Documents added successfully.")