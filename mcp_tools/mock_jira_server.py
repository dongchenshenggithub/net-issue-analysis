import sys
import json

def mock_get_ticket(issue_id):
    """模拟返回一个包含 0x00000008 错误（频率限制）的工单"""
    tickets = {
        "SINCH-12345": {
            "summary": "High failure rate for SMS traffic in US region",
            "description": "Our client reports that about 30% of messages are failing since 09:00 UTC. We see some hex codes in our logs.",
            "status": "Open",
            "attachments": ["customer_error.log"],
            "comments": []
        }
    }
    return tickets.get(issue_id, {"error": "Issue not found"})

def main():
    """简单的 stdio 交互循环，模拟 MCP 行为"""
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        try:
            request = json.loads(line)
            # 模拟 MCP 工具调用逻辑
            if request.get("method") == "get_issue":
                issue_id = request.get("params", {}).get("issue_id")
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": mock_get_ticket(issue_id)
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
        except Exception as e:
            pass

if __name__ == "__main__":
    main()
