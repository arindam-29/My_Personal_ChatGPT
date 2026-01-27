from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from enum import Enum

# Prompt for contextual question rewriting
contextualize_question_prompt = ChatPromptTemplate.from_messages([
    ("system", (
        "Given a conversation history and the most recent user query, rewrite the query as a standalone question "
        "that makes sense without relying on the previous context. Do not provide an answer—only reformulate the "
        "question if necessary; otherwise, return it unchanged."
    )),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

# Prompt for answering based on context
context_qa_prompt = ChatPromptTemplate.from_messages([
    ("system", (
        "You are an assistant designed to answer questions using the provided context. Rely only on the retrieved "
        "information to form your response. If the answer is not found in the context, respond with 'I don't know.' "
        "Keep your answer concise and no longer than three sentences.\n\n{context}"
    )),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

file_name_generator_prompt = ChatPromptTemplate.from_messages([
    ("system", (
        "You are an AI assistant that generates concise and relevant file names based on the {chat_history} provided. "
        "Create a file name that accurately reflects the main topic or purpose of the chat. "
        "Avoid using special characters and ensure the name is suitable for use as a file name."
    )),
    MessagesPlaceholder("chat_history"),
])

# Central dictionary to register prompts
PROMPT_REGISTRY = {
    "contextualize_question": contextualize_question_prompt,
    "context_qa": context_qa_prompt,
    "file_name_generator": file_name_generator_prompt,
}

class PromptType(str, Enum):
    CONTEXTUALIZE_QUESTION = "contextualize_question"
    CONTEXT_QA = "context_qa"
    FILE_NAME_GENERATOR = "file_name_generator"