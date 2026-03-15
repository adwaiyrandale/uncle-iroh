from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from models.schemas import Book, UploadResponse
from services.book_service import BookService

router = APIRouter(prefix="/api/books", tags=["books"])

book_service = BookService()


@router.post("", response_model=UploadResponse)
async def upload_book(file: UploadFile = File(...)):
    if not file.filename.endswith('.epub'):
        raise HTTPException(status_code=400, detail="Only EPUB files are supported")
    
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.epub') as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        book, passage_count = book_service.add_book(tmp_path)
        return UploadResponse(
            book=book,
            passages_processed=passage_count
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@router.get("", response_model=list[Book])
async def list_books():
    return book_service.list_books()


@router.get("/{book_id}", response_model=Book)
async def get_book(book_id: str):
    book = book_service.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.delete("/{book_id}")
async def delete_book(book_id: str):
    success = book_service.delete_book(book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"status": "deleted"}
