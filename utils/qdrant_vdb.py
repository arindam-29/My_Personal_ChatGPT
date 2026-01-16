from utils.config_loader import load_config
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from utils.API_key_loader import APIKeyLoader
from utils.model_loader import ModelLoader
from exception.custom_exception import ProjectCustomException
from logger import GLOBAL_LOGGER as logger

class QdrantVDB:
    def __init__(self):
        api_key_mgr = APIKeyLoader(['QDRANT_API_KEY', 'QDRANT_URL'])
        self.url = api_key_mgr.get("QDRANT_URL")
        self.api_key = api_key_mgr.get("QDRANT_API_KEY")
        if not self.api_key or not self.url:
            raise ValueError("Qdrant API key and URL must be provided in the env file.")
        
    def _initialize_client(self, collection_name):   
        client = QdrantClient(
            url=self.url,
            prefer_grpc=True,
            api_key=self.api_key,
        )
        
        all_colls = client.get_collections().collections
        all_colls_names = [col.name for col in all_colls]

        if collection_name not in all_colls_names:
            size = load_config().get("providers").get("embedding_dimension")
            
            client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=size, distance=Distance.COSINE)
            )
            logger.info("Created new Qdrant collection", collection_name=collection_name)
        
        return client
    
    def get_vector_store(self, embedding, collection_name):
        client = self._initialize_client(collection_name)
        
        vector_store = QdrantVectorStore(
            client=client,
            embedding=embedding,
            collection_name=collection_name,
        )
        return vector_store

    def add_vector_store(self, embedding, collection_name, documents):
        vector_store = self.get_vector_store(embedding, collection_name)
        vector_store.add_documents(documents)
        logger.info("Added documents to Qdrant collection", collection_name=collection_name, num_documents=len(documents))
        return vector_store
    
if __name__ == "__main__":
    loader = ModelLoader()
    embeddings = loader.load_embeddings()
    print(f"Embedding Model Loaded: {embeddings}")
 
    from langchain_core.documents import Document
 
    document_1 = Document(
        page_content="I had chocolate chip pancakes and scrambled eggs for breakfast this morning.",
        metadata={"source": "tweet"},
    )
 
    document_2 = Document(
        page_content="The weather today is sunny with a high of 75 degrees.",
        metadata={"source": "blog"},
    )

    # document_3 = Document(
    #     page_content="The weather today is sunny with a high of 75 degrees.",
    #     metadata={"source": "blog"},
    # )

    # document_4 = Document(
    #     page_content="Artificial Intelligence is transforming the world in unprecedented ways.",
    #     metadata={"source": "article"},
    # )


    qdrant_vdb = QdrantVDB()
    qdrant_vdb.add_vector_store(embedding=embeddings,
        collection_name="test_collection",
        documents=[document_1])
    print("Vector store created successfully.")
    
    qdrant_vdb.add_vector_store(embedding=embeddings,
        collection_name="test_collection",
        documents=[document_2])
    print("Document added successfully.")
    
    # qdrant_vdb.add_vector_store(embedding=embeddings,
    #     collection_name="test_collection",
    #     documents=[document_3])
    # print("Document added successfully.")

    # qdrant_vdb.add_vector_store(embedding=embeddings,
    #     collection_name="test_collection",
    #     documents=[document_4])
    # print("Document added successfully.")


    qdrant_vdb.get_vector_store(embedding=embeddings,
        collection_name="test_collection")
    print("Vector store retrieved successfully.")