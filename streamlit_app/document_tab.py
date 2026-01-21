import streamlit as st
import requests
import json
from logger import GLOBAL_LOGGER as logger
from exception.custom_exception import ProjectCustomException
from utils.config_loader import load_config

def apply_document_tab_settings(API_URL, user_name):
    
    config = load_config().get('AWS-S3', {})
    aws_bucket = config.get("bucket_name", "personal-chatgpt-s3-bucket")
    preindex_folder_name = config.get("preindex_folder_name", "preindex")
    st.title("Upload your Documents to AWS S3 Bucket")
    st.markdown("Upload and manage your documents.")
    st.write(f"User Name : {user_name}")
    st.write(f"S3 Bucket : {aws_bucket}/{preindex_folder_name}/......")
    # Upload documents
    st.subheader("Upload Documents")
    uploaded_files = st.file_uploader(
        "Drag and drop files here", type=[".txt", ".pdf", ".docx", ".md", ".pptx"], accept_multiple_files=True
    )

    if st.button("Upload Documents"):

        if not uploaded_files:
            st.warning("Please select files to upload.")
        else:
            # Prepare the form data
            form_data = {"user_name": user_name}
            files = [("files", (file.name, file, file.type)) for file in uploaded_files]

            try:
                response = requests.post(f"{API_URL}/upload", data=form_data, files=files)

                if response.status_code == 200:
                    st.success(f"{response.json()['message']}")
                    return "success"
                else:
                    st.error(f"Failed to upload files: {response.text}")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                logger.error(f"An error occurred while uploading files: {str(e)}")
                raise ProjectCustomException(f"An error occurred while uploading files: {str(e)}")
    