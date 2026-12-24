# OpsAssist — 可自我改進的企業 IT 維運 AI Agent 平台

企業 Service Desk 教學原型。使用合成 IT Runbook、RAG、MCP 模擬服務查詢、人工核准與 SQLite 狀態持久化。離線規則式 Agent，不需 API key。

## 啟動（免編譯）

- Windows：安裝 Python 3.12/3.13 後，雙擊 `start.bat`，瀏覽 http://localhost:8000。
- GitHub Codespaces（若帳號有權限與使用額度）：建立 Codespace，終端機輸入 `python -m agent.server`，從 Ports 頁面開啟 8000。保持 port private，勿公開服務。
- Docker：`docker compose up --build`，瀏覽 http://localhost:8000。
- 本機 Python：`python -m agent.server`。

## 系統架構

```mermaid
flowchart TD
 U[Web UI] --> A[Agent loop: max 5 steps]
 A --> V[TF-IDF cosine retrieval]
 A --> M[MCP client / stdio]
 M --> S[MCP server: synthetic status]
 A --> P{Policy}
 P -->|Human approval| T[Simulated ticket]
 P -->|High risk| D[Deny]
 A --> Q[(SQLite state and trace)]
 T --> Q
 E[Fixed evaluation set] --> R[Failure analysis and reviewed rules]
 R --> V
```

## 評分對照
| 項目 | 分數 | 證據 |
|---|---:|---|
| S1 Agent 與工具 | 12 | agent/core.py、agent/mcp_client.py、agent/mcp_server.py |
| S2 RAG 與小型評估 | 8 | agent/rag.py、agent/kb.json、agent/cases.json、docs/evidence/evaluation.json |
| S3 自我改進 | 8 | docs/EVAL.md、agent/evaluate.py |
| S4 Docker/CI | 8 | Dockerfile、compose.yaml、.github/workflows/ci.yml；需真實 Docker 和 Actions 驗證 |
| S5 文件 | 4 | README、AGENTS.md、CONTRIBUTIONS.md、docs/GOVERNANCE.md、docs/AI_USAGE.md |
| S6 Demo | 10 | docs/DEMO.md；現場發表由組員完成 |

10 題固定回歸測試：v1 80%、v2 100%（+20 百分點）。同一組題目用於規則改善，不是獨立測試集，不表示生產環境準確率。Agent 使用規則及向量檢索，並非 LLM 自主規劃或自主改寫程式。自建 MCP 為 2025-03-26 stdio 子集。狀態持久化測試通過；K8s manifest/CI 已提供，尚未執行實際 K8s 驗證。沒有完整 Multi-Agent、Grafana/Langfuse 或紅隊 ASR 證據，不申報該加分。

## 驗證
```bash
python -m unittest discover -s tests -v
python -m agent.evaluate
```
本次重建版本 10 項本機 Python 測試通過。測試結果見 docs/evidence/。Docker、GitHub Actions、瀏覽器 UI、K8s 需另行實測，不能宣稱已通過。

## 提交
詳見 [上傳流程](docs/SUBMIT.md) 及 [發表講稿](docs/DEMO.md)。
