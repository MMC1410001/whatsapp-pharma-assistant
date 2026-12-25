from mongodb_handler import MongoDBHandler

if __name__ == "__main__":
    try:
        mongo_handler = MongoDBHandler()
        user_count = mongo_handler.users.count_documents({})
        print(f"✅ MongoDB Connected. Users in DB: {user_count}")
    except Exception as e:
        print(f"❌ MongoDB Connection Failed: {e}")



