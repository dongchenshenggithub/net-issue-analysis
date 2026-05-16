import requests
import os
import sys

# 1. 动态修改 Python 的模块搜索路径 (sys.path)
# 因为这个脚本在 tests/ 目录下，如果不加这两行，它直接 import forensics 会报错找不到模块。
# 这两行代码把当前目录的上一级（即项目根目录 net-issue-analysis）临时加入了系统的全局搜索路径。
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from forensics.log_util import grep_errors

def run_test_diagnostic():
    # 2. 定义我们要测试的脏日志文件路径
    log_file = "tests/mock_data/customer_error.log"
    print(f"[*] Analyzing Log: {log_file}")
    
    # 3. 执行【日志取证】模拟
    # 定义匹配规则：匹配 16 进制错误码（如 0x00000008）或者 ERR_ 开头的全大写标识符
    error_patterns = "0x[0-9A-F]+|ERR_[A-Z0-9_]+"
    raw_errors = grep_errors(log_file, error_patterns)
    
    # 4. 关键的数据清洗逻辑：去重与提取
    # 原始日志中可能密密麻麻有成百上千行相同的 0x00000008。
    # 这里通过 split() 拿到每行日志的最后一个单词（即错误码），剔除逗号，再用 set() 自动去重。
    # 最终我们得到一个干净的列表，例如：['0x00000008', 'ERR_504_GW_TO']
    unique_errors = list(set([line.split()[-1].strip(',') for line in raw_errors.strip().split('\n') if line]))
    print(f"[+] Found unique error codes: {unique_errors}")

    # 5. 执行【RAG 知识库检索】模拟
    print("\n[*] Consulting Sinch RAG Knowledge Base...")
    for code in unique_errors:
        try:
            # 拿着去重后的错误码，跨进程向本地的 FastAPI RAG 服务（8000端口）发起 HTTP GET 请求
            response = requests.get(f"http://localhost:8000/query?q={code}", timeout=5)
            
            if response.status_code == 200:
                context = response.json().get('context', [])
                if context:
                    print(f"\n--- Analysis for {code} ---")
                    # 打印出 RAG 从本地的《SMS_Gateway_Troubleshooting.md》中检索到的前 200 个字符
                    print(f"Found Solution: {context[0]['content'][:200]}...")
                else:
                    print(f"\n[!] No specific SOP found for {code}")
                    
        except requests.exceptions.ConnectionError:
            # 健壮性容错：如果忘记启动 rag_service.py，这里会精准捕获并给出人性化提示，而不是直接抛出红字崩溃
            print("[!] Error: RAG server is not running at http://localhost:8000")
            break

if __name__ == "__main__":
    run_test_diagnostic()
