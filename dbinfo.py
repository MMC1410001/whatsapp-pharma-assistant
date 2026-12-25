# from pymongo import MongoClient
# from urllib.parse import quote_plus
# from dotenv import load_dotenv
# from datetime import datetime
# from pprint import pprint
# import os

# # Load .env variables
# load_dotenv()

# # Read credentials from environment
# username = os.getenv("DB_USERNAME")
# password = os.getenv("DB_PASSWORD")
# host = os.getenv("DB_HOST")
# port = os.getenv("DB_PORT")
# auth_source = "admin"

# # Create connection string
# encoded_password = quote_plus(password)
# mongo_uri = f"mongodb://{username}:{encoded_password}@{host}:{port}/?authSource={auth_source}"

# # Connect to MongoDB
# client = MongoClient(mongo_uri)
# db = client["mr_insights"]

# users_collection = db["users"]
# insights_collection = db["insights"]
# temp_metadata_collection = db["temp_metadata"]

# def visualize_users():
#     print("\n=== Users Collection ===")
#     for doc in users_collection.find():
#         pprint(doc)

# def visualize_insights():
#     print("\n=== Insights Collection ===")
#     for doc in insights_collection.find():
#         pprint(doc)

# def visualize_temp_metadata():
#     print("\n=== Temp Metadata Collection ===")
#     for doc in temp_metadata_collection.find():
#         pprint(doc)

# if __name__ == "__main__":
#     visualize_users()
#     visualize_insights()
#     visualize_temp_metadata()




from pymongo import MongoClient
from urllib.parse import quote_plus
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Read credentials
username = os.getenv("DB_USERNAME")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
auth_source = "admin"

# Build MongoDB URI
encoded_password = quote_plus(password)
mongo_uri = f"mongodb://{username}:{encoded_password}@{host}:{port}/?authSource={auth_source}"

# Connect to MongoDB
client = MongoClient(mongo_uri)
db = client["mr_insights"]
users_collection = db["users"]

# Delete all documents
result = users_collection.delete_many({})
print(f"✅ Deleted {result.deleted_count} documents from 'users' collection.")


