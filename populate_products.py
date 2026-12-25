# populate_products.py

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct
import uuid
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
collection_name = "products"

# Recreate collection with 768-dim vectors
client.recreate_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(size=768, distance="Cosine")
)

# Canonical product names
products = [
    "Acmezyme-AP",
    "Acmecal D",
    "Acmezith",
    "Acmevita",
    "Montilukast",
    "Acmefast"
]

def get_embedding(text: str):
    res = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="RETRIEVAL_DOCUMENT"
    )
    return res["embedding"]

# Upload product points
points = []
for name in products:
    vec = get_embedding(name)
    points.append(PointStruct(
        id=str(uuid.uuid4()),
        vector=vec,
        payload={"name": name}
    ))

client.upsert(collection_name=collection_name, points=points)
print("✅ Products uploaded to Qdrant.")
