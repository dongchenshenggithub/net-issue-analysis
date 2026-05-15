import subprocess
from forensics.log_util import grep_errors # 你之前写的 grep 脚本

# 1. 模拟 Agent 行为：从日志中抓取错误
print("[Step 1] Parsing customer log...")
found_errors = grep_errors("customer_error.log", "0x[0-9A-F]+|ERR_[A-Z0-9_]+")
print(f"Detected patterns: \n{found_errors}")

# 2. 模拟 Agent 行为：去 RAG 查怎么办
# 假设你已经运行了 python rag_engine/rag_service.py
import requests
print("\n[Step 2] Querying RAG for solutions...")
for line in found_errors.strip().split('\n'):
    if "0x00000008" in line:
        res = requests.get("http://localhost:8000/query", params={"q": "0x00000008"})
        print(f"RAG Suggestion: {res.json()['context'][0]['content'][:150]}...")
