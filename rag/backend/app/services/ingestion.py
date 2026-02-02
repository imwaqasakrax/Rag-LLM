import os
from typing import List
from fastapi import UploadFile
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
import tempfile
import shutil

class IngestionService:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

    async def process_file(self, file: UploadFile, doc_id: str) -> List[dict]:
        """
        Saves file temporarily, loads content, chunks it, and cleans up.
        Returns a list of dicts with 'page_content' and 'metadata'.
        """
        # Save temp file
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        try:
            documents = []
            if suffix.lower() == ".pdf":
                loader = PyPDFLoader(tmp_path)
                documents = loader.load()
            elif suffix.lower() == ".docx":
                loader = Docx2txtLoader(tmp_path)
                documents = loader.load()
            elif suffix.lower() in [".txt", ".md"]:
                loader = TextLoader(tmp_path, encoding="utf-8")
                documents = loader.load()
            else:
                # Fallback for plain text if unknown extension but text-based
                try:
                    loader = TextLoader(tmp_path, encoding="utf-8")
                    documents = loader.load()
                except Exception:
                    raise ValueError(f"Unsupported file type: {suffix}")

            # Split text
            chunks = self.text_splitter.split_documents(documents)
            
            # Enrich metadata
            results = []
            for chunk in chunks:
                chunk.metadata["doc_id"] = doc_id
                chunk.metadata["title"] = file.filename
                results.append(chunk)
            
            return results

        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

ingestion_service = IngestionService()
