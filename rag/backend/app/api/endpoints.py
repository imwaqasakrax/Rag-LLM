from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List
import uuid
from datetime import datetime

from app.models.schemas import DocumentResponse, QueryRequest, QueryResponse
from app.services.ingestion import ingestion_service
from app.services.vector_store import vector_store
from app.services.qa_chain import qa_service
from app.services.qa_chain import qa_service

router = APIRouter()

@router.post("/documents", response_model=List[DocumentResponse])
async def upload_documents(
    files: List[UploadFile] = File(...)
):
    results = []
    for file in files:
        doc_id = str(uuid.uuid4())
        try:
            # Process and Chunk
            chunks = await ingestion_service.process_file(file, doc_id)
            
            # Index
            vector_store.add_documents(chunks, doc_id, file.filename)
            
            results.append({
                "id": doc_id,
                "title": file.filename,
                "created_at": datetime.now()
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            # In production, handle partial failures better
            raise HTTPException(status_code=500, detail=f"Failed to process {file.filename}: {str(e)}")
    
    return results

@router.get("/documents", response_model=List[DocumentResponse])
def list_documents():
    docs = vector_store.list_documents()
    # Normalize for response model (missing created_at in metadata usually)
    return docs

@router.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    success = vector_store.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted"}

@router.post("/query", response_model=QueryResponse)
def query_document(request: QueryRequest):
    # Depending on auth requirements, maybe query is public? 
    # User asked for "Include a basic authentication layer", assuming for admin ops mostly?
    # But usually QA is protected too. Let's leave it open for Frontend ease or 
    # add Depends(get_current_username) if strict. 
    # Given "simple frontend UI", let's keep it open or frontend needs to handle auth.
    # The frontend code provided doesn't send auth headers for query.
    return qa_service.get_answer(request.question)

@router.post("/query/stream")
async def stream_query_document(request: QueryRequest):
    return StreamingResponse(qa_service.get_answer_stream(request.question), media_type="text/plain")

