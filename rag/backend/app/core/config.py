import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Document QA API"
    PROJECT_VERSION: str = "1.0.0"
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
    HUGGINGFACEHUB_API_TOKEN: str = os.getenv("HUGGINGFACEHUB_API_TOKEN")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecret")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
    VECTOR_STORE_PATH = os.path.join(BASE_DIR, "faiss_index")

    def __init__(self):
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        # Vector store path is a directory for FAISS
        # os.makedirs(self.VECTOR_STORE_PATH, exist_ok=True) # FAISS saves files, not always a dir

settings = Settings()
