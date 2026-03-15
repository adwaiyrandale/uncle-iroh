import os
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import get_settings
from models.schemas import Book
from services.epub_parser import EPUBParser
from services.chunker import Chunker
from services.embedder import Embedder


BOOKS_METADATA_FILE = "data/books/books.json"


class BookService:
    def __init__(
        self,
        parser: Optional[EPUBParser] = None,
        chunker: Optional[Chunker] = None,
        embedder: Optional[Embedder] = None
    ):
        settings = get_settings()
        self.data_dir = Path(settings.data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.parser = parser or EPUBParser
        self.chunker = chunker or Chunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        self.embedder = embedder or Embedder()
        
        self._ensure_metadata_file()
    
    def _ensure_metadata_file(self):
        if not os.path.exists(BOOKS_METADATA_FILE):
            os.makedirs(os.path.dirname(BOOKS_METADATA_FILE), exist_ok=True)
            self._save_books({})
    
    def _load_books(self) -> dict:
        if not os.path.exists(BOOKS_METADATA_FILE):
            return {}
        with open(BOOKS_METADATA_FILE, 'r') as f:
            import json
            return json.load(f)
    
    def _save_books(self, books: dict):
        with open(BOOKS_METADATA_FILE, 'w') as f:
            import json
            json.dump(books, f, indent=2, default=str)
    
    def add_book(self, epub_path: str) -> tuple[Book, int]:
        book_id = str(uuid.uuid4())
        
        parser = self.parser(epub_path)
        metadata = parser.extract_metadata()
        chapters = parser.extract_chapters()
        
        file_ext = os.path.splitext(epub_path)[1]
        dest_path = self.data_dir / f"{book_id}{file_ext}"
        shutil.copy(epub_path, dest_path)
        
        passages = []
        for chapter in chapters:
            chunks = self.chunker.chunk_text(chapter.content, chapter.title)
            for chunk in chunks:
                passages.append({
                    "book_id": book_id,
                    "book_title": metadata.title,
                    "author": metadata.author,
                    "chapter": chunk.chapter,
                    "text": chunk.text,
                    "chunk_index": chunk.chunk_index
                })
        
        self.embedder.embed_passages(passages)
        
        book = Book(
            id=book_id,
            title=metadata.title,
            author=metadata.author,
            added_at=datetime.utcnow(),
            chunk_count=len(passages),
            tags=[]
        )
        
        books = self._load_books()
        books[book_id] = {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "added_at": book.added_at.isoformat(),
            "chunk_count": book.chunk_count,
            "tags": book.tags,
            "file_path": str(dest_path)
        }
        self._save_books(books)
        
        return book, len(passages)
    
    def get_book(self, book_id: str) -> Optional[Book]:
        books = self._load_books()
        if book_id not in books:
            return None
        
        book_data = books[book_id]
        return Book(
            id=book_data["id"],
            title=book_data["title"],
            author=book_data["author"],
            added_at=datetime.fromisoformat(book_data["added_at"]),
            chunk_count=book_data["chunk_count"],
            tags=book_data.get("tags", [])
        )
    
    def list_books(self) -> list[Book]:
        books = self._load_books()
        return [
            Book(
                id=data["id"],
                title=data["title"],
                author=data["author"],
                added_at=datetime.fromisoformat(data["added_at"]),
                chunk_count=data["chunk_count"],
                tags=data.get("tags", [])
            )
            for data in books.values()
        ]
    
    def delete_book(self, book_id: str) -> bool:
        books = self._load_books()
        
        if book_id not in books:
            return False
        
        book_data = books[book_id]
        file_path = book_data.get("file_path")
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        
        self.embedder.delete_book_passages(book_id)
        
        del books[book_id]
        self._save_books(books)
        
        return True
