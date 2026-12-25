# # gcs.py

# from google.cloud import storage
# import os
# from google.cloud import storage
# from dotenv import load_dotenv

# load_dotenv()

# # Load the bucket name from environment
# GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key1.json"



# def upload_to_gcs(content, destination_blob_name):
#     """
#     Uploads either a file from local path or a string (e.g., JSON) to GCS.
    
#     Parameters:
#         content: str (either path to file or JSON string)
#         destination_blob_name: str (e.g., "audio/xyz.ogg" or "metadata/xyz.json")
    
#     Returns:
#         str: gs:// URL of the uploaded object
#     """
#     if not GCS_BUCKET_NAME:
#        raise ValueError("Missing GCS_BUCKET_NAME in environment variables")

#     client = storage.Client()
#     bucket = client.bucket(GCS_BUCKET_NAME)
#     blob = bucket.blob(destination_blob_name)

#     if isinstance(content, str) and os.path.exists(content):
#         # It's a file path (audio)
#         blob.upload_from_filename(content)
#     else:
#         # It's string content (metadata JSON)
#         blob.upload_from_string(content, content_type="application/json")

#     return f"gs://{GCS_BUCKET_NAME}/{destination_blob_name}"



# -------------------x--------------------x----------------x---------------------------
import logging
import os
import json
from datetime import datetime
from google.cloud import storage
import json

    # ✅ Set credentials and bucket name
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key1.json"
bucket_name = os.environ.get("GCS_BUCKET_NAME", "pharmagpt-transcripts")

def upload_to_gcs(content: str, destination_blob_name: str, wa_id: str = None) -> str:
    """
    Uploads either a local audio file (path) or a raw string (like JSON) to GCS.

    Args:
        content (str): Either path to file or JSON string.
        destination_blob_name (str): GCS blob name like 'audio/xyz.ogg' or 'metadata/xyz.json'.
        wa_id (str, optional): Used in metadata (not mandatory for uploads).

    Returns:
        str: GCS URI of uploaded object
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME", "pharmagpt-transcripts")
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)

    if os.path.exists(content):
        # Case 1: Upload a file from disk
        blob.upload_from_filename(content, content_type="audio/ogg")
    else:
        # Case 2: Upload string content (e.g. JSON)
        blob.upload_from_string(content, content_type="application/json")

    return f"gs://{bucket_name}/{destination_blob_name}"


# def upload_metadata_json(wa_id: str, product: str, region: str, timestamp: str, bucket_name: str):
#     storage_client = storage.Client()
#     bucket = storage_client.bucket(bucket_name)

#     metadata = {
#         "wa_id": wa_id,
#         "product": product,
#         "region": region,
#         "timestamp": timestamp
#     }

#     metadata_filename = f"metadata/audio_{wa_id}_{timestamp}.json"
#     blob = bucket.blob(metadata_filename)
#     blob.upload_from_string(json.dumps(metadata), content_type="application/json")

#     logging.info(f"Uploaded metadata JSON to GCS: {metadata_filename}")
#     return f"gs://{bucket_name}/{metadata_filename}"
def upload_metadata_json(wa_id: str, products: list, region: str, timestamp: str, bucket_name: str):
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    metadata = {
        "wa_id": wa_id,
        "products": products,
        "region": region,
        "timestamp": timestamp,
    }

    metadata_filename = f"metadata/audio_{wa_id}_{timestamp}.json"
    blob = bucket.blob(metadata_filename)
    blob.upload_from_string(json.dumps(metadata), content_type="application/json")

    logging.info(f"Uploaded metadata JSON to GCS: {metadata_filename}")
    return f"gs://{bucket_name}/{metadata_filename}"


