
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


def apply_api_settings():

    st.title("API Keys")
    st.markdown("Manage your API keys for different providers.")
    # Placeholder for API keys management
    st.info("API keys management functionality will be implemented here.")
    st.text_input("AWS_ACCESS_KEY_ID", type="password")
    st.text_input("AWS_SECRET_ACCESS_KEY", type="password")
    st.text_input("GOOGLE_API_KEY", type="password")
    st.text_input("OPENAI_API_KEY", type="password")
    st.text_input("GROQ_API_KEY", type="password")

    if st.button("Save API Keys"):
        st.success("API keys saved successfully!")
        # Placeholder for saving API keys logic
        st.write("Saving API keys...")
        config = load_config()
        config['api_keys'] = {
            "AWS_ACCESS_KEY_ID": st.session_state.get("AWS_ACCESS_KEY_ID", ""),
            "AWS_SECRET_ACCESS_KEY": st.session_state.get("AWS_SECRET_ACCESS_KEY", ""),
            "GOOGLE_API_KEY": st.session_state.get("GOOGLE_API_KEY", ""),
            "OPENAI_API_KEY": st.session_state.get("OPENAI_API_KEY", ""),
            "GROQ_API_KEY": st.session_state.get("GROQ_API_KEY", "")
        }
        save_config(config)
        st.success("API keys saved to configuration file successfully!")
        