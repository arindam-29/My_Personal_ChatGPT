import streamlit as st
from fastapi import UploadFile
from io import BytesIO
import asyncio  # Add this import at the top of the file
from api import main_modules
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
            # form_data = {"user_name": user_name}
            # files = [("files", (file.name, file, file.type)) for file in uploaded_files]
            try:
                # response = requests.post(f"{API_URL}/upload", data=form_data, files=files)

                # if response.status_code == 200:
                #     st.success(f"{response.json()['message']}")
                #     return "success"
                
                fastapi_files = convert_streamlit_to_fastapi_files(uploaded_files)
                response = asyncio.run(main_modules.upload_files(files=fastapi_files, user_name=user_name))

                if response:
                    st.success(f"{response.get('message', '')}")
                    return "success"
                else:
                    st.error(f"Failed to upload files: {response.get('message', '')}")

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                logger.error(f"An error occurred while uploading files: {str(e)}")
                raise ProjectCustomException(f"An error occurred while uploading files: {str(e)}")


def convert_streamlit_to_fastapi_files(streamlit_files):
    fastapi_files = []
    for file in streamlit_files:
        # Create a FastAPI UploadFile object from Streamlit UploadedFile
        fastapi_file = UploadFile(
            filename=file.name,
            file=BytesIO(file.getvalue()),  # Convert Streamlit file content to BytesIO
        )
        fastapi_files.append(fastapi_file)
    return fastapi_files