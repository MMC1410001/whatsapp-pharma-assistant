from pymongo import MongoClient
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv
from datetime import datetime


class MongoDBHandler:
    def __init__(self):
        load_dotenv()

        username = os.getenv("DB_USERNAME")
        password = os.getenv("DB_PASSWORD")
        host = os.getenv("DB_HOST")
        port = os.getenv("DB_PORT")
        auth_source = "admin"

        encoded_password = quote_plus(password)
        mongo_uri = f"mongodb://{username}:{encoded_password}@{host}:{port}/?authSource={auth_source}"

        self.client = MongoClient(mongo_uri)
        self.db = self.client["mr_insights"]
        self.users = self.db["users"]
        self.insights = self.db["insights"]
        self.temp_metadata = self.db["temp_metadata"]


    def create_user(self, wa_id: str, name: str):
        user_data = {
            "wa_id": wa_id,
            "name": name,
            "status": "idle",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "temp_metadata": {}
        }
        self.users.update_one({"wa_id": wa_id}, {"$set": user_data}, upsert=True)


    def get_user(self, wa_id: str):
        return self.users.find_one({"wa_id": wa_id})

    def update_user_name(self, wa_id: str, name: str):
        self.users.update_one(
            {"wa_id": wa_id},
            {"$set": {"name": name, "status": "idle", "updated_at": datetime.utcnow()}},
            upsert=True
        )

    def update_user_status(self, wa_id: str, status: str):
        self.users.update_one(
            {"wa_id": wa_id},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )

    # def store_temp_metadata(self, wa_id: str, metadata: dict):
    #     existing = self.get_temp_metadata(wa_id)

    #     # Merge existing + new keys
    #     merged_metadata = {**existing, **metadata}

    #     self.temp_metadata.update_one(
    #         {"wa_id": wa_id},
    #         {
    #             "$set": {
    #                 "metadata": merged_metadata,
    #                 "updated_at": datetime.utcnow()
    #             }
    #         },
    #         upsert=True
    #     )
    def store_temp_metadata(self, wa_id: str, metadata: dict):
        existing = self.get_temp_metadata(wa_id)

        # If product is being passed as a single value, convert it into list
        if "product" in metadata and not isinstance(metadata["product"], list):
            metadata["products"] = [metadata.pop("product")]

        # Merge with existing metadata
        merged_metadata = {**existing, **metadata}

        self.temp_metadata.update_one(
            {"wa_id": wa_id},
            {
                "$set": {
                    "metadata": merged_metadata,
                    "updated_at": datetime.utcnow()
                }
            },
            upsert=True
        )


    def get_temp_metadata(self, wa_id: str) -> dict:
        data = self.temp_metadata.find_one({"wa_id": wa_id})
        return data.get("metadata", {}) if data else {}
    
    def update_user_temp_data(self, wa_id, temp_data: dict):
        self.users.update_one(
            {"wa_id": wa_id},
            {"$set": {"temp_data": temp_data}},
            upsert=True
        )
    
    def get_user_temp_data(self, wa_id):
        user = self.users.find_one({"wa_id": wa_id})
        return user.get("temp_data", {}) if user else {}




    def store_insight(self, wa_id: str, insight: dict):
        self.insights.insert_one({
            "wa_id": wa_id,
            # "product": insight["product"],
            "products": insight["products"],
            "location": insight["location"],
            "audio_url": insight["audio_url"],
            "timestamp": insight["timestamp"],
            "created_at": datetime.utcnow()
        })