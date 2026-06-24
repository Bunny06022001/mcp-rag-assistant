import os 
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer,CrossEncoder
from langchain_groq import ChatGroq

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
RAPID_APIKEY = os.getenv("RAPID_APIKEY")
THIERSTACK_APIKEY = os.getenv("THIERSTACK_APIKEY")
EMBEDDING_MODEL = SentenceTransformer(
    "BAAI/bge-small-en-v1.5"
)
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)
GROQ_KEY = os.getenv("GROQ_KEY")
GIT_TOKEN = os.getenv("GIT_TOKEN")
RERANK_MODEL = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)
CHROMA_PATH = "vector_store/chroma_db"

COLLECTION_NAME = "documents"

LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT")
llm = ChatGroq(
        api_key=GROQ_KEY,
        model="qwen/qwen3-32b",
        temperature=0.1)