
import yaml
import streamlit as st
from logger import GLOBAL_LOGGER as logger
from exception.custom_exception import ProjectCustomException

def load_config():
    with open("./configs/config_st.yaml", "r") as file:
        return yaml.safe_load(file)

# Function to save configuration to config_st.yaml
def save_config(config):
    with open("./configs/config_st.yaml", "w") as file:
        yaml.safe_dump(config, file)


def apply_tab_settings():

    google_embedding_model = "gemini-embedding-001"
    openai_embedding_model = "text-embedding-3-small"
    google_llm_model = "gemini-2.0-flash-lite"
    groq_llm_model = "groq-llm-8k-v1"
    openai_llm_model = "gpt-4"
    aws_bucket = "personal-chatgpt-s3-bucket"

    # Load existing configuration
    config = load_config()
    if config is None:
        raise ProjectCustomException("Configuration file not found. Please ensure config_st.yaml exists.")

    # Setup tab
    st.title("Setup your configuration")
    st.markdown("Configure your API keys and other parameters.")

    # AWS Details
    st.subheader("AWS Details")
    aws_bucket = st.text_input("Enter AWS S3 Bucket Name", value=config.get("AWS-S3", {}).get("bucket_name", "personal-chatgpt-s3-bucket"))

    st.subheader("Model Selection")
    # Embedding and LLM selection options
    st.markdown("Select the models you want to use for embeddings and LLM.")
    
    embedding_model = st.selectbox(
        "Embedding Model: ", 
        options=["google", "openai"])
    
    if embedding_model == "google":
        selected_embedding_model = "google"
        google_embedding_model = st.text_input("Google Embedding Model", value=config.get("embedding_model", {}).get("google", {}).get("model_name", "gemini-embedding-001"))
    elif embedding_model == "openai":
        selected_embedding_model = "openai"
        openai_embedding_model = st.text_input("OpenAI Embedding Model", value=config.get("embedding_model", {}).get("openai", {}).get("model_name", "text-embedding-3-small"))


    llm_model = st.selectbox(
        "LLM Model: ", 
        options=["google", "groq", "openai"])
    
    if llm_model == "google":
        google_llm_model = st.text_input("Google LLM Model", value=config.get("llm", {}).get("google", {}).get("model_name", "gemini-2.0-flash-lite"))
    elif llm_model == "groq":
        groq_llm_model = st.text_input("Groq LLM Model", value=config.get("llm", {}).get("groq", {}).get("model_name", "groq-llm-8k-v1"))
    elif llm_model == "openai":
        openai_llm_model = st.text_input("OpenAI LLM Model", value=config.get("llm", {}).get("openai", {}).get("model_name", "gpt-4"))

    # Dynamically set the embedding and LLM model based on the selection
    if embedding_model == "google":
        selected_embedding_model = "google"
    elif embedding_model == "openai":
        selected_embedding_model = "openai"

    if llm_model == "google":
        selected_llm_model = "google"
    elif llm_model == "groq":
        selected_llm_model = "groq"
    elif llm_model == "openai":
        selected_llm_model = "openai"

    # API Keys
    st.subheader("API Keys")
    # google_key = st.text_input("Google API Key", value=config.get("api_keys", {}).get("google", ""), type="password")
    # openai_key = st.text_input("OpenAI API Key", value=config.get("api_keys", {}).get("openai", ""), type="password")

    # Parameters
    st.subheader("Parameters")
    # k_param = st.number_input("K Parameter", value=config.get("parameters", {}).get("k_param", 5), min_value=1)
    # doc_split = st.number_input("Document Split Size", value=config.get("parameters", {}).get("doc_split", 1000), min_value=100)

    if st.button("Save Settings"):
        # Update configuration dictionary
        config["ENV"] = "local"
        
        config["AWS-S3"] = {
            "bucket_name": aws_bucket,
            "postindex_folder_name": "post-index",
            "preindex_folder_name": "pre-index"
        }

        config["embedding_model"] = {
            "google": {
                "model_name": google_embedding_model
            },
            "openai": {
                "model_name": openai_embedding_model
            }
        }

        config["llm"] = {
            "google": {
                "max_output_tokens": 2048,
                "model_name": google_llm_model,
                "temperature": 0.2
            },
            "groq": {
                "max_output_tokens": 2048,
                "model_name": groq_llm_model,
                "temperature": 0.2
            },
            "openai": {
                "max_output_tokens": 2048,
                "model_name": openai_llm_model,
                "temperature": 0.2
            }
        }
        config["providers"] = {
            "embedding": selected_embedding_model,
            "llm": selected_llm_model,
            "embedding_dimension": 1536
        }
        config["text_splitter"] = {
            "chunk_overlap": 200,
            "chunk_size": 1000
        }

        # Save updated configuration to config.yaml
        save_config(config)
        st.success("Settings saved successfully!")