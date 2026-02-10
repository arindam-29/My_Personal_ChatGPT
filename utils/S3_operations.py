from pathlib import Path
import sys
import boto3
from exception.custom_exception import ProjectCustomException
from utils.API_key_loader import APIKeyLoader
from typing import Optional, List
from logger import GLOBAL_LOGGER as logger

class S3Operations:
    def __init__(self):
        api_key_mgr = APIKeyLoader(['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_REGION'])
        self.aws_access_key_id = api_key_mgr.get('AWS_ACCESS_KEY_ID')
        self.aws_secret_access_key = api_key_mgr.get('AWS_SECRET_ACCESS_KEY')
        self.region_name = api_key_mgr.get('AWS_REGION')
        if not self.aws_access_key_id or not self.aws_secret_access_key or not self.region_name:
            raise ValueError("AWS credentials and region must be provided in the env file.")
        
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
            region_name=self.region_name
        )
        
        self.cache = {}  # Cache to store results of S3_list_files

    def save_file(self, file_path: Path, bucket_name: str, object_name: str = None):
        """
        Upload a file to an S3 bucket.
        file_path: Path to the local file to upload
        bucket_name: Name of the S3 bucket
        object_name: S3 object name. If not specified, file_path's basename is used
        """
        try:
            if object_name is None:
                object_name = file_path.name

            self.s3_client.upload_file(str(file_path), bucket_name, object_name)
            logger.info(f"File {file_path} uploaded to {bucket_name}/{object_name}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to upload {file_path} to S3", sys)

    def read_file(self, bucket_name: str, object_name: str) -> bytes:
        """
        Read a file from an S3 bucket and return its content as bytes.
        bucket_name: Name of the S3 bucket
        object_name: S3 object name
        Returns:
            Content of the file as bytes
        """
        try:
            response = self.s3_client.get_object(Bucket=bucket_name, Key=object_name)
            content = response['Body'].read()
            logger.info(f"File {object_name} read from {bucket_name}")
            return content
        except Exception as e:
            raise ProjectCustomException(f"Failed to read {object_name} from S3", sys)
    
    
    def list_files(self, bucket_name: str, prefix: Optional[str] = "") -> List[str]:
        """
        List all files in an S3 bucket with the given prefix.
        Caches results to avoid redundant S3 calls.
        bucket_name: Name of the S3 bucket
        prefix: Prefix to filter files
        Returns:
            List of file keys in the S3 bucket with the given prefix
        """
        cache_key = f"{bucket_name}/{prefix}"
        if cache_key in self.cache:
            logger.info(f"Using cached file list for {cache_key}")
            return self.cache[cache_key]

        try:
            paginator = self.s3_client.get_paginator('list_objects_v2')
            page_iterator = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

            file_keys = []
            for page in page_iterator:
                if "Contents" in page:
                    for obj in page['Contents']:
                        file_keys.append(obj['Key'])

            logger.info(f"Listed {len(file_keys)} files from {bucket_name} with prefix {prefix}")
            self.cache[cache_key] = file_keys  # Cache the result
            return file_keys
        except Exception as e:
            raise ProjectCustomException(f"Failed to list files in S3 bucket {bucket_name} with prefix {prefix}", sys)

    def download_file(self, bucket_name: str, object_name: str, download_path: Path):
        """
        Download a file from an S3 bucket to a local path.
        bucket_name: Name of the S3 bucket
        object_name: S3 object name
        download_path: Local path to download the file to
        """
        try:
            self.s3_client.download_file(bucket_name, object_name, str(download_path))
            logger.info(f"File {object_name} downloaded from {bucket_name} to {download_path}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to download {object_name} from S3", sys)

    def move_file(self, bucket_name: str, source_object_name: str, destination_object_name: str):
        """
        Move a file within an S3 bucket from source_object_name to destination_object_name.
        bucket_name: Name of the S3 bucket
        source_object_name: S3 object name to move
        destination_object_name: S3 object name to move to
        """
        try:
            self.s3_client.copy_object(Bucket=bucket_name, CopySource={'Bucket': bucket_name, 'Key': source_object_name}, Key=destination_object_name)
            self.s3_client.delete_object(Bucket=bucket_name, Key=source_object_name)
            logger.info(f"Moved {source_object_name} to {destination_object_name} in {bucket_name}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to move {source_object_name} to {destination_object_name} in S3", sys)

    def delete_all_files(self, bucket_name: str, prefix: str):
        """
        Delete all files in an S3 bucket with the given prefix.
        bucket_name: Name of the S3 bucket
        prefix: Prefix to filter files to delete
        """
        try:
            file_keys = self.list_files(bucket_name=bucket_name, prefix=prefix)
            for key in file_keys:
                self.s3_client.delete_object(Bucket=bucket_name, Key=key)
            logger.info(f"Deleted {len(file_keys)} files from {bucket_name} with prefix {prefix}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to delete files in S3 bucket {bucket_name} with prefix {prefix}", sys)

    def upload_to_s3(self, bucket_name: str, object_name: str, data: str):
        """
        Upload string data to an S3 bucket as an object.
        bucket_name: Name of the S3 bucket
        object_name: S3 object name
        data: String data to upload
        """
        try:
            self.s3_client.put_object(Bucket=bucket_name, Key=object_name, Body=data)
            logger.info(f"Data uploaded to {bucket_name}/{object_name}")
        except Exception as e:
            raise ProjectCustomException(f"Failed to upload data to {bucket_name}/{object_name} in S3", sys)
    
    def download_from_s3(self, bucket_name: str, object_name: str) -> Optional[str]:
        """
        Download an object from S3 and return its content as a string.
        bucket_name: Name of the S3 bucket
        object_name: S3 object name
        Returns:
            Content of the object as a string, or None if the object does not exist
        """
        try:
            response = self.s3_client.get_object(Bucket=bucket_name, Key=object_name)
            content = response['Body'].read().decode('utf-8')
            logger.info(f"Data downloaded from {bucket_name}/{object_name}")
            return content
        
        except self.s3_client.exceptions.NoSuchKey:
            logger.warning(f"Object {object_name} not found in bucket {bucket_name}")
            return None
        except Exception as e:
            raise ProjectCustomException(f"Failed to download data from {bucket_name}/{object_name} in S3", sys)



if __name__ == "__main__":
    # Load Configuration:
    from utils.config_loader import load_config
    config = load_config()
    s3_config = config.get('AWS-S3', {})
    bucket_name = s3_config.get('bucket_name')
    preindex_folder_name = s3_config.get('preindex_folder_name')
    postindex_folder_name = s3_config.get('postindex_folder_name')
    users = config.get('user_names', {})
    user_name = users.get('user1')

    s3_ops = S3Operations()
    file_path = Path("./data/Arindam_dec_2025.docx")
    file_name = file_path.name
    s3_ops.save_file(file_path=file_path, bucket_name=bucket_name, object_name=f"{preindex_folder_name}/{user_name}/{file_name}")
    s3_ops.read_file(bucket_name=bucket_name, object_name=f"{preindex_folder_name}/{user_name}/{file_name}")
    s3_ops.list_files(bucket_name=bucket_name, prefix=f"{preindex_folder_name}/{user_name}")
    s3_ops.download_file(bucket_name=bucket_name, object_name=f"{preindex_folder_name}/{user_name}/{file_name}", download_path=Path(f"/tmp/{file_name}"))
    s3_ops.move_file(bucket_name=bucket_name, source_object_name=f"{preindex_folder_name}/{user_name}/{file_name}", destination_object_name=f"{postindex_folder_name}/{user_name}/{file_name}")

  