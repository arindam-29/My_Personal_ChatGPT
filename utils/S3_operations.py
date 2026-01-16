import sys
import boto3
from botocore.exceptions import NoCredentialsError, PartialCredentialsError
from exception.custom_exception import ProjectCustomException
from utils.API_key_loader import APIKeyLoader
from logger import GLOBAL_LOGGER as logger

class S3SaveRead:
    def __init__(self):
        api_key_mgr = APIKeyLoader(['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_REGION'])
        self.aws_access_key_id = api_key_mgr.get('AWS_ACCESS_KEY_ID')
        self.aws_secret_access_key = api_key_mgr.get('AWS_SECRET_ACCESS_KEY')
        self.region_name = api_key_mgr.get('AWS_REGION')
        if not self.aws_access_key_id or not self.aws_secret_access_key or not self.region_name:
            raise ValueError("AWS credentials and region must be provided in the env file.")

    def S3_save(self, file_name, bucket_name, user_name):
        """
        Upload a file to an S3 bucket.
        """
        try:
            s3_client = boto3.client(
                's3',
                aws_access_key_id=self.aws_access_key_id,
                aws_secret_access_key=self.aws_secret_access_key,
                region_name=self.region_name
                )

            # Upload the file to S3
            s3_client.upload_file(file_name, bucket_name, user_name)
            logger.info(f"File {file_name} uploaded to {bucket_name}/{user_name}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to upload {file_name} to S3", sys)


    def S3_read(self, bucket_name, user_name):
        """
        Read a file from an S3 bucket.
        """
        try:
            s3_client = boto3.client(
                's3',
                aws_access_key_id=self.aws_access_key_id,
                aws_secret_access_key=self.aws_secret_access_key,
                region_name=self.region_name
                )

            response = s3_client.get_object(Bucket=bucket_name, Key=user_name)
            file_content = response['Body'].read()
            return file_content
        except Exception as e:
            raise ProjectCustomException(f"Failed to read files for {user_name} from S3", sys)
    
if __name__ == "__main__":
    # Load Configuration:
    from config_loader import load_config
    config = load_config("./configs/config.yaml")
    s3_config = config.get('AWS-S3', {})
    bucket_name = s3_config.get('bucket_name')
    object_prefix = s3_config.get('preindex_folder_name')
    users = config.get('user_names', {})
    usse = users.get('user1', 'default_user')
 
    # Example usage
    file_name = "./data/Rudy-2025.pdf"
    user_name = f"{object_prefix}/{usse}/Rudy-2025.pdf"

    s3_ops = S3ReadUpload()
    s3_ops.S3_save(file_name, bucket_name, user_name)
    print(f"Uploaded {file_name} to S3 as {user_name}")

    file_content = s3_ops.S3_read(bucket_name, user_name)
    print(f"Read {len(file_content)} bytes from S3 object {user_name}")