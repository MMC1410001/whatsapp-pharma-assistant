# populate_regions.py

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct
import uuid
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
collection_name = "regions"

# Recreate collection
client.recreate_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(size=768, distance="Cosine")
)

# Canonical region names
regions = [
    "Mumbai",
    "Pune",
    "Hyderabad",
    "Delhi",
    "Bangalore",
    "Chennai",
    "Kolkata"
]

def get_embedding(text: str):
    res = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="RETRIEVAL_DOCUMENT"
    )
    return res["embedding"]

# Upload region points
points = []
for name in regions:
    vec = get_embedding(name)
    points.append(PointStruct(
        id=str(uuid.uuid4()),
        vector=vec,
        payload={"name": name}
    ))

client.upsert(collection_name=collection_name, points=points)
print("✅ Regions uploaded to Qdrant.")
