import os
from dotenv import load_dotenv

load_dotenv()

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
LLM_MODEL = "qwen3.7-plus"
LLM_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
EMBEDDING_MODEL = "text-embedding-v1"

CHROMA_DIR = "./chroma_db"
DOCUMENTS_DIR = "./data/documents"
COLLECTION_NAME = "campus_knowledge"

EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

RETRIEVER_K = 4
LLM_TEMPERATURE = 0.3
MEMORY_WINDOW_K = 3
