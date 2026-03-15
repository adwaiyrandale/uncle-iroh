from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    # Anthropic (Claude)
    anthropic_api_key: str = "sk-ant-dummy"
    
    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    collection_name: str = "uncle_iroh_passages"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # Chunking
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # Retrieval
    top_k_passages: int = 5
    
    # Chat
    max_history_messages: int = 10
    
    # Paths
    data_dir: str = "data/books"
    knowledge_dir: str = "knowledge"
    
    # App
    debug: bool = False
    api_prefix: str = "/api"
    
    @property
    def is_api_key_valid(self) -> bool:
        return bool(self.anthropic_api_key and not self.anthropic_api_key.startswith("sk-ant-dummy"))
    
    @property
    def knowledge_path(self) -> str:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, self.knowledge_dir)

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
