from contextlib import asynccontextmanager
import os
from database.db import engine
from database.models import Base
from config.settings import GROQ_KEY
from fastapi import FastAPI
from fastapi import UploadFile
from agent.mcp_manager import MCPManager
from agent.agent_builder import build_agent
from service.chat_service import ChatService
from fastapi import Request
from api.model import ChatRequest,RagRequest
# rag imports
from service.ingestion_service import IngestionService
from service.retrival_service import RetrievalService
from service.bm25_service import BM25Service
from service.hybrid_service import HybridService
from service.re_rank_service import RerankService
from service.content_summarize import ContextSummarizationService
from service.llm_service import LLMService
from pathlib import Path
#cache
from service.cache_service import CacheService
#observability
from service.observability_service import ObservabilityService
from config.settings import LANGSMITH_API_KEY,LANGSMITH_ENDPOINT,LANGSMITH_PROJECT,LANGSMITH_TRACING,llm
from langsmith import Client
from langsmith import traceable
manager = MCPManager()

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
@asynccontextmanager
async def lifespan(app:FastAPI):
    
    Base.metadata.create_all(bind=engine)
    await manager.startup()
    tools= manager.get_tools()
    agent = build_agent(tools)
    chat_service = ChatService(agent)
    app.state.manager = manager
    app.state.agent = agent
    app.state.chat_service = chat_service
    # rag intializers
    
    app.state.llm = llm
    app.state.ingestion = IngestionService()
    app.state.retriver = RetrievalService()
    app.state.bm25 = BM25Service()
    app.state.hybrid = HybridService()
    app.state.reranker = RerankService()
    app.state.cache = CacheService()
    app.state.obs = ObservabilityService()
    app.state.summarizer = ContextSummarizationService(llm)
    app.state.llm_service = LLMService(llm)

    
    
    print("system ready mcp plus rag initialized")
    yield
    print("shutting down")
    await manager.shutdown()

app = FastAPI(lifespan=lifespan)

@app.post("/chat")
async def chat(body:ChatRequest,request:Request):
    chat_service = request.app.state.chat_service
    answer=await chat_service.ask(body.query,body.session_id)
    return {
        "answer":answer
    }
@app.post("/ingest")
def ingest_files(file_paths: list[str], request: Request):

    ingestion = request.app.state.ingestion
    cache = request.app.state.cache
    result = ingestion.ingestfile(file_paths)
    cache.increment_version()

    return {
        "message": "ingestion completed",
        "stats": result
    }

@app.post("/ask")
@traceable(name="rag-pipeline")
def ask(body:RagRequest,request:Request):
    
    question = body.query
    retriever = request.app.state.retriver
    bm25 = request.app.state.bm25
    hybrid = request.app.state.hybrid
    reranker = request.app.state.reranker
    cache = request.app.state.cache
    summarizer = request.app.state.summarizer
    llm_service = request.app.state.llm_service
    # obs = ObservabilityService()
    
    cached_answer = cache.get(
    question
    )

    if cached_answer:

        return {
        "question": question,
        "answer": cached_answer,
        "source": "cache"
    }
    # retrive
    # obs.start("vector")
    vector_chunks = retriever.retrive(question)
    # obs.end("vector")
    # obs.start("bm25")
    bm25_chunks = bm25.search(question)
    # obs.end("bm25")
    # hybrid
    # obs.start("merge")
    merged_chunks = hybrid.merge(vector_chunks,bm25_chunks)
    # obs.end("merge")
    # 3. rerank
    # obs.start("rerank")
    reranked = reranker.rerank(question, merged_chunks)
    # obs.end("rerank")
     # 4. parent context
    # obs.start("build context")
    parent_context = reranker.build_parent_context(reranked)
    # obs.end("build context")
    # 5. compress context
    # obs.start("summarize")
    contexts = [parent_context]
    compressed_context = summarizer.compress(
        question,
        parent_context
    )
    # obs.end("summarize")
     # 6. final LLM answer
    # obs.start("answer")
    answer = llm_service.generate(
        question,
        compressed_context
    )
    # obs.end("answer")
    cache.set(
    question,
    answer
    )

    return {
        "question": question,
        "answer": answer,
        "source": "rag"
    }

@app.post("/upload")
async def upload_files(file:UploadFile,request:Request):
    ingestion = request.app.state.ingestion
    cache = request.app.state.cache
    save_path = UPLOAD_DIR / file.filename
    with open(save_path,"wb") as f:
        f.write(await file.read())
    result = ingestion.ingestfile([str(save_path)])

    cache.increment_version()

    return {
        "message": "uploaded + ingested",
        "file": save_path,
        "stats": result
    }
    

    
    