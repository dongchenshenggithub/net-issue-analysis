import os
from fastapi import FastAPI
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
load_dotenv()

# --- 配置區 ---
DOCS_PATH = "./docs"
DB_PATH = "./rag_engine/chroma_db"
# 使用本地 BGE 模型，這是目前 L2 排障最推薦的小型開源向量模型
#embedding_model = "BAAI/bge-small-en-v1.5"
embedding_model = os.path.abspath("./models/bge-small-en-v1.5")
print(f"[*] Force loading Embedding Model from absolute path: {embedding_model}")

# 1. 初始化本地 Embedding
embeddings = HuggingFaceEmbeddings(
    model_name=embedding_model,
    model_kwargs={'device': 'cpu'},
)

# 2. 初始化 DeepSeek (用於後續分析)
llm = ChatDeepSeek(
    model=os.getenv("AGENT_MODEL", "deepseek-chat"),
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    api_base=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
)

app = FastAPI(title="Sinch L2 RAG Server")

# 3. 初始化向量數據庫 (持久化)
vector_db = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)

@app.on_event("startup")
def ingest_docs():
    """啟動時自動索引新文件"""
    if not os.path.exists(DOCS_PATH) or not os.listdir(DOCS_PATH):
        print("[!] No documents found. Vector DB will use existing data.")
        return
        
    # 簡單邏輯：如果數據庫是空的才進行索引，避免重複
    # 或者你可以每次刪除舊數據：vector_db.delete_collection()
    print("[*] Checking for new Sinch internal documents...")
    loader = TextLoader(os.path.join(DOCS_PATH, "SMS_Gateway_Troubleshooting.md"))    
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    
    # 注意：這裡在生產環境建議使用一個獨立的 ingest 腳本，
    # 這裡僅供開發示範。
    vector_db.add_documents(splits)
    print(f"[*] Ingested {len(splits)} chunks into ChromaDB.")

@app.get("/query")
def query_knowledge(q: str, k: int = 3):
    """供 Agent 調用，返回最相關的 SOP 或歷史案例"""
    # 使用相似度檢索
    results = vector_db.similarity_search(q, k=k)
    return {
        "query": q, 
        "context": [{"content": r.page_content, "metadata": r.metadata} for r in results]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
