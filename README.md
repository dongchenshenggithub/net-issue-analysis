# net-issue-analysis
This tool uses AI to interface with the Jira system, preprocess logs, screenshots, or error messages, analyze logs, call tools to reproduce bugs, generate root cause analysis and handling suggestions, and finally automatically submit responses back to the Jira system.
Since you're positioning this as a high-level tool for a global tech company like Sinch, the documentation should sound professional, authoritative, and highly technical.

---

# Sinch AI-Support Agent: Autonomous L2 Issue Resolver

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Role: L2 Engineering](https://img.shields.io/badge/Role-L2_Technical_Support-red.svg)](https://www.sinch.com)
[![Protocol: MCP](https://img.shields.io/badge/Protocol-MCP-blue.svg)](https://modelcontextprotocol.io)

**Sinch AI-Support Agent** is an intelligent automation framework designed to alleviate the burden on L2 Technical Support Engineers. By leveraging the **Model Context Protocol (MCP)**, integrated RAG servers, and automated sandbox environments, it transforms raw Jira tickets into verified Root Cause Analysis (RCA) reports.

## 🎯 Objective
To automate the repetitive "Data Gathering -> Log Grepping -> Documentation Lookup -> Reproduction" cycle, allowing L2 engineers to focus on complex architectural decision-making.

---

## ✨ Core Capabilities

1.  **Autonomous Jira Management (via MCP)**: 
    * Directly interfaces with Jira to fetch tickets, monitor status changes, and post technical replies.
2.  **Multi-Modal Data Ingestion**: 
    * Automatically downloads attachments, performs OCR on screenshots, and parses textual issue descriptions.
3.  **Automated Log Forensics**: 
    * Utilizes a built-in toolkit (`grep`, `awk`, `sed`, `regex`) to scrub massive log files and extract critical error patterns and stack traces.
4.  **Internal RAG Intelligence**: 
    * Connects to a proprietary Sinch RAG server containing internal SOPs, Confluence pages, and historical resolution data.
5.  **Sandboxed Reproduction**: 
    * Triggers automated test scripts in a staging environment to reproduce the reported bug and verify the hypothesis.
6.  **RCA Generation**: 
    * Synthesizes findings into a structured report including **Root Cause**, **Evidence**, and **Remediation Steps**.

---

## 🏗 System Architecture

```mermaid
graph LR
    A[Jira Cloud/On-Prem] <-->|MCP Protocol| B(AI Agent Core)
    B --> C[Data Processor]
    C -->|OCR/Grep| D[Pre-processed Evidence]
    B --> E[Sinch RAG Server]
    E <-->|Context Search| B
    D --> F[Analysis Engine]
    F --> G[Test Env / Sandbox]
    G -->|Verification| F
    F --> H[Final RCA Report]
    H -->|Auto-Reply| A
```

---

## 🛠 Tech Stack

* **Logic Engine:** LangGraph / LangChain (for complex, stateful multi-step reasoning).
* **Protocol:** Model Context Protocol (MCP) for seamless Jira tool-calling.
* **Knowledge Base:** Vector Database (Milvus/FAISS) + RAG pipeline.
* **Forensics:** GNU Coreutils & Python-based log parsers.
* **Infrastructure:** Dockerized Sandbox environments for reproduction.

---

## 📂 Project Structure

```text
├── agents/             # Core Agentic logic and prompt engineering
├── mcp_tools/          # Jira MCP server and tool definitions
├── rag_engine/         # RAG server setup and document indexing
├── forensics/          # Log parsing scripts (Grep/Regex patterns)
├── reproduction/       # CI/CD & Sandbox automation scripts
├── templates/          # Standardized RCA and Jira reply templates
└── tests/              # Unit tests for agent tools
```

---

## 🚀 Getting Started

### 1. Prerequisites
* Python 3.10+
* Jira API Token
* Sinch Internal VPN (for RAG server access)

### 2. Installation
```bash
git clone https://github.com/dongchenshenggithub/net-issue-analysis.git
cd net-issue-analysis
pip install -r requirements.txt
```

### 3. Initialize RAG Server
Upload internal documentation to the vector store:
```bash
python rag_engine/ingest.py --source ./docs/internal_confluence
```

### 4. Run Agent
Execute the agent for a specific Jira ticket:
```bash
python main.py --issue-id "L2-9987" --mode full-resolve
```

---

## 📝 Example Workflow

1.  **Trigger**: Agent identifies a new ticket `L2-9987` regarding "SMS Delivery Failure".
2.  **Extraction**: Downloads `smpp_trace.log`, runs `grep "error_code: 0x00000008"`.
3.  **Context**: Queries RAG; finds that `0x08` correlates with specific vendor throttle limits.
4.  **Reproduction**: Runs a load script in the Sandbox; confirms the throttle triggers at 50 TPS.
5.  **Action**: Updates Jira with a detailed log snippet, the reproduction result, and a suggestion to increase the bind limit.

---

## 🤝 Contribution
This project is maintained by me. For feature requests or new log-parsing patterns, please open a PR.

---
