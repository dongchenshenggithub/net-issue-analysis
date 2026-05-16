import requests
import os
import re  # 引入正则表达式模块
from forensics.log_util import grep_errors

def run_test_diagnostic():
    log_file = "./customer_error.log"
    
    if not os.path.exists(log_file):
        print(f"[!] Error: {log_file} does not exist at root!")
        return

    print(f"[*] Analyzing Log: {log_file}")
    
    # 1. 提取错误日志特征
    error_patterns = "0x[0-9A-F]+|ERR_[A-Z0-9_]+"
    raw_errors = grep_errors(log_file, error_patterns)
    
    if not raw_errors.strip():
        print("[!] Warning: Grep found NO errors in the log file.")
        return

    # 2. 【核心修复】利用正则精准抓取错误码本身，不再盲目切行尾
    unique_errors = []
    # 编译一个正则，专门用来在整行文本里抓取 0x... 或 ERR_...
    code_matcher = re.compile(r"(0x[0-9A-F]+|ERR_[A-Z0-9_]+)", re.IGNORECASE)
    
    for line in raw_errors.strip().split('\n'):
        if not line: continue
        # 在这一行中寻找符合规则的错误码
        match = code_matcher.search(line)
        if match:
            code = match.group(1).strip()
            if code not in unique_errors:
                unique_errors.append(code)
                
    print(f"[+] Found unique error codes: {unique_errors}")

    # 3. 跨进程向你的 RAG 服务器发起知识库检索
    print("\n[*] Consulting Sinch RAG Knowledge Base...")
    for code in unique_errors:
        try:
            response = requests.get(f"http://localhost:8000/query?q={code}", timeout=5)
            if response.status_code == 200:
                context = response.json().get('context', [])
                if context:
                    print(f"\n--- [Matched SOP for {code}] ---")
                    print(context[0]['content'][:250].strip() + "...")
                else:
                    print(f"\n[!] No specific SOP found in ChromaDB for {code}")
        except requests.exceptions.ConnectionError:
            print("[!] Error: RAG server is not running at http://localhost:8000")
            break

if __name__ == "__main__":
    run_test_diagnostic()
