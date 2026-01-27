import os
import json

from fastapi import logger
from logger import GLOBAL_LOGGER as loger
from prompts.prompt_library import PromptType, PROMPT_REGISTRY
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from utils.config_loader import load_config
from utils.S3_operations import S3Operations
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from typing import List
from operator import itemgetter

class ChatHistory:
    def __init__(self, session_id: str, user_name: str, LLM=None):
        self.session_id = session_id
        self.user_name = user_name
        self.LLM = LLM
        self.file_name_generator_prompt: ChatPromptTemplate = PROMPT_REGISTRY[PromptType.FILE_NAME_GENERATOR.value]
        config = load_config()
        aws_config = config.get('AWS-S3', {})
        bucket_name = aws_config.get('bucket_name')
        history_folder_name = aws_config.get('history_folder_name')
        self.session_dir = f"{history_folder_name}/{self.user_name}/"
        self.S3 = S3Operations()

    def save_history(self, chat_history: List[BaseMessage]) -> None:
        """Save the chat history to a JSON file."""
        try:
            # session_dir = os.path.join("data", f"sessions_{self.user_name}")
            # os.makedirs(session_dir, exist_ok=True)


            # if chat_history is None:
            session_file = self._get_file_path(chat_history)
            # else:
            #     session_file = os.path.join(session_dir, f"{self.session_id}.json")
            
            serialized_history = [msg.model_dump_json() for msg in chat_history]
            self.S3.upload_json(self.S3.bucket_name, session_file, serialized_history)
            loger.info("Session saved successfully", session_dir=self.session_dir, session_file=session_file)

            # with open(session_file, "w") as f:
            #     json.dump([msg.model_dump_json() for msg in chat_history], f)
        except Exception as e:
            loger.error("Failed to save session", error=str(e), session_id=self.session_id, user_name=self.user_name)

    def load_history(self) -> List[BaseMessage]:
        """Load the chat history from a JSON file."""
        try:
            session_file = os.path.join(self.session_dir, f"{self.session_id}.json")
            if not os.path.exists(session_file):
                return []
            with open(session_file, "r") as f:
                messages_data = json.load(f)
            chat_history = []
            for msg_data in messages_data:
                if msg_data["type"] == "human":
                    chat_history.append(HumanMessage(**msg_data))
                elif msg_data["type"] == "ai":
                    chat_history.append(AIMessage(**msg_data))
            return chat_history
        except Exception as e:
            loger.error("Failed to load session", error=str(e), session_id=self.session_id, user_name=self.user_name)
            return []
        
    def _get_file_path(self, chat_history: List[BaseMessage]) -> str:
        """Generate a file path for the session file using the LLM."""
        file_name_generator = (
            {"input": itemgetter("input"), "chat_history": itemgetter("chat_history")}
            | self.file_name_generator_prompt
            | self.LLM
            | StrOutputParser()
        )
        file_name = file_name_generator.invoke(
            {"input": "Generate a concise filename for the chat session.", "chat_history": chat_history}
        ).strip().replace(" ", "_")[:50] + ".json"
        
        logger.info("Generated session Smart file name: ", file_name=file_name)
        return file_name