from typing import Optional
import anthropic
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from qdrant_client.http.exceptions import UnexpectedResponse
import uuid

from config import get_settings


class Embedder:
    def __init__(self, client: Optional[anthropic.Anthropic] = None, qdrant: Optional[QdrantClient] = None):
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.qdrant = qdrant or QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        self.collection_name = settings.collection_name
        self._ensure_collection()
    
    def _ensure_collection(self):
        try:
            self.qdrant.get_collection(self.collection_name)
        except UnexpectedResponse:
            self.qdrant.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1024, distance=Distance.COSINE)
            )
    
    def generate_embedding(self, text: str) -> list[float]:
        response = self.client.embeddings.create(
            model="claude-embedding-3-5-20241022",
            input=text
        )
        return response.embedding
    
    def embed_passages(self, passages: list[dict]) -> list[dict]:
        texts = [p["text"] for p in passages]
        
        response = self.client.embeddings.create(
            model="claude-embedding-3-5-20241022",
            input=texts
        )
        
        embeddings = [item.embedding for item in response]
        
        points = []
        for passage, embedding in zip(passages, embeddings):
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "book_id": passage["book_id"],
                    "book_title": passage["book_title"],
                    "author": passage["author"],
                    "chapter": passage["chapter"],
                    "text": passage["text"],
                    "chunk_index": passage["chunk_index"]
                }
            )
            points.append(point)
        
        self.qdrant.upsert(
            collection_name=self.collection_name,
            points=points
        )
        
        return passages
    
    def search(self, query: str, top_k: int = 5) -> list[dict]:
        query_embedding = self.generate_embedding(query)
        
        results = self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k
        )
        
        return [
            {
                "id": result.id,
                "book_title": result.payload["book_title"],
                "author": result.payload["author"],
                "chapter": result.payload["chapter"],
                "text": result.payload["text"],
                "score": result.score
            }
            for result in results
        ]
    
    def delete_book_passages(self, book_id: str):
        self.qdrant.delete(
            collection_name=self.collection_name,
            filter_selector={
                "must": [
                    {"key": "book_id", "match": {"value": book_id}}
                ]
            }
        )
