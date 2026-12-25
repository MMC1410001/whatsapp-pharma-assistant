# qdrant_utils.py

from qdrant_client import QdrantClient
from qdrant_client.models import SearchParams
import google.generativeai as genai
import os
from dotenv import load_dotenv
import logging

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
logging.basicConfig(level=logging.INFO)

class QdrantEmbedder:
    def __init__(self):
        self.qdrant_url = os.getenv("QDRANT_URL")
        self.product_collection = "products"
        self.region_collection = "regions"
        self.qdrant_client = QdrantClient(url=self.qdrant_url, prefer_grpc=False)

    def get_embedding(self, text: str, mode: str = "query") -> list:
        try:
            task = "RETRIEVAL_QUERY" if mode == "query" else "RETRIEVAL_DOCUMENT"
            response = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type=task
            )
            return response["embedding"]
        except Exception as e:
            logging.error(f"Gemini embedding error: {e}")
            return []

    def llm_fallback(self, input_text: str, candidates: list[str], category: str = "product") -> str:
        prompt = (
            f"You are a {category} name normalizer. "
            f"Known {category}s are: {', '.join(candidates)}.\n"
            f"The user typed: \"{input_text}\".\n"
            f"Return the most likely {category} name from the list. "
            f"If there is no reasonable match, return \"unknown\"."
        )

        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            response = model.generate_content(prompt)
            match = response.text.strip()
            # return match, 0.5
            match = response.text.strip().strip('"').strip("'")
            logging.info(f"[LLM Fallback][{category}] {input_text} → {match}")
            return match if match.lower() != "unknown" else None
        except Exception as e:
            logging.error(f"LLM fallback failed: {e}")
            return None

    def get_product_match(self, text: str) -> tuple[str, float]:
        vector = self.get_embedding(text)
        if not vector:
            return None, 0.0

        try:
            results = self.qdrant_client.search(
                collection_name=self.product_collection,
                query_vector=vector,
                limit=1,
                search_params=SearchParams(hnsw_ef=128, exact=False)
            )
            if results:
                name = results[0].payload.get("name")
                score = 1 - results[0].score
                logging.info(f"[Qdrant][Product] Match: {name} | Score: {score:.4f}")

                if score >= 0.35:
                    return name, score
                else:
                    # Use fallback
                    fallback_name = self.llm_fallback(text, self.get_all_products(), "product")
                    return fallback_name, 0.40 if fallback_name else (None, 0.0)

            return None, 0.0
        except Exception as e:
            logging.error(f"Qdrant product search failed: {e}")
            return None, 0.0



    def get_region_match(self, text: str) -> tuple[str, float]:
        vector = self.get_embedding(text)
        if not vector:
            return None, 0.0

        try:
            results = self.qdrant_client.search(
                collection_name=self.region_collection,
                query_vector=vector,
                limit=1,
                search_params=SearchParams(hnsw_ef=128, exact=False)
            )
            if results:
                name = results[0].payload.get("name")
                score = 1 - results[0].score
                logging.info(f"[Qdrant][Region] Match: {name} | Score: {score:.4f}")

                if score >= 0.35:
                    return name, score
                else:
                    fallback_name = self.llm_fallback(text, self.get_all_regions(), "region")
                    if fallback_name:
                        return fallback_name, 0.40
                    else:
                        return None, 0.0

            return None, 0.0
        except Exception as e:
            logging.error(f"Qdrant region search failed: {e}")
            return None, 0.0
        
    def get_all_products(self) -> list:
        scroll = self.qdrant_client.scroll(
            collection_name=self.product_collection,
            limit=100,
            with_payload=True
        )
        return [p.payload["name"] for p in scroll[0] if "name" in p.payload]

    def get_all_regions(self) -> list:
        scroll = self.qdrant_client.scroll(
            collection_name=self.region_collection,
            limit=100,
            with_payload=True
        )
        return [p.payload["name"] for p in scroll[0] if "name" in p.payload]



