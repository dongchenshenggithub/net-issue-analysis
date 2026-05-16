import os
import sys
import argparse
from dotenv import load_dotenv

# 确保在最顶层优先加载 .env 环境变量
load_dotenv()

import requests
from forensics.log_util import grep_errors
import re

def main():
    print("[*] Diagnostic: Starting main.py pipeline...")
    
    # 1. 命令行参数解析
    parser = argparse.ArgumentParser(description="Sinch L2 Net Issue Analysis Agent")
    parser.add_argument("--issue-id", required=True, help="The Jira Issue ID to analyze")
    args = parser.parse_args()
    print(f"[+] Diagnostic: Received Target Issue ID: {args.issue_id}")

    # 2. 严格自检环境变量
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL")
    model_name = os.getenv("AGENT_MODEL")
    
    print(f"[*] Diagnostic: Checking Environment Variables...")
    print(f"    - DEEPSEEK_BASE_URL: {base_url}")
    print(f"    - AGENT_MODEL: {model_name}")
    print(f"    - DEEPSEEK_API_KEY: {'Found (Loaded)' if api_key else 'MISSING (Not Found!)'}")
    
    if not api_key or "xxxxxxxx" in api_key:
        print("[!] Error: DEEPSEEK_API_KEY is empty or invalid in .env file! Exiting.")
        sys.exit(1)

    # 3. 定位并读取本地脏日志
    log_file = "./customer_error.log"
    print(f"[*] Diagnostic: Checking local log file at {log_file}...")
    if not os.path.exists(log_file):
        print(f"[!] Error: Target log file '{log_file}' not found at root directory! Exiting.")
        sys.exit(1)

    # 4. 执行取证清洗 (使用你刚才调试好的最新正则提取逻辑)
    print("[*] Forensics: Extracting unique error codes from log...")
    try:
        error_patterns = "0x[0-9A-F]+|ERR_[A-Z0-9_]+"
        raw_errors = grep_errors(log_file, error_patterns)
        
        unique_errors = []
        code_matcher = re.compile(r"(0x[0-9A-F]+|ERR_[A-Z0-9_]+)", re.IGNORECASE)
        
        if raw_errors.strip():
            for line in raw_errors.strip().split('\n'):
                match = code_matcher.search(line)
                if match:
                    code = match.group(1).strip()
                    if code not in unique_errors:
                        unique_errors.append(code)
                        
        print(f"[+] Forensics: Extracted error codes: {unique_errors}")
        if not unique_errors:
            print("[!] Warning: No error codes extracted. Pipeline will stop here to save API tokens.")
            return
            
    except Exception as e:
        print(f"[!] Error during log forensics stage: {str(e)}")
        sys.exit(1)

    # 5. 跨进程向后台 8000 端口拉取 SOP 知识库
    print("[*] RAG: Consulting Sinch RAG Knowledge Base...")
    rag_context = ""
    for code in unique_errors:
        try:
            url = f"http://localhost:8000/query?q={code}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                context_list = response.json().get('context', [])
                if context_list:
                    print(f"[+] RAG: Successfully fetched SOP for code [{code}]")
                    rag_context += f"\n--- SOP for {code} ---\n" + context_list[0]['content'] + "\n"
                else:
                    print(f"[!] RAG: No matching SOP record in ChromaDB for [{code}]")
            else:
                print(f"[!] RAG: Server returned error status {response.status_code} for code [{code}]")
        except requests.exceptions.ConnectionError:
            print("[!] Error: RAG backend server is NOT running! Please make sure 'python rag_engine/rag_service.py' is active on port 8000.")
            sys.exit(1)

    # 6. 拼装 Prompt 投喂给硅基流动大模型
    print(f"[*] LLM Inference: Sending data to SiliconFlow AI ({model_name})...")
    
    system_prompt = (
        "You are a Senior Sinch Telecom L2 Support Engineer. Your task is to write a highly professional "
        "RCA (Root Cause Analysis) report in English for the customer based on the extracted error codes and provided SOPs. "
        "Structure your response with: 1. Executive Summary, 2. Root Cause, 3. Action Items."
    )
    
    user_prompt = f"""
    Ticket ID: {args.issue_id}
    Extracted Network Error Codes: {unique_errors}
    
    Retrieved Sinch Internal SOPs Context:
    {rag_context}
    
    Please synthesize the information above and generate a clear, professional technical response to the customer.
    """

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.3,
        "stream": False
    }

    try:
        # 兼容 OpenAI 标准格式的通用请求
        api_url = f"{base_url}/chat/completions"
        response = requests.post(api_url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result_json = response.json()
            rca_report = result_json['choices'][0]['message']['content']
            
            print("\n==================================================================")
            print(f"🎯 OFFICIAL L2 RCA REPORT GENERATED FOR {args.issue_id}")
            print("==================================================================")
            print(rca_report)
            print("==================================================================\n")
            print("[*] Pipeline completed successfully!")
        else:
            print(f"[!] LLM Server Error (Status Code: {response.status_code})")
            print(f"[!] Error Details: {response.text}")
            
    except Exception as e:
        print(f"[!] Critical error during LLM generation stage: {str(e)}")

if __name__ == "__main__":
    main()
