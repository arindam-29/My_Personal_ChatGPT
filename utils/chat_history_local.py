import os
import json
from logger import GLOBAL_LOGGER as logger
from prompts.prompt_library import PromptType, PROMPT_REGISTRY
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from utils.config_loader import load_config
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from typing import List
from operator import itemgetter

class ChatHistory:
    def __init__(self, user_name: str): 
        self.user_name = user_name

        self.file_name_generator_prompt: ChatPromptTemplate = PROMPT_REGISTRY[PromptType.FILE_NAME_GENERATOR.value]

        config = load_config()
        aws_config = config.get('AWS-S3', {})
        self.bucket_name = aws_config.get('bucket_name')
        hfn = aws_config.get('history_folder_name')
        self.history_folder_name = f"{hfn}/{self.user_name}/"

        #### Local Storage Setup:
        self.local_folder_name = f"data/{self.bucket_name}/{self.history_folder_name}"
        os.makedirs(self.local_folder_name, exist_ok=True)


    def save_history(self, chat_history: List[BaseMessage], session_id: str = None, LLM=None) -> None:
        """Save the chat history to a JSON file."""
        try:
            if chat_history:
                chat_history_messages = [{"type": "human" if isinstance(msg, HumanMessage) else "ai", "content": msg.content} for msg in chat_history]
            else:
                logger.info("No chat history to save", session_id=session_id)
                return

            if not session_id:
                session_id = self._get_file_name(chat_history_messages, LLM=LLM)
            
            # Save to local
            object_name = os.path.join(self.local_folder_name, f"{session_id}.json")

            with open(object_name, "w") as f:
                json.dump(chat_history_messages, f, indent=4)
            logger.info("Session saved successfully", session_id=session_id)
        except Exception as e:
            logger.error("Failed to save session", error=str(e))

    def load_history(self, session_id: str) -> List[BaseMessage]:
        """Load the chat history from a JSON file."""
        try:
            object_name = os.path.join(self.local_folder_name, f"{session_id}.json")

            if not os.path.exists(self.local_folder_name):
                logger.warning("Session folder not found", session_id=session_id)
                return []
            with open(object_name, "r") as f:
                chat_history = json.load(f)
            logger.info("Session loaded successfully", session_id=session_id)
            messages = []
            for msg in chat_history:
                if msg.get("type") == "human" or msg.get("role") == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg.get("type") == "ai" or msg.get("role") == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
            return messages
        except Exception as e:
            logger.error("Failed to load session", error=str(e))
            return []

    def list_sessions(self) -> List[str]:
        """List all session files for the user."""
        try:
            session_files = [f for f in os.listdir(self.local_folder_name) if f.endswith(".json")]
            logger.info(f"Found {len(session_files)} session(s) for user {self.user_name}")
            return session_files
        except Exception as e:
            logger.error("Failed to list sessions", error=str(e))
            return []
        
    def _get_file_name(self, chat_history_messages: List[dict], LLM=None) -> str:
        """Generate a file path for the session file using the LLM."""
        file_name_chain = (
            {"chat_history": itemgetter("chat_history")}
            | self.file_name_generator_prompt
            | LLM 
            | StrOutputParser()
        )
        payload = {"chat_history": chat_history_messages}
        file_name = file_name_chain.invoke(payload).strip().replace(" ", "_")[:50]

        logger.info("Generated session Smart file name: %s.json", file_name)
        return file_name
    
if __name__ == "__main__":
    # Example usage
    from utils.model_loader import ModelLoader
    modelload = ModelLoader()
    LLM = modelload.load_llm()

    # user_name = "test_user"
    # session_id = None 
    # ch = ChatHistory(user_name=user_name)
    # # history = [HumanMessage(content="What is the capital of India?", additional_kwargs={}, response_metadata={})]
    # history = [HumanMessage(content="When is Luna's ongoing flight date?", additional_kwargs={}, response_metadata={}), AIMessage(content="Luna's ongoing flight date is Monday, July 6. Her flight arrives in Mumbai at 08:05 hrs.", additional_kwargs={}, response_metadata={}, tool_calls=[], invalid_tool_calls=[])]
    # ch.save_history(chat_history=history, session_id=session_id, LLM=LLM)

    user_name = "test_user"
    session_id = "rudy_query"
    ch = ChatHistory(user_name=user_name)
    loaded_history = ch.load_history(session_id=session_id)
    print("Loaded History: ", loaded_history)

    # user_name = "admin"
    # ch = ChatHistory(user_name=user_name)
    # sessions = ch.list_sessions()
    # print("Sessions: ", sessions)



