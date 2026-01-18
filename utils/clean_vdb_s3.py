### Delete S3 Bucket Files

bucket_name = "personal-chatgpt-s3-bucket"
folder_name = "post-index"
user_name = "string"
from utils.S3_operations import S3Operations
s3_ops = S3Operations()
s3_ops.delete_all_files(bucket_name=bucket_name, prefix=f"{folder_name}/{user_name}")


### Delete Vector Database Entries
collection_name = "string_collection"

from utils.qdrant_vdb import QdrantVDB
qdrant_vdb = QdrantVDB()
qdrant_vdb.delete_vector_store(collection_name=collection_name)