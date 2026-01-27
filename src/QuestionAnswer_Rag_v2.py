import sys
import os
from operator import itemgetter
from typing import List, Optional, Dict, Any

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from utils.model_loader import ModelLoader
from exception.custom_exception import ProjectCustomException
from logger import GLOBAL_LOGGER as loger   
from utils.qdrant_vdb import QdrantVDB
from prompts.prompt_library import PromptType
from prompts.prompt_library import PROMPT_REGISTRY
import json

class ConversationalRAG:
    """
    LCEL-based Conversational RAG with lazy retriever initialization.
    """

    def __init__(self, user_name: str, collection_name: str, session_id: str = None,  search_type: str = "mmr", search_kwargs: Optional[Dict[str, Any]] = None):
        try:
            self.user_name = user_name
            self.session_id = session_id    
            self.collection_name = collection_name or f"{user_name}_collection"
            self.search_type = search_type
            self.search_kwargs = search_kwargs or {"k": 1}
            
            # Load LLM and prompts 
            modelload = ModelLoader()
            self.embeddings = modelload.load_embeddings()
            self.llm = modelload.load_llm()

            qdrant_ds = QdrantVDB()
            vector_store = qdrant_ds.get_vector_store(self.embeddings, collection_name=self.collection_name, embedding_size=None)
            self.retriever = vector_store.as_retriever(search_type=self.search_type, search_kwargs=self.search_kwargs)

            self.contextualize_prompt: ChatPromptTemplate = PROMPT_REGISTRY[PromptType.CONTEXTUALIZE_QUESTION.value]
            self.qa_prompt: ChatPromptTemplate = PROMPT_REGISTRY[PromptType.CONTEXT_QA.value]

            self.chain = None
            if self.retriever is not None:
                self._build_lcel_chain()

            loger.info("ConversationalRAG initialized", user_name=self.user_name, session_id=self.session_id)
        except Exception as e:
            loger.error("Failed to initialize ConversationalRAG", error=str(e))
            raise ProjectCustomException("Initialization error in ConversationalRAG", sys)

    def save_session(self, chat_history: List[BaseMessage]) -> None:
        """Save the chat history to a JSON file."""
        try:
            session_dir = "data/sessions"
            os.makedirs(session_dir, exist_ok=True)
            session_file = os.path.join(session_dir, f"{self.session_id}.json")
            with open(session_file, "w") as f:
                json.dump([msg.model_dump_json() for msg in chat_history], f, indent=4)
            loger.info("Session saved successfully", session_id=self.session_id)
        except Exception as e:
            loger.error("Failed to save session", error=str(e))

    def load_session(self) -> List[BaseMessage]:
        """Load the chat history from a JSON file."""
        try:
            session_file = os.path.join("data/sessions", f"{self.session_id}.json")
            if not os.path.exists(session_file):
                loger.warning("Session file not found", session_id=self.session_id)
                return []
            with open(session_file, "r") as f:
                chat_history = json.load(f)
            loger.info("Session loaded successfully", session_id=self.session_id)
            messages = []
            for msg in chat_history:
                if msg.get("type") == "human" or msg.get("role") == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg.get("type") == "ai" or msg.get("role") == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
            return messages
        except Exception as e:
            loger.error("Failed to load session", error=str(e))
            return []

    def invoke(self, user_input: str, chat_history: Optional[List[BaseMessage]] = None) -> str:
        """Invoke the LCEL pipeline."""
        try:
            if self.chain is None:
                raise ProjectCustomException(
                    "RAG chain not initialized. Call load_retriever_from_faiss() before invoke().", sys
                )
            chat_history = chat_history or self.load_session()
            payload = {"input": user_input, "chat_history": chat_history}
            answer = self.chain.invoke(payload)
            if not answer:
                loger.warning(
                    "No answer generated", user_input=user_input, session_id=self.session_id
                )
                return "no answer generated."
            loger.info(
                "Chain invoked successfully",
                session_id=self.session_id,
                user_input=user_input,
                answer_preview=str(answer)[:150],
            )
            chat_history.append(HumanMessage(content=user_input))
            chat_history.append(AIMessage(content=answer))
            self.save_session(chat_history)
            return answer
        except Exception as e:
            loger.error("Failed to invoke ConversationalRAG", error=str(e))
            raise ProjectCustomException("Invocation error in ConversationalRAG", sys)

    @staticmethod
    def _format_docs(docs) -> str:
        return "\n\n".join(getattr(d, "page_content", str(d)) for d in docs)

    def _build_lcel_chain(self):
        try:
            if self.retriever is None:
                raise ProjectCustomException("No retriever set before building chain", sys)

            # 1) Rewrite user question with chat history context
            question_rewriter = (
                {"input": itemgetter("input"), "chat_history": itemgetter("chat_history")}
                | self.contextualize_prompt
                | self.llm
                | StrOutputParser()
            )

            # 2) Retrieve docs for rewritten question
            retrieve_docs = question_rewriter | self.retriever | self._format_docs

            # 3) Answer using retrieved context + original input + chat history
            self.chain = (
                {
                    "context": retrieve_docs,
                    "input": itemgetter("input"),
                    "chat_history": itemgetter("chat_history"),
                }
                | self.qa_prompt
                | self.llm
                | StrOutputParser()
            )

            loger.info("LCEL graph built successfully", session_id=self.session_id)
        except Exception as e:
            loger.error("Failed to build LCEL chain", error=str(e), session_id=self.session_id)
            raise ProjectCustomException("Failed to build LCEL chain", sys)

if __name__ == "__main__":
    user_name = "admin"
    session_id = "admin_session_001"
    collection_name = "admin_collection"
    search_type = "similarity"  # "mmr"
    search_kwargs = {"k": 3}
    
    rag = ConversationalRAG(user_name=user_name, collection_name=collection_name, session_id=session_id, search_type=search_type, search_kwargs=search_kwargs)
    test_question = "How many years of experience Arindam has on Mainframe? Think and answer step by step."
    chat_history = rag.load_session()
    answer = rag.invoke(user_input=test_question, chat_history=chat_history)
    print("Answer:", answer)