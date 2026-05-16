import os
import requests
from langchain_deepseek import ChatDeepSeek
from forensics.log_util import grep_errors

class SinchL2Agent:
    def __init__(self):
        # 1. 从环境变量获取配置，初始化 DeepSeek 客户端
        # temperature=0.1 是为了让 L2 排障极其严谨，防止 AI “胡说八道” (Hallucination)
        self.llm = ChatDeepSeek(
            model=os.getenv("AGENT_MODEL", "deepseek-chat"),
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            api_base=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            temperature=0.1 
        )
        # RAG 服务器的本地访问网关
        self.rag_url = "http://localhost:8000/query"

    def _mock_mcp_fetch_ticket(self, issue_id):
        """模拟 Jira MCP 工具：获取工单详情"""
        # 在实际生产中，这里会通过 MCP Protocol 调用真正的 Jira API
        print(f"[Step 1] Fetching Jira ticket {issue_id} via MCP...")
        return {
            "issue_id": issue_id,
            "summary": "SMS traffic dropping significantly in US region",
            "log_file": "tests/mock_data/customer_error.log"
        }

    def _query_rag(self, error_code):
        """调用 RAG 服务获取内部知识库的解决建议"""
        try:
            response = requests.get(self.rag_url, params={"q": error_code}, timeout=5)
            if response.status_code == 200:
                contexts = response.json().get("context", [])
                # 把 RAG 搜出来的多条技术文档碎片拼接成一段完整的上下文
                return "\n".join([c["content"] for c in contexts])
        except Exception as e:
            return f"Failed to fetch RAG context: {str(e)}"
        return "No specific SOP found in RAG."

    def analyze_issue(self, issue_id):
        """核心业务流：串联整个自动化排障闭环"""
        
        # 1. 获取工单
        ticket = self._mock_mcp_fetch_ticket(issue_id)
        log_path = ticket["log_file"]

        # 2. 运行日志取证 (Forensics)
        print(f"[Step 2] Executing log forensics on {log_path}...")
        # 定义我们在日志里寻找的特征：16进制错误码（如0x00000008）或者 ERR_ 开头的标识符
        error_pattern = "0x[0-9A-F]+|ERR_[A-Z0-9_]+"
        raw_log_evidence = grep_errors(log_path, error_pattern)

        # 3. 提取出不重复的错误码，准备去 RAG 检索
        # 比如日志里报错了100次 0x00000008，我们只需要去知识库查一次
        unique_errors = []
        for line in raw_log_evidence.strip().split("\n"):
            if not line: continue
            # 简单的切分逻辑，拿到每行日志末尾的错误码
            parts = line.split()
            if parts:
                code = parts[-1].strip(",")
                if code not in unique_errors:
                    unique_errors.append(code)
        
        print(f"[Step 3] Extracted unique error codes for RAG lookup: {unique_errors}")

        # 4. 收集 RAG 知识库信息
        rag_guidelines = ""
        for code in unique_errors:
            rag_guidelines += f"\n--- SOP for {code} ---\n"
            rag_guidelines += self._query_rag(code)

        # 5. 构建交付给 DeepSeek 的结构化 Prompt
        print("[Step 4] Triggering DeepSeek Reasoner for RCA generation...")
        
        system_prompt = (
            "You are an expert L2 Technical Support Engineer at Sinch. "
            "Your job is to analyze the provided customer logs and internal troubleshooting guidelines (SOPs), "
            "then generate a professional Root Cause Analysis (RCA) report and a response to the customer."
        )
        
        user_content = f"""
        Jira Ticket Summary: {ticket['summary']}
        
        [Log Evidence Found]:
        {raw_log_evidence}
        
        [Sinch Internal SOP Reference]:
        {rag_guidelines}
        
        Please output a structured report in English covering:
        1. Root Cause Analysis (RCA)
        2. Evidence Checklist (from logs)
        3. Recommended Actions / Remediation Steps
        4. A polite template for Jira Reply to the client.
        """

        # 6. 呼叫 DeepSeek 做出最终裁决
        response = self.llm.invoke([
            ("system", system_prompt),
            ("user", user_content)
        ])

        # 返回 AI 生成的深度技术报告
        return response.content
