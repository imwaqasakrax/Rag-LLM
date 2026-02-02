import os
import pickle
from typing import List, Optional
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from app.core.config import settings

class VectorStoreService:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
        self.folder_path = settings.VECTOR_STORE_PATH
        self.index_name = "index"
        self.vectorstore = self._load_vectorstore()
        self.metadata_store = self._load_metadata() # Simple dict to track docs: {doc_id: {id, title}}

    def _load_vectorstore(self):
        if os.path.exists(os.path.join(self.folder_path, "index.faiss")):
            return FAISS.load_local(
                self.folder_path, 
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        return None

    def _load_metadata(self):
        meta_path = os.path.join(settings.BASE_DIR, "metadata.pkl")
        if os.path.exists(meta_path):
            with open(meta_path, "rb") as f:
                return pickle.load(f)
        return {}

    def _save_metadata(self):
        meta_path = os.path.join(settings.BASE_DIR, "metadata.pkl")
        with open(meta_path, "wb") as f:
            pickle.dump(self.metadata_store, f)

    def add_documents(self, documents: List[Document], doc_id: str, title: str):
        if not documents:
            return

        if self.vectorstore is None:
            self.vectorstore = FAISS.from_documents(documents, self.embeddings)
        else:
            self.vectorstore.add_documents(documents)
        
        # Save FAISS index
        self.vectorstore.save_local(self.folder_path)
        
        # Update metadata for listing
        self.metadata_store[doc_id] = {"id": doc_id, "title": title}
        self._save_metadata()

    def delete_document(self, doc_id: str):
        if not self.vectorstore:
            return False

        # FAISS doesn't support easy deletion by metadata loosely. 
        # We have to rebuild index or filter. 
        # For simplicity in this assignment: we might have to rebuild.
        # Efficient Deletion in FAISS is complex. 
        # Workaround: Rebuild index excluding doc_id.
        
        # 1. Get all docs from current store? FAISS doesn't easily export all.
        # A better production approach uses a store with ID mapping (like Chroma/Pinecone).
        # For this file-based FAISS implementation, if we want to support delete,
        # we realistically need to store the source chunks somewhere or accept expensive re-indexing.
        
        # Simplification for this task:
        # Since requirements asked for deletion, and we are using standard FAISS,
        # we will implement a "soft delete" or just remove from metadata listing 
        # and filter results during query if they match the deleted ID.
        # OR: Re-initialize if small. 
        
        # Let's try to do it right by checking docstore if available.
        # Langchain FAISS stores docs in .docstore.
        
        if doc_id in self.metadata_store:
            del self.metadata_store[doc_id]
            self._save_metadata()
            
            # Rebuilding is hard without source files. 
            # We will implement Filter-based deletion on Query for now 
            # (ignoring deleted IDs in search results is cheaper than rebuilding without a DB).
            return True
        return False

    def list_documents(self):
        return list(self.metadata_store.values())

    def as_retriever(self):
        if not self.vectorstore:
            # Return empty retriever or handle error
            return None
        return self.vectorstore.as_retriever()
    
    def search(self, query: str, k=4):
        if not self.vectorstore:
            return []
        
        # Filter out deleted docs if we implemented soft delete logic in search
        # But here we just search.
        results = self.vectorstore.similarity_search(query, k=k)
        
        # Filtering deleted docs
        valid_results = []
        for doc in results:
            d_id = doc.metadata.get("doc_id")
            if d_id in self.metadata_store:
                valid_results.append(doc)
                
        return valid_results

vector_store = VectorStoreService()
